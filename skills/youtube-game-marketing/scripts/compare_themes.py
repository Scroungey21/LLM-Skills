"""Offline comparison of developer-selected YouTube themes. Python 3.9+."""
import argparse
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

# format, Studio percentage, context count, human label, creative test
GOALS = {
    "hook": ("short", "stayed_pct", "shown_in_feed", "Stayed to watch",
             "Vary the opening question. Keep the reveal and pacing comparable."),
    "retention": ("short", "apv_pct", "engaged_views", "Average percentage viewed",
                  "Vary the story leading to the payoff. Keep the opening and length comparable."),
    "click": ("video", "ctr_pct", "impressions", "Thumbnail impressions CTR",
              "Vary the topic promise. Hold the title pattern and thumbnail style steady."),
}
FIELDS = "video,theme,match,channel,game,format,days,traffic,seconds".split(",")


def measurements(goal):
    return [GOALS["hook"], GOALS["retention"]] if goal == "devlog" else [GOALS[goal]]


def read_rows(path, goal, themes):
    if path is None:
        return {}
    measures = measurements(goal)
    columns = FIELDS + [key for _, metric, base, *_ in measures for key in (metric, base)]
    groups = defaultdict(dict)
    seen, cohorts = set(), set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        headers = reader.fieldnames
        if not headers:
            return {}
        required = FIELDS if goal == "devlog" else columns
        if len(headers) != len(set(headers)) or not set(required).issubset(headers):
            raise ValueError("Provide unique headings including " + ",".join(required))
        for row in reader:
            err = f"CSV line {reader.line_num}. "
            if None in row or None in row.values():
                raise ValueError(err + "Check the number of fields.")
            row = {key: row.get(key, "").strip() for key in columns}
            theme = row["theme"]
            if themes and theme and theme not in themes:
                continue
            if any(not row[key] or not row[key].isprintable() for key in FIELDS):
                raise ValueError(err + "Fill the match and upload details.")
            group = groups[row["match"]]
            if row["video"] in seen or theme in group:
                raise ValueError(err + "Repeated upload or repeated theme in a match.")
            seen.add(row["video"])
            if row["format"] != measures[0][0] or (goal in ("hook", "devlog") and row["traffic"] != "shorts_feed"):
                raise ValueError(err + "Check format and traffic for this goal.")
            try:
                days, seconds = int(row["days"]), float(row["seconds"])
                values = {metric: (float(row[metric]) if row[metric] else None,
                                   int(row[base]) if row[base] else None)
                          for _, metric, base, *_ in measures}
            except ValueError:
                raise ValueError(err + "Use plain numbers or blank missing metrics.") from None
            if days <= 0 or not math.isfinite(seconds) or seconds <= 0:
                raise ValueError(err + "Use a positive window and duration.")
            for metric, (value, count) in values.items():
                if value is not None and (not math.isfinite(value) or value < 0 or
                                          (metric != "apv_pct" and value > 100)):
                    raise ValueError(err + "Check " + metric)
                if count is not None and count < 0:
                    raise ValueError(err + "Use nonnegative exposure counts.")
            cohorts.add((row["channel"], row["game"], days, row["traffic"]))
            group[theme] = (seconds, values)
    if len(cohorts) > 1:
        raise ValueError("Split selected uploads by channel, game, elapsed days and traffic.")
    return groups


def matched(groups, themes):
    # Intersect before summarizing. A missing secondary value removes the same set from both metrics.
    complete, skipped = [], Counter()
    for group in groups.values():
        lengths, records = zip(*group.values())
        if len(group) != len(themes):
            skipped["incomplete"] += 1
        elif any(rate is None or not count for values in records for rate, count in values.values()):
            skipped["missing metric or count"] += 1
        elif max(lengths) > min(lengths) * 1.2:
            skipped["lengths differ over 20%"] += 1
        else:
            complete.append(group)
    return complete, skipped


def evidence(out, complete, themes, measure, margin, min_count):
    _, metric, base, label, _ = measure
    out.append(label + " (" + metric + ")")
    thin = False
    rates = {}
    for theme in themes:
        values, counts = zip(*(group[theme][1][metric] for group in complete))
        rates[theme] = values
        thin |= min(counts) < min_count
        out.append(f"{theme} | {len(values)} upload{'s' if len(values) != 1 else ''}, median {median(values):g}%, "
                   f"range {min(values):g} to {max(values):g}%, {base} {min(counts)} to {max(counts)}.")
    baseline = themes[0]
    direction = None
    for theme in themes[1:]:
        diffs = sorted(round(x-y, 8) for x, y in zip(rates[theme], rates[baseline]))
        up, tied = sum(d > 0 for d in diffs), diffs.count(0)
        out.append(f"{theme} minus {baseline} | paired median {median(diffs):+g} pp, "
                   f"range {diffs[0]:+g} to {diffs[-1]:+g} pp. "
                   f"Higher/tied/lower = {up}/{tied}/{len(diffs)-up-tied}.")
        if len(diffs) < 2:
            continue
        # Dropping the largest or smallest difference bounds all leave-one-out medians.
        low, high = median(diffs[:-1]), median(diffs[1:])
        out.append(f"Median after removing any one match = {low:+g} to {high:+g} pp.")
        if len(themes) != 2 or margin is None:
            continue
        if diffs[0] > 0 and low > margin:
            direction = theme
        elif diffs[-1] < 0 and -high > margin:
            direction = baseline
        elif min(diffs) >= -margin and max(diffs) <= margin:
            direction = ""  # Every matched difference is inside the practical margin.
    return direction, thin


def topics(details, selected):
    labels = selected or ["Diary", "Challenge"]
    if not details:
        return ["Offer two unranked topics from verified, unused game details. "
                "Which change and which visible consequence can the developer show?"]
    return ["Two unranked ideas from the supplied game details",
            f"1. {labels[0]} | {details[0]} | What decision made this possible? Show the result.",
            f"2. {labels[1] if len(labels) > 1 else labels[0]} | {details[-1]} | Pause before the consequence. Can viewers predict it?"]


def report(args):
    devlog = args.goal == "devlog"
    measures = measurements(args.goal)
    margin = args.suggest_above
    if devlog and margin is None:
        margin = 2.0
    if getattr(args, "evidence_only", False):
        margin = None
    groups = read_rows(args.csv, args.goal, args.theme)
    themes = args.theme or sorted({name for group in groups.values() for name in group})
    complete, skipped = matched(groups, themes)
    out = ["You choose the theme. " + ("Check the opening first, then viewing depth among those who stayed."
           if devlog else "Goal = " + measures[0][3] + ".")]
    if themes:
        out.append("Candidates in comparison order = " + " / ".join(themes))
    if skipped:
        out.append("Excluded matches = " + ", ".join(f"{n} {why}" for why, n in skipped.items()))
    n = len(complete)
    proposal = None
    if len(themes) < 2 or not n:
        out += ["No matched comparison. No objective winner.",
                "Interview | What changed in the build? Who is it for? What moment can you show?",
                "Which themes would you enjoy making, and what should stay private?",
                "What percentage-point difference would justify making another episode?"]
    else:
        out.append(f"Complete matched sets = {n}. Each set counts once across the same uploads.")
        if devlog:
            out.append("Both metrics use these uploads. Viewing depth only covers engaged views.")
        signals = [evidence(out, complete, themes, m, margin, args.min_count) for m in measures]
        thin = n < 3 or any(small for _, small in signals)
        if thin:
            out.append(f"Thin evidence. Check for fewer than 3 matches or counts below {args.min_count}.")
        if margin is not None:
            out.append(f"Practical margin = {margin:g} pp, at least {args.min_count} per count and 3 matches.")
            if not thin and not skipped and len(themes) == 2:
                first = signals[0][0]
                second = signals[-1][0]
                if first and second in (first, ""):
                    proposal = first
                    if devlog:
                        out.append("A higher share stayed through the opening in every match. " +
                                   ("Viewing depth moved the same way." if second else
                                    "Viewing depth stayed within the margin."))
                elif devlog and first == "" and second:
                    proposal = second
                    out.append("Openings stayed within the margin. Test viewing depth only. "
                               "Those who stayed watched a greater share in every match.")
            if proposal:
                out.append(f"Retest {proposal} if it fits your plans.")
            else:
                out.append("No directional suggestion. No objective winner. Check exclusions, "
                           "counts and agreement across the two candidates.")
        out += ["pp = percentage points. Ranges describe these uploads only. Sampling uncertainty remains.",
                "Timing, audience mix, title, thumbnail and promotion can explain the gap. "
                "These data cannot establish cause or predict wishlists."]
    if devlog and not proposal and margin is not None:
        out += topics(getattr(args, "detail", []), args.theme)
    prompt = ("Vary one story premise. Keep the opening style, running time and reveal timing comparable."
              if devlog else measures[0][4])
    fields = ", ".join(f"{metric} with {base}" for _, metric, base, *_ in measures)
    out += ["Test plan | " + prompt,
            "Choose distinct episodes. Alternate theme order across matched release slots. "
            "Decide the margin and review date before measuring.",
            f"Compare {fields} at the same elapsed age and traffic scope. "
            "Repeat before committing. You can override the result."]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", help="Owner-prepared table. Omit for an interview.")
    parser.add_argument("--goal", choices=["devlog", *GOALS], default="devlog",
                        help="Default devlog compares Stayed to watch first and APV second.")
    parser.add_argument("--theme", action="append", help="Exact theme. Repeat for candidates, first is baseline.")
    parser.add_argument("--detail", action="append", default=[], help="Verified unused game moment. Supply one or two.")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--suggest-above", type=float, metavar="PP",
                         help="Practical margin in percentage points. Default 2 for devlog, otherwise off.")
    options.add_argument("--evidence-only", action="store_true", help="Suppress suggestions and topic ideas.")
    parser.add_argument("--min-count", type=int, default=100, help="Exposure check. Default 100 is editorial.")
    args = parser.parse_args()
    labels = (args.theme or []) + args.detail
    if len(args.detail) > 2 or len(set(args.theme or [])) != len(args.theme or []) or any(
            not s.strip() or not s.isprintable() for s in labels):
        parser.error("Choose unique themes and up to two game details. Use nonempty text.")
    if args.min_count < 1 or (args.suggest_above is not None and
                              (not math.isfinite(args.suggest_above) or args.suggest_above <= 0)):
        parser.error("Use a positive count and finite positive margin.")
    try:
        print(report(args))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

