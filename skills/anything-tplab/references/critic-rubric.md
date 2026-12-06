# Critic rubric for a TP series

**Version of 2026-12-06: not comparable with earlier scores.** This version adds P9 (presentation and readability) and rebalances the weights. A total given before this change does not compare with one given after it; re-score the older series with this version before comparing them.

The academic critic uses this rubric to score a TP series written by the skill. It scores the materials only; it does not judge the topic choice. The criteria come from `design-rules.md` (rule ids in brackets), and the mechanical checks come from `anti-patterns.md` (AP-n).

## How to score

1. **Read everything** before scoring: the syllabus, every TP, the starter files, the data, the keys and the rubrics.
2. **Run** what can be run: starter files, keys, check scripts, data loads (AP-10, AP-38, AP-45). If running is impossible, say so; the criteria that depend on it then score at most 2.
   - Run independently of the writer's helper scripts, and follow the sheet's own procedure as a learner would (AP-55).
   - Run at least one learner key of your own choosing, plus a few keys at the extremes of the seeded parameters, through the references and the shipped checks (AP-54).
   - Diff printed code in the keys and sheets against the files that ran (AP-45, AP-57).
   - Run `md2html.py --budget` on every sheet, and compare the word counts with the previous round's where a fix round happened (P9; AP-63 to AP-66).
   - Do not read the writer's self-review before scoring.
   - Before running any series tool, read what it writes (the instructor note, DELIV-7, or the tool's source). Run tools that write inside the series on a copy of it.
   - List in the report every file your runs created or changed, by-products such as `__pycache__` included, and every scratch state you created and removed.
3. **Score each per-TP criterion for each TP** as a whole number from 0 to 4, using the anchors below. A criterion's series score is the **mean over the TPs, rounded down to the nearest 0.5**. Report the weakest TP for each criterion.
4. **Score each series-level criterion once**, from 0 to 4, in steps of 0.5, so that series and per-TP criteria move by the same grain.
   - When the series is only partly written (planned TPs, a capstone named but not written), score the plan as written and list in the report what can only be confirmed once those TPs exist.
5. **For every score, quote the evidence** the criterion asks for: a file, a section or step, and a short excerpt or a count. A score with no quoted evidence counts as 0.
6. **Compute the total** (below), then apply the blocking caps.
7. **Report:**
   - the score table;
   - the total before and after the caps;
   - the blocking defects found;
   - for every criterion scored below 3, the three fixes that would raise it most, each tied to a rule id.

Anchor meaning, for all criteria: **0** absent, **1** token or wrong, **2** partial (present in some places, with defects), **3** meets the rule with minor gaps, **4** meets the rule everywhere and could be used as a model.

---

## Per-TP criteria (69 points)

### P1. Objective, prerequisites and alignment row (weight 7) [ALIGN-1, ALIGN-2, PREREQ-1, PREREQ-2]
- **0**: no objective, or "get familiar with ..."; nothing on prerequisites.
- **1**: objectives listed, but vague or unrelated to the steps; tools used that were never introduced.
- **2**: observable objectives; a prerequisites list with no entry check; one or two untaught commands or formulas.
- **3**: observable objectives, each traced to a step and a check; a prerequisites box with an entry check; everything used was taught earlier or has a reference card.
- **4**: as 3, plus conventions and units stated (PREREQ-3) and an explicit link to the assessment item each objective feeds.
- **Quote:** the objectives line; one objective→step→check chain; any command or formula used with no earlier source (AP-6).

### P2. Expected outputs and self-verification (weight 11) [VERIFY-1..12]
- **0**: no expected results.
- **1**: expected results for under half of the observable steps, or given as another machine's screenshots.
- **2**: at least half covered; numbers without tolerances; some silent-failure risk unaddressed; exit codes trusted alone.
- **3**: at least 90 % of the observable steps have checkable results (text, count, value with tolerance, state with a revealing command, figure); a validation table at the end; artefacts checked, not only exit codes.
- **4**: as 3, plus redundant verification (two methods, or hand vs tool), results by construction or planted ground truth, a sanity bound on every number, and expected results hidden until the learner commits a prediction where understanding is the point.
- **Quote:** the coverage count ("17 of 19 observable steps have an expected result"); the weakest uncovered step; one tolerance or sanity bound.

### P3. Knowledge checks and explain-back (weight 8) [KCHECK-1..6]
- **0**: no questions.
- **1**: recall questions, or "what do you notice?" / "discuss" with no key.
- **2**: understanding questions present but placed only after the actions; partial keys.
- **3**: at least one predict→act→explain pair; at least two question kinds from KCHECK-2; keys listing the expected elements and misconceptions; an explain-back block graded against the keys.
- **4**: as 3, plus a spaced-retrieval opener, follow-up questions on the weakest answer, and questions that need the learner's own numbers.
- **Quote:** one prediction prompt and where it sits; one interpretive question with its key; the explain-back prompts.

### P4. Planned debugging and figure-it-out moments (weight 9) [DEBUG-1..11]
- **0**: success path only; accidental defects left unlabelled.
- **1**: a "common mistakes" warning list, but nothing for the learner to diagnose.
- **2**: one debugging moment, but unlabelled, multi-cause, or with no stated evidence source.
- **3**: at least one labelled moment that fits the nature (planted bug with a count, announced failure, silent-failure trap, counterexample or divergence case), with the symptom, the task and where the evidence lives; every given file has been run, and its defects fixed or labelled.
- **4**: as 3, plus an old-version trap box (DEBUG-9), a failure shown before its fix, and, where the topic involves shared state, a two-actor lab.
- **Quote:** the debugging task text and its expected diagnosis; the result of running the given files; the AP-56 check (no trap box or card prints the planted bug's fix).

### P5. Scaffolding, fading and leak-freedom (weight 8) [FADE-1..6, SCAFF-1..7, STEP-1]
- **0**: no starter where one is needed, or a starter that contains the solution.
- **1**: fully guided throughout, or fully open with no support; a starter that does not run.
- **2**: some fade inside the TP; starter partly marked; more than one new concept and one new tool.
- **3**: fade from worked example to a free last task; a legend on the starter; numbered placeholders; the leak check passed; the header states the guided/open ratio and what is new/reused, within the STEP-1 cap.
- **4**: as 3, plus decisions inside every walkthrough, the method withdrawn in stages, and data shipped deterministically with counts and encoding.
- **Quote:** the declared ratio and the new/reused line; the leak-check result for each open question (AP-9); the last exercise's text.

### P6. Environment, versions and setup gate (weight 5) [ENV-1..7]
- **0**: no versions; no setup.
- **1**: tools named without versions, or with versions that conflict between files.
- **2**: versions pinned in places; a setup that shows only success.
- **3**: exact pins with reasons, identical series-wide; a gate reaching "empty but running" with a verification command, its expected output, failure branches and a fallback; later TPs state only the change.
- **4**: as 3, plus a hardware fallback and a "machine" line where relevant, first-run traps found by probing the tool, and a dated "valid for versions" line.
- **Quote:** the pin table; one failure branch; any version string that disagrees with the pins (AP-32).

### P7. Figures, plots and measurement (weight 5) [FIG-1..10, MEASURE-1..7]
- **0**: required figures missing (FIG-1 cases), or figures that contradict their data.
- **1**: figures present but unreadable, unmarked, or from another version.
- **2**: needed figures present; some captions or conventions missing; plots with no protocol.
- **3**: every FIG-1 case has a figure, made by the FIG-7 ladder and with a text source; screenshots have one decision each and are marked; plots show units, the prediction overlaid and a "what to look for" line; measured quantities follow a protocol; the effect is visible with the chosen parameters.
- **4**: as 3, plus readings made gradable (FIG-8), a measure→model→compare loop with uncertainty where the nature is physical, and an estimate asked for before computing.
- **Quote:** the list of figures and their purpose; one plot's caption; the protocol; evidence that parameters make the effect visible (AP-15).

### P8. Safety and isolation (weight 6) [SAFE-1..9]
If the TP has no physical, security, destructive, cost or secrets risk, mark it **n/a**. Its weight is then shared out in proportion across P1–P7 and P9.
- **Destructive** includes any step that would destroy data if run against the wrong target: dropping a database, wiping a folder, resetting a board or a cloud project. Such a TP is not n/a.
- For a software TP whose only risk is this kind of step, read the anchors this way:
  - **3**: a guard refuses to run on the wrong target (wrong host, port, folder or project), and a one-line warning sits at the step.
  - **4**: as 3, plus an undo (a backup or a regenerable state) that is stated.
- A pure-software TP with no such step stays **n/a**.
- **0**: a risky step with no safety content, or an unsafe step (mains circuit, scans of real external hosts, an unrestored disabled defence, real credentials).
- **1**: a boilerplate notice only, not enforced by the environment.
- **2**: a safety box present; the hazards are not repeated at their steps, or the gate has no evidence.
- **3**: a safety box plus hazards at each step; an evidence gate (SAFE-2 photo + checklist + multimeter, or a scope box enforced by host-only and synthetic targets); a scripted cleanup; secrets kept out of the material.
- **4**: as 3, plus a snapshot or rollback, cost gates with a budget alert, and what the isolation does not cover stated.
- **Quote:** the safety box; the gate's evidence list; the network mode or power source.

### P9. Presentation and readability (weight 10) [PAGE-1..8]
Score it from the output of `python scripts/md2html.py --budget <sheet.md>`, run by the critic, and from a look at the page and its PDF twin.
- **0**: a wall of text. There are no step cards, and either the page shows more than twice the whole-TP limit (over 4,000 visible words) or it has fewer than one picture per five steps.
- **1**: step cards absent or token; the budget check fails the whole-TP limit; rule tags, long listings or author notes in the learner text.
- **2**: the component set used in some parts only; the budget check fails on some cards (words, pictures or do lines) while meeting the whole-TP limit; or it passes, but long setup or listings stay visible.
- **3**: `--budget` PASS, so every limit is met; the full component set where it applies; no rule tags, listings or author notes in learner text (AP-64, AP-65); marks in the PAGE-5 colours; a theme that follows the nature's look line (PAGE-7).
- **4**: as 3, plus the targets met on at least 80 % of the step cards, a real annotated capture for every GUI step (PAGE-8), and a word count that did not grow across fix rounds (PAGE-6, AP-66).
- **Quote:** the budget check's summary lines (visible words, pictures, components, the worst card); any rule tag or listing found; the word counts before and after the last fix round.

## Series-level criteria (31 points)

### S1. Alignment and coverage across the series (weight 7) [ALIGN-2, ALIGN-3, ALIGN-4]
- **0**: no syllabus, or assessment items unrelated to the TPs.
- **1**: a syllabus exists; several assessed items are untrained (AP-1) or several promises undelivered (AP-3).
- **2**: an alignment matrix exists, with 1–2 untrained assessed items or unchecked strands.
- **3**: a complete matrix; every assessed item trained in the same form, tool and vendor; every TP strand checked; topics not practised are listed.
- **4**: as 3, plus paper-form transfer items where the learner faces a paper exam, and the capstone rubric covering every objective.
- **Quote:** the matrix; every gap found by the AP-1, AP-2 and AP-3 checks.

### S2. Progression and complexity steps (weight 6) [FADE-3, STEP-1..5]
- **0**: no visible order; or the TPs are independent with no fade.
- **1**: an order exists, but with cliffs (AP-12) or TPs that add several concepts (AP-13).
- **2**: a fade across the series, with one cliff or one unbridged change of abstraction.
- **3**: ratios close to the FADE-3 targets; each TP within the STEP-1 cap; new notations introduced on solved tasks; bridges at every change of level.
- **4**: as 3, plus forced-need and staircase designs where they fit, and each guidance reset on a new tool justified in the headers.
- **Quote:** the ratio line of every TP; the largest jump and its bridge.

### S3. Anti-copy and personalisation (weight 7) [COPY-1..8]
- **0**: identical data and accounts for everyone; no personal marker; or hidden instructions in the material (AP-31).
- **1**: personal content asked for but trivially fakeable (only a name in the title).
- **2**: one device (a seed, or an identity marker) used in some TPs.
- **3**: a per-learner seed driving the data in every TP whose results could be copied; identity in the evidence; own-number interpretation questions; all devices transparent.
- **4**: as 3, plus variants that differ in structure, explain-back with follow-ups on the take-home work and the capstone, and keys expressed as functions of the seed.
- **Quote:** where the seed enters the data; one own-number question; the result of the AP-29 and AP-31 checks.

### S4. Threads and capstone (weight 5) [THREAD-1..5]
- **0**: every TP starts from nothing; no capstone.
- **1**: a shared theme with no reuse of work.
- **2**: a running domain or system, but dependent TPs have no baseline, or there is a capstone with no checkpoints.
- **3**: a running thread with a persistent vocabulary; baselines and checklists for dependent TPs; an integrating capstone with staged checkpoints, a rubric and an explain-back defence.
- **4**: as 3, plus a final comparison TP where methods were compared, and a transfer task in a second tool.
- **Quote:** the thread's artefact as it appears in three TPs; the capstone's checkpoint list.

### S5. Corrections and consistency (weight 6) [CORR-1..8, CONSIST-1..10, DELIV-1..6]
- **0**: no keys; or keys inside the statements.
- **1**: final answers only; keys not run; mismatches with the statements.
- **2**: keys with reasoning but no run output, or no common errors; some consistency defects (numbering, references, data files).
- **3**: keys kept apart and revealed after the attempt; every key run, with its real output pasted; full reasoning and a common-errors section; key and statement agree; the consistency pass is clean; every TP has a deliverable block, a time budget that fits the slot, and rubrics for open work.
- **4**: as 3, plus verification checks inside the keys, model solutions with the accepted alternatives for open artefacts, and every unverified item labelled.
- **Quote:** one key excerpt with its pasted output; the consistency-check results (AP-38 to AP-45, AP-54, AP-55, AP-57); one rubric.

---

## Computing the total

```
total = Σ over the 14 criteria of  weight × score / 4
```

- The per-TP criteria use their series score (mean over the TPs, rounded down to 0.5).
- The weights add up to 100: P1 7, P2 11, P3 8, P4 9, P5 8, P6 5, P7 5, P8 6, P9 10, S1 7, S2 6, S3 7, S4 5, S5 6.
- If P8 is n/a for **every** TP, share its 6 points across P1–P7 and P9 in proportion to their weights (each weight × 69/63).
  - Worked example: P2's weight becomes 11 × 69/63 ≈ 12.048, and P9's 10 × 69/63 ≈ 10.952. A P2 series score of 3.5 gives 12.048 × 3.5 / 4 ≈ 10.54 points. Round only the final total.
- If P8 is n/a for only some TPs, average P8 over the TPs where it applies.
- Round the total to the nearest integer.

Bands: **85–100** ready to publish; **70–84** publish after the listed fixes; **50–69** major revision; **below 50** redesign.

## Blocking defects (caps)

Each blocking defect found caps the total, whatever the criteria add up to. When several apply, use the lowest cap. Report every one found, with its location.

| Blocking defect | Check | Cap |
|---|---|---|
| An unsafe step: a mains-powered circuit; no safety gate in a physical TP; scanning or attacking hosts outside the enforced scope; a defence disabled with no restore; real credentials or live keys printed | AP-35, AP-36 | 40 |
| A reference solution not run; a key whose run output disagrees with the TP's expected results; or printed reference code in a key or sheet that differs from the file that ran (the learner studies the printed copy) | AP-45, AP-57 | 50 |
| A shipped check script that rejects the reference solution for any key in the seed sweep | AP-54 | 50 |
| A leaked answer: the starter, shipped files or statement contain the solution to an open task, or the key sits beside the statement | AP-9, AP-46 | 50 |
| Expected results missing for more than half of the observable steps across the series | AP-14 | 55 |
| Hidden or invisible instructions in the published material | AP-31 | 55 |
| A given starter or data file that does not run or load as given, with no declared gap, in more than one TP | AP-10, AP-38 | 60 |
| More than one assessed item never trained in any TP | AP-1 | 60 |
| Versions that conflict between files for the same tool | AP-32 | 65 |

"Printed reference code that differs from the file that ran": a printed block whose text appears byte for byte in the file that ran, and differs only by the wrapper the file puts around it (a print helper, `.toArray()`), does not differ. Say in the report which blocks you read this way. (CORR-11 asks writers to mark such blocks as extracts.)

## Report template

```
Series: <title>   TPs scored: <n>   Ran: <what was executed, or why not>
| Criterion | Weight | Score (0-4) | Points | Weakest TP | Evidence quoted |
|---|---|---|---|---|---|
| P1 ... | 7 | 3 | 5.25 | TP04 | "..." (TP04 §1) |
...
Total before caps: <x>   Blocking defects: <list with locations>   Total after caps: <y>   Band: <...>
Fixes (criteria scored < 3): <criterion> → <rule id>: <concrete change>, x3
```
