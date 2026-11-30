# Templates: syllabus, TP sheet, answer key

Copy these skeletons. Keep every section; write "n/a: <reason>" rather than deleting one. Bracketed rule IDs point to `design-rules.md`.

---

## A. `00-syllabus.md` (one per series)

```markdown
# <Subject>: lab series (<n> TPs, target level: <beginner | career-capable | expert>)

**Pinned:** <tool/version, method or standard> · **Language:** <...> · **Time per TP:** <h>
**Based on:** <the learner's course files (list) | research (see research/) | both>
**Learner key:** <how the personal seed is derived, e.g. the first 6 letters of the learner's name → seed> [COPY-1]

## Target
<The level and the 3-6 capstone-grade capabilities, with acceptance criteria, taken from levels.md or the learner's goal.>

## Series map
| TP | Title | Objectives (observable) | Tree nodes | New | Reused | Debug moment | Deliverable |
|---|---|---|---|---|---|---|---|

## Alignment matrix [ALIGN-2]
| Objective / node | Trained in (TP §) | Checked by (step / test / rubric) | Assessed in (capstone / exam item) |
|---|---|---|---|

## Not practised [ALIGN-3]
<Topics from the source or tree that are left out, and why.>

## Fading plan [FADE-*]
<The guided/open ratio per TP, and where each topic switches from given commands to goals only.>

## Recurring thread and capstone [THREAD-*]
<The one dataset, project, board or scene that grows across the TPs; what the capstone integrates; the end-to-end run.>

## Environment [ENV-*]
<Install steps, the setup gate, a versions table, OS notes, cost and materials.>

## Safety [SAFE-*]
<For physical, electrical or security subjects: the safety gate that must be passed first. Otherwise "n/a: <reason>".>
```

---

## B. `TPnn-<slug>/TPnn.md` (one per session)

```markdown
# TP nn: <title>

| | |
|---|---|
| **Objectives** | 1. <observable act> 2. ... [ALIGN-1] |
| **Prerequisites** | <concepts and TPs> · entry check below [PREREQ-1] |
| **Duration** | <h> · guided/open ≈ <x>/<y> % |
| **Pinned** | <tool version, from the syllabus> |
| **You hand in** | <files, screenshots with your prompt or seed visible, answers> [DELIV-*] |
| **Your seed** | `<how to compute it>`. It changes your data or parameters [COPY-1] |

## 0. Entry check (5 min)
<3-5 questions, answers in a collapsed block or at the end.>

## 1. Setup gate [ENV-*]
<Exact steps. The gate: an "empty but running" result to reproduce before going on, with the expected output or screenshot.>

## 2. <Part title>
**Step 2.1.** <instruction, given in full in early TPs and as a goal only later>
```<command or code when it is given>```
> **Expected:** <exact output / value / screenshot / measurement with tolerance> [VERIFY-*]

> **Predict before you run:** <question> [KCHECK-*]
> **Explain after:** <why question, answered using your own numbers>

## n. Debug moment [DEBUG-*]
<A labelled planted bug, announced failure or silent-failure trap. State the symptom to observe, give hints in increasing strength, and say how to confirm the fix.>

## n+1. Measure / plot [MEASURE-*]
<Only when the nature needs it: what to plot, the axes and units, the expected shape or tolerance, how to interpret it.>

## n+2. Open task
<A goal only: acceptance criteria, no steps. It reuses the parts above.>

## Explain-back (hand in) [COPY-*, KCHECK-*]
<2-4 questions that can only be answered from your own run: your seed's numbers, your plot, your error message.>

## Self-assessment checklist
- [ ] <one line per objective, tied to a check>

## Going further (optional)
<1-3 stretch tasks toward the next level.>
```

Rules for the sheet:
- Every observable step has an **Expected** block [VERIFY-1].
- Put no solution of an open task in the sheet or in the starter files [SCAFF-*].
- Figures go in `figures/` with a caption saying what each one lets you verify [FIG-*].
- Starter files and data go in `starter/` and `data/`. Each one must run or load as given; check this yourself [SCAFF-*].
- When the TP builds on the previous one, its baseline (the end state of TPn−1) goes in this TP's `starter/`. The sheet never names a path inside `answers/` [THREAD-2, SCAFF-2].
- An old-tutorial trap box that is also this TP's planted bug shows the symptom only. Its fix lives in the key [DEBUG-9].
- Code blocks that mirror a file are generated from the file that ran, never retyped or rewrapped [CORR-11]. Never edit a sheet's code to fix the PDF layout; `md2pdf.py` handles long lines, lists after paragraphs, and code inside quotes. Indent nested lists by 4 spaces.

---

## C. `answers/TPnn-key.md` (kept apart from the sheet)

```markdown
# TP nn: answer key (keep closed until you have tried)

## Reference run
<Environment, version, date. The commands actually run, following the sheet's own procedure, and their real outputs, pasted from the run.> [CORR-2, CORR-10]

## Seed sweep [CORR-9, VERIFY-13]
| Keys run | How chosen | Reference result | Shipped check result |
|---|---|---|---|
| <n random> | random | <all pass / failures> | <all PASS / which fail> |
| <key> | min / max of <parameter> | ... | ... |
| <key> | branch: <seed-dependent case> | ... | ... |

## Step by step
<Each step: the answer, the reasoning, and why the common wrong answers fail.>

## Debug moment: diagnosis
<The cause, how to find it, and the fix.>

## Open task: one possible solution, and the rubric
| Criterion | 0 | 1 | 2 | 3 |
|---|---|---|---|---|

## Explain-back: what a good answer contains
<The points to find in the learner's own words. Values depend on the seed, so give the formula or the procedure that computes them.>

## Common errors
<A symptom → cause table.>
```

---

## D. Interactive HTML variant (only when the learner asks for it)

The Markdown stays the source. The HTML page adds:
- collapsible hints in increasing strength;
- a seed field that recomputes the learner's parameters in the page;
- self-check fields that compare the learner's entered value with the expected value or tolerance, for values that are not secrets.

Never put the answer key in the page. It keeps the TP's section order and works offline.
