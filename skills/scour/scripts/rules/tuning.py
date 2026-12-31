# FILE: tuning.py
# WHAT: Turns the user's interview answers into the target line, allowed kinds, constraints and leads.
# ROLE: rules
# TALKS TO: nothing
# EDIT HERE: COMPETITION_LIMITS; the questions themselves are in assets/questions.json.

# ===== 1. SETUP: imports, settings, connections, tools =====
import re

# Most weighted competitors per person asking, by how the competition question was answered.
COMPETITION_LIMITS = {"practically none": 0.02, "a little": 0.1, "crowded": 0.5}
MUST_HAVE_PASS = 7

# ===== 2. FUNCTIONS: reusable pieces, called by this file or others =====

# SPLIT: the one way a number is read out of an answer
def number_in(text):
    found = re.search(r"\d+(?:\.\d+)?", text.replace(",", ""))
    return float(found.group()) if found else None


def all_questions(spec, settings):
    """The shipped bank plus follow-ups the agent wrote for this user."""
    return spec["questions"] + settings.get("custom_questions", [])


def pending_questions(spec, settings, count, group=None):
    answered = settings.get("profile", {})
    return [item for item in all_questions(spec, settings)
            if item["id"] not in answered and group in (None, item["group"])][:count]


# SPLIT: how one kind of answer moves one limit
def adjusted_limit(criterion, question, answer):
    if question["effect"] == "competition" and criterion["kind"] == "competition":
        for words, limit in COMPETITION_LIMITS.items():
            if answer.lower().startswith(words):
                return {**criterion, "max": limit, "yours": True}
    wanted = question["effect"] == "competition" and criterion["kind"] == "competition"
    wanted = wanted or (question["effect"] == "limit" and question.get("target") == criterion["name"])
    number = number_in(answer)
    if wanted and number is not None:
        return {**criterion, "max": number, "yours": True}
    return criterion


def criteria(spec, settings, custom_metrics):
    """The target line for this run. custom_metrics add to it; only the user's answers can move a limit."""
    profile = settings.get("profile", {})
    line = [dict(item) for item in spec["golden"]]
    for question in all_questions(spec, settings):
        answer = profile.get(question["id"])
        if not answer:
            continue
        line = [adjusted_limit(item, question, answer) for item in line]
        if question["effect"] == "must_have":
            line.append({"name": f"must have ({question['id']})", "kind": "number", "min": MUST_HAVE_PASS,
                         "how": f"rate 0 to 10 against the user's own words: {answer}", "yours": True})
    for row in custom_metrics:
        data = row["data"]
        if data.get("target") is None:
            continue
        bound = "max" if data.get("better") == "low" else "min"
        line.append({"name": row["title"], "kind": "number", bound: data["target"], "how": data.get("how", ""),
                     "sourced_only": bool(data.get("sourced_only")), "own": True})
    return line


def categories(spec, settings):
    """Kinds of thing this run may propose: the objective's kinds, narrowed by the user's answer."""
    allowed = spec["by_objective"].get(settings.get("objective_type"), spec["categories"])
    profile = settings.get("profile", {})
    for question in all_questions(spec, settings):
        answer = profile.get(question["id"], "").lower()
        if question["effect"] != "categories" or not answer or answer.startswith("any"):
            continue
        named = [name for name in spec["categories"] if name in re.split(r"[\s,;]+", answer)]
        allowed = named or allowed
    return allowed


def constraints(spec, settings):
    """Constraints given at the start plus those the answers imply."""
    profile = settings.get("profile", {})
    implied = [f"{question['ask']} -> {profile[question['id']]}" for question in all_questions(spec, settings)
               if question["effect"] == "constraint" and profile.get(question["id"])]
    return settings.get("constraints", []) + implied


def leads(question, answer, objective):
    """Searches an answer opens that the usual query families would not have tried."""
    if question["effect"] == "languages":
        return [f"asks | {objective} (search and phrase the request in {language.strip()})"
                for language in re.split(r"[,;/]| and ", answer) if language.strip()]
    if question["effect"] == "lead" and answer.strip().lower() not in ("none", "no", "nothing"):
        return [f"{question['id']} | unmet needs connected to '{answer}' and to: {objective}"]
    return []

# ===== 3. RUN: what executes when this file is used =====
# (none: imported by opportunity.py and the entrances)
