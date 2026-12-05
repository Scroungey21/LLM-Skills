# Templates: syllabus, TP sheet, answer key, instructor note

Copy these skeletons. Keep every section; write "n/a: <reason>" rather than deleting one. Bracketed rule IDs point to `design-rules.md`.

---

## A. `00-syllabus.md` (one per series)

```markdown
# <Subject>: lab series (<n> TPs, target level: <beginner | career-capable | expert>)

**Pinned:** <tool/version, method or standard> · **Language:** <...> · **Time per TP:** <h>
**Based on:** <the learner's course files (list) | research (see research/) | both>
**Learner key:** <how the personal seed is derived, e.g. the first 6 letters of the learner's name → seed; who assigns it when someone grades; the shipped config is empty and the example keys are refused> [COPY-1, COPY-2]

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

## Personalisation [COPY-*]
<What the seed changes in each TP: numbers, and from TP01 on, the structural variants (which fault is silent, which constraint applies).> [COPY-4]

## Recurring thread and capstone [THREAD-*]
<The one dataset, project, board or scene that grows across the TPs; what the capstone integrates; the end-to-end run.>

**Baseline copy rule** (one rule for every TP) [THREAD-2]: <run the previous TP's check; copy only the files of the checks that fail, one file per command; safe to repeat; never over the learner's own files.>

## Learner package [DELIV-7]
| When | The learner receives |
|---|---|
| At the start | <00-syllabus, TP01 folder> |
| After the hand-in of TPn−1 | <TPn folder, with its baseline in starter/> |
| After the hand-in of TPn | <TPn key> |
| Never | <answers/ beyond released keys, author tools, review files, research notes, the instructor note> |

**Delivery rule:** <TPn's folder comes after TPn−1's hand-in, because its baseline holds TPn−1's answers. For self-study: this rests on your honour.>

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
| **Objectives** | 1. <observable act> 2. ... (re-derived from the finished sheet) [ALIGN-1] |
| **New · reused · jump** | <the one concept of the syllabus row, its parts; the tool or tool chain> · <earlier TPs> · <small/medium/large, why> [STEP-1] |
| **Prerequisites** | <concepts, TPs, and any host language the open tasks need> · entry check below [PREREQ-1] |
| **Duration** | <h> · guided/open ≈ <x>/<y> % |
| **Pinned** | <tool version, from the syllabus> |
| **You hand in** | <files, screenshots with your prompt or seed visible, answers> [DELIV-*] |
| **Your seed** | `<how to compute it>`. It changes your data or parameters [COPY-1] |

## 0. Entry check (5 min)
<3-5 questions, answers in a collapsed block or at the end.>

## 1. Setup gate [ENV-*]
<Exact steps. The gate: an "empty but running" result to reproduce before going on, with the expected output or screenshot. A failure table whose every fix was run to the gate's PASS. From TP02 on: run the previous TP's check, then the baseline table "failing check → file to copy" (THREAD-2).>

## 2. <Part title>
**Step 2.1.** <instruction, given in full in early TPs and as a goal only later>
```<command or code when it is given>```
> **Expected:** <exact output / value / screenshot / measurement with tolerance; varying parts marked "(varies: ...)"> [VERIFY-*]

> **Predict before you run:** <question> [KCHECK-*]
> **Expected:** <what to look at only; the run that answers the prediction is in "Check yourself" at the end> [VERIFY-3]
> **Explain after:** <why question, answered using your own numbers>

## n. Debug moment [DEBUG-*]
<A labelled planted bug, announced failure or silent-failure trap, planted on what an earlier TP taught. State the symptom to observe, give hints in increasing strength that point to evidence (never to the fix), and say how to confirm the fix.>

## n+1. Measure / plot [MEASURE-*]
<Only when the nature needs it: what to plot, the axes and units, the expected shape or tolerance, how to interpret it.>

## n+2. Open task
<A goal only: acceptance criteria, no steps. It reuses the parts above.>

## Explain-back (hand in) [COPY-*, KCHECK-*]
<2-4 questions that can only be answered from your own run: your seed's numbers, your plot, your error message.>

## Deliverable and graded parts [DELIV-1, ALIGN-4]
<Files (the same list as the header and the syllabus row), format, limits, evidence, time; the graded parts, the paper transfer item included; what is not graded.>

## Self-assessment checklist
- [ ] <one line per objective, tied to a check>

## Going further (optional)
<1-3 stretch tasks toward the next level.>

## Check yourself: the runs behind your predictions [VERIFY-3]
<Read after you have written each prediction. The Expected blocks that show a predicted value, pasted from real runs, in step order.>

## Prediction answers [VERIFY-3, KCHECK-1]
<For each prediction prompt: the answer with its value, and why. Never in the key.>
```

Rules for the sheet:
- Every observable step has an **Expected** block [VERIFY-1].
- Put no solution of an open task in the sheet or in the starter files [SCAFF-*].
- Figures go in `figures/` with a caption saying what each one lets you verify [FIG-*].
- Starter files and data go in `starter/` and `data/`. Each one must run or load as given; check this yourself [SCAFF-*].
- When the TP builds on the previous one, its baseline (the end state of TPn−1) goes in this TP's `starter/`, copied by the syllabus's one copy rule. The sheet never names a path inside `answers/`, not even for a prediction answer [THREAD-2, SCAFF-2, VERIFY-3].
- A planted bug's fix appears nowhere in this TP's learner material: not in the trap box, cards, hints, objectives, figures or starters. It lives only in the key. Plant bugs on what an earlier TP taught [DEBUG-2, DEBUG-9].
- Prediction answers and the Expected blocks that reveal them go in the two closing sections; no predicted value appears above its prompt [VERIFY-3, KCHECK-1].
- No card, example, hint or trap box meets a graded criterion of the open task [SCAFF-8].
- The sheet, its captions and its starter comments never cite author tools, review rounds or evidence logs [DELIV-7].
- Code blocks that mirror a file are generated from the file that ran, never retyped or rewrapped [CORR-11]. Never edit a sheet's code to fix the PDF layout; `md2pdf.py` handles long lines, lists after paragraphs, and code inside quotes. Indent nested lists by 4 spaces.

---

## C. `answers/TPnn-key.md` (kept apart from the sheet)

```markdown
# TP nn: answer key (keep closed until you have tried)

## Reference run
<Environment, version, date. The commands actually run, following the sheet's own procedure, and their real outputs, pasted from the run; each block names its output file. GUI steps: "clicked through by a person on <date>" or "not run: needs a person". Items not run: "not run: <reason>".> [CORR-2, CORR-10, CORR-13]

## Spec-minimal runs [CORR-12]
| Task / TODO | Spec-minimal result | Negative controls (each must miss) |
|---|---|---|

## Seed sweep [CORR-9, VERIFY-13]
<The sweep log's name; its input hashes are recomputed by the series check [CORR-14]. No key may end in an ENV ERROR [VERIFY-14]. Where the seed space is finite: the margin proof over every seed.>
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

---

## E. `INSTRUCTOR.md` (series root, never handed to the learner) [DELIV-7]

```markdown
# <Subject>: instructor note

## Delivery
<The learner-package table and the delivery rule, as in the syllabus; how keys are assigned and checked against the class list [COPY-2].>

## Author tools
| Tool | What it does | Reads | Writes or rewrites (by-products included) | Outcomes and exit codes |
|---|---|---|---|---|
| <tools/run_reference.py> | <...> | <...> | <answers/ref/out/*.txt; __pycache__> | PASS 0 · FAIL 1 · ENV ERROR 2 [VERIFY-14] |

## Evidence
<Each evidence log, the inputs whose hashes it records, and the check that recomputes them [CORR-14]; the mutation script and its last result [CONSIST-11].>

## GUI click-through [CORR-10]
<The protocol (each GUI step in order, what to save, the captures to take), the diff tool, and the log of who ran it, when, and on which version.>
```
