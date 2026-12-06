# Templates: syllabus, TP sheet, answer key, instructor note

Copy these skeletons. Keep every section; write "n/a: <reason>" rather than deleting one, except in template B, where a component that does not apply is left out (PAGE-4). Bracketed rule IDs point to `design-rules.md`.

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
| TP | Title | Objectives (observable) | Tree nodes | New | Reused | Fundamental or scenario [STEP-6] | Debug moment | Deliverable |
|---|---|---|---|---|---|---|---|---|

## Alignment matrix [ALIGN-2]
| Objective / node | Trained in (TP §) | Checked by (step / test / rubric) | Assessed in (capstone / exam item) |
|---|---|---|---|

## Not practised [ALIGN-3]
<Topics from the source or tree that are left out, and why.>

## Order of learning [STEP-6]
<One line justifying the order: the fundamental tools first, each on its own small task, then the scenarios that combine them; the most-used skills first and the niche ones later, with the source of the ranking (levels, resources, the learner's course).>

## Look [PAGE-7]
<The nature's look line made concrete: the theme preset and its overrides (html/theme.json), where the palette and type come from, the tone, what the heroes and concept strips show.>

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

## B. `TPnn-<slug>/TPnn.md` (one per session): the step-card sheet

One Markdown source gives both faces: the HTML page (template D, the learner's default) and the printable PDF twin (`md2pdf.py`). Write it as cards, not as prose: a hero, a concept strip, then one card per action (PAGE-1, PAGE-2). The budgets of PAGE-3 apply, and `md2html.py --budget TPnn/TPnn.md` must pass. A component that does not apply is left out, not written as "n/a". Rule ids never appear in the sheet itself (PAGE-4): the table after the skeleton maps each part to its rules.

````markdown
# <What the learner builds today, as a goal>

*TP nn · <h> · guided/open ≈ <x>/<y> %*

<One lead line: what you make, and why it matters.>

- <goal chip: an observable target, e.g. **0.8 × 0.3 × 0.4 m** from your card>
- <2-4 chips; together they are the objectives>

![<what the finished result shows>](figures/hero.png "Your goal")

> **About this TP**
>
> | | |
> |---|---|
> | **New · reused · jump** | <the one concept; the tool or tool chain> · <earlier TPs> · <small/medium/large, why> |
> | **You need** | <concepts, TPs, host language> · entry check below |
> | **Pinned** | <tool version, from the syllabus> |
> | **You hand in** | <files, screenshots with your key visible> |
> | **Your seed** | <how to get your card>. It changes <what> |

> **Safety:** <physical, electrical or security subjects only: the hazard and the one rule, repeated at the step where it applies. Always visible, never in a fold or the setup block.>

> **Entry check (5 min)**
>
> 1. <3-5 short questions; answers in "Answers to the entry check" at the end>

### <Concept as a short claim> {.concept .tool}

![<what the diagram shows>](figures/c1.svg)

<One or two sentences.>

<At most 3 concept cards: .you (orange) when it is about what the learner sets, .tool (cyan) when about what the tool computes.>

## Before you start {.setup}

<One visible line: what the gate proves. Then the setup gate (TP01, or when the environment changes) or the baseline copy rule (TP02 on): numbered short steps, each with its "You should see:" line, and the failure table.>

## <Part title> (<min>) {.part}

### <Verb title, at most about 6 words> {.step}

<The do line: one sentence per action, keys as <kbd>Ctrl</kbd> <kbd>A</kbd>, menu paths as **Object › Apply › Scale**.>

![<what the picture shows: the control, and the value that results>](figures/s1.png)

**Legend:** orange 1 = you type · cyan 2 = the tool fills in

**You should see:** `<the exact line or value>` <instead of a picture when the result is text>

> **Why <short question>?** <One or two sentences, only for a technical, context-specific or tool-specific detail.>

### <Verb title> {.step}

<Do line.>

![<the control, before the surprising result>](figures/s2.png)

> **Guess first:** <the prediction prompt, before a surprising result>
>
> **Reveal:** ![<the result>](figures/s2_result.png)
>
> <The answer, with the value.>

### Checkpoint {.check}

- <2-4 states to check by eye>

> **Let the script check it**
>
> ```powershell
> <the one command of the shipped check>
> ```
>
> Last line: `<the PASS line>`

## Debug moment: <the symptom, as a title> (<min>) {.part}

### <Find and fix: verb title> {.step}

<The symptom, the number of faults, and where the evidence lives, in one or two sentences.>

![<the symptom>](figures/debug_symptom.png)

**Hints** (increasing strength):

1. <points to evidence>
2. <points closer>
3. <names the place to look, never the fix>

## Open task: <goal> (<min>) {.part}

- <acceptance criteria as goal chips; no steps>

### Checkpoint {.check}

- <how the learner knows the open task is done>

## Hand in {.check}

- <the files, as in the header and the syllabus row>
- <2-4 explain-back questions, answered with your own numbers>

> **Graded parts, limits and the paper item**
>
> <Format, limits, evidence, time; the graded parts, the paper transfer item included; what is not graded; the self-assessment checklist.>

> **Going further**
>
> <1-3 optional stretch tasks.>

## Check yourself: the runs behind your predictions

<The outputs that answer predictions not written as guess boxes, pasted from real runs, in step order.>

## Prediction answers

<For each prediction prompt: the answer with its value, and why.>

## Answers to the entry check

<One line each.>

---

<Footer: one line naming the pinned version of the pictures and outputs, and any step not yet clicked through by a person.>
````

| Part of the sheet | Rules |
|---|---|
| Hero chips, "About this TP" | ALIGN-1, STEP-1, PREREQ-1, ENV-1, DELIV-1, COPY-1 |
| Safety box (visible, before the setup) | SAFE-1, SAFE-3, PAGE-1 |
| Entry check and its answers | PREREQ-1, KCHECK-6 |
| Concept strip | PAGE-1, PREREQ-2 |
| Before you start | ENV-2, ENV-4, THREAD-2 |
| Step cards, "You should see", legend | PAGE-2, PAGE-5, VERIFY-1, VERIFY-2, FIG-2, FADE-1 |
| Folded "why?" | PAGE-1, PAGE-4 |
| Guess and reveal; "Check yourself"; "Prediction answers" | KCHECK-1, VERIFY-3 |
| Checkpoint with its folded check | VERIFY-7, VERIFY-8, VERIFY-12 |
| Debug moment and hints | DEBUG-1, DEBUG-2, DEBUG-9 |
| Open task | FADE-1, SCAFF-8 |
| Hand in | DELIV-1, ALIGN-4, KCHECK-5, COPY-3 |
| Footer | PAGE-4, CORR-10, ENV-3, FIG-3 |

Rules for the sheet:
- One action per step card, with a picture, a diagram or a "You should see:" line, within the PAGE-3 budgets [PAGE-2, PAGE-3]. Words that do not help the learner act or check move out [PAGE-4]: rule tags, author notes and provenance go to the key or `INSTRUCTOR.md`; long listings fold or stay in the check script; the setup folds.
- Every observable step shows its expected result: the annotated picture, or the exact "You should see:" line [VERIFY-1].
- Put no solution of an open task in the sheet or in the starter files [SCAFF-*].
- Pictures and diagrams go in `figures/`, each with an alt text saying what it lets you verify. GUI pictures are real annotated captures (`references/gui-captures.md`), and diagrams keep their SVG or text source [FIG-*, PAGE-8].
- Starter files and data go in `starter/` and `data/`. Each one must run or load as given; check this yourself [SCAFF-*].
- When the TP builds on the previous one, its baseline (the end state of TPn−1) goes in this TP's `starter/`, copied by the syllabus's one copy rule. The sheet never names a path inside `answers/`, not even for a prediction answer [THREAD-2, SCAFF-2, VERIFY-3].
- A planted bug's fix appears nowhere in this TP's learner material: not in the trap box, cards, hints, objectives, figures or starters. It lives only in the key. Plant bugs on what an earlier TP taught [DEBUG-2, DEBUG-9].
- A prediction's answer is either a folded "Reveal" right after its guess prompt, or in the two closing sections; no predicted value appears above its prompt [VERIFY-3, KCHECK-1].
- No card, example, hint or trap box meets a graded criterion of the open task [SCAFF-8].
- The sheet, its captions and its starter comments never cite author tools, review rounds or evidence logs [DELIV-7].
- Code blocks that mirror a file are generated from the file that ran, never retyped or rewrapped [CORR-11]. Never edit a sheet's code to fix the PDF layout; `md2pdf.py` handles long lines, lists after paragraphs, and code inside quotes. Indent nested lists by 4 spaces.
- A fix to the sheet cuts as many words as it adds [PAGE-6].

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

## D. The HTML page: the learner's default face

The Markdown sheet (template B) is the one source. `scripts/md2html.py` renders it as one self-contained page, `html/TPnn.html`, in look A's structure (hero, concept strip, step cards, checkpoint), and `scripts/md2pdf.py` renders the same source as the printable twin. Build both for every sheet; the page is what the learner opens first. The page keeps the sheet's section order and content (code blocks byte for byte, tabs included) and works offline. CSS and scripts are inline, images are embedded as data URIs (or referenced relatively with `--link-images`), local SVG files are inlined, fonts are system stacks, and nothing is fetched from the network. md2html.py never writes Markdown.

```text
python md2html.py TPnn/TPnn.md html/TPnn.html --theme <preset | html/theme.json> --seed html/seed.js --checks html/checks.json --deny tools/deny.txt --enforce-budget
python md2html.py --check html/TPnn.html --deny tools/deny.txt --source TPnn/TPnn.md
python md2html.py --budget html/TPnn.html        (or TPnn/TPnn.md, rendered in memory)
python md2html.py --hash-check <id> <value> [--tol <t>]
python md2html.py --test-seed html/seed.js --ref <module.py:function | "command"> --keys <keys.txt> [--node <path>]
python md2pdf.py TPnn/TPnn.md TPnn/TPnn.pdf
```

Every mode reports PASS (exit 0), FAIL (exit 1) or ENV ERROR (exit 2: node or a file missing, a reference that crashes, a usage error) [VERIFY-14]. A build ends with `--check` on the page it wrote, and with `--budget` when `--enforce-budget` is given [PAGE-3].

**Components in the Markdown** (one source, two faces):

| Component | Write in the sheet | The page shows | The PDF twin shows |
|---|---|---|---|
| Hero | `# Title`, then `*TP nn · 2.5 h · …*` (italics only), a lead line, a bullet list, and `![alt](figures/hero.png "Your goal")` | the tag pill, the title, the lead and the goal chips beside the big picture with its caption | the same lines and the picture, in order |
| Concept card | `### Claim {.concept .tool}` (or `.you`), an SVG image, one or two sentences; at most 3 in a row | a strip of up to 3 cards, the diagram on top, the title in the card's colour | a small heading, the diagram, the text |
| Step card | `### Verb title {.step}`, then the do line as the first paragraph, then pictures | a numbered card (the count restarts at each `{.part}` heading) with a large do line | "n. Verb title" as a heading |
| Keys and menus | `<kbd>Ctrl</kbd> <kbd>A</kbd>`; `**Object › Apply › Scale**` | key caps; the path in the "you" colour | monospace keys; bold path |
| Pictures side by side | two or more images in one paragraph | a row of pictures | the pictures one after another |
| Legend | `**Legend:** orange 1 = you type · cyan 2 = Blender fills in` | coloured numbered dots | the same line |
| You should see | `**You should see:** \`RESULT check: PASS\`` | a line marked in the "tool" colour | the same line |
| Safety box | a quote starting `> **Safety:**` (or Danger, Warning, Scope) | a red-bordered box, always open; the build refuses one inside the setup block | a quote |
| Folded "why?" | a quote starting `> **Why …?**` followed by the text, or a quote whose first paragraph is only a bold label (`> **Your numbers**`) | a closed fold with that label | a quote |
| Guess and reveal | `> **Guess first:** …` and, in the same quote, `> **Reveal:** …` then the answer | a dashed box; the answer folded under "Reveal" | the prompt, then "Answer: Your guesses at the end"; the reveals are printed under "Your guesses: the answers" at the end |
| Checkpoint | `### Checkpoint {.check}` (or `## Hand in {.check}`): a list, then a folded quote with the command | a green box with its fold | a heading, the list, the quote |
| Setup block | `## Before you start {.setup}`: one visible line, then the steps | the heading and the first line, the rest folded | everything, in order |
| Hints | a paragraph starting "Hints" with "increasing strength", then a numbered list | one closed "Hint n" fold per item | the numbered list |
| Closing sections | headings "Check yourself…", "Prediction answers", "Answers to the entry check" | their content folded behind "Show" [VERIFY-3] | the sections |
| Footer | after a last `---`, one paragraph, no heading after it | a small footer line | the same line |

For a sheet in another language, pass `--hints-label <regex>`, and `--labels labels.json` with any of `guess`, `reveal`, `legend`, `see`, `safety` (regexes) and `setup` (the fold's label). The PDF twin recognises the English "Guess first" and "Reveal" only.

**The theme** [PAGE-7]. `--theme` takes a preset or a JSON file that starts from a preset and overrides its colour variables. The presets are `studio` (a dark tool interface: look A's greys, orange and cyan, Inter through the system stack), `lab` (light, technical) and `atelier` (warm paper, a serif). The nature's look line names the preset and what to take from the tool. Example, `html/theme.json`: `{"preset": "studio", "--you": "#f5a623", "--tool": "#40d2ff"}`. The keys are the preset's variables (`--bg`, `--panel`, `--panel2`, `--ink`, `--dim`, `--line`, `--you`, `--tool`, `--on-accent`, `--you-soft`, `--good`, `--bad`, `--code`, `--check-bg`, `--check-line`, `--font`, `--mono`, `scheme`). A value with `url(`, `@` or a semicolon is refused, so a theme cannot load a font or an image from the network. Use the same `--you` and `--tool` colours in `annotate.py` and in the SVG diagrams. A diagram's neutral strokes must read on both the page and paper, so use a mid grey, not white.

**The seed module** (`html/seed.js`, one per series) is a classic script, inlined into the page. Its contract:
- It defines `function tplabSeed(key)` with `function` or `var`, never `export` or a top-level `let`/`const` only, so the same file runs inlined and in the test harness. It may add `if (typeof module !== "undefined") module.exports = { tplabSeed };`.
- `tplabSeed(key)` returns a flat object of the learner's parameters (numbers, strings, or arrays of them), named as in the sheet. For an unusable key (empty, no letter or digit), it returns `{ error: "<what to fix>" }`, and the page shows that message (an empty field shows a prompt instead) [VERIFY-13].
- **It shows only what this TP gives the learner.** The module is learner material, so its code and its output pass the leak check [SCAFF-2]. It never ports a function the learner writes in this TP, and never shows a value the sheet asks them to compute or predict. A TP in which the learner writes the seed function itself is built without `--seed`, or with a reduced module. The deny list carries that TP's TODO and open-task answer tokens, not only its debugging fixes. Seen when this tool was first run: a series' full seed module put the TODO functions and the open task's reference algorithm into the first TP's page, the very TP in which the learner writes them.
- Optional: `var TPLAB_EXAMPLE_KEYS = [...]`. The page then marks every key whose result equals an example key's result as "example key, not your hand-in", so spelling variants are caught too [COPY-1].
- It uses no network and no storage. Port integer arithmetic exactly: `Math.imul(...) >>> 0` for 32-bit hashes, `BigInt` where a product passes 2^53 (a linear congruential generator does), and Python's floor `%` and `//` where the reference uses them on negative numbers.
- **Test the port before publishing:** `--test-seed` runs `tplabSeed` in node over a keys file and compares each result with the reference implementation, field by field, and prints a diff for each mismatch. The reference is `module.py:function` (a Python function from key to dict) or a command that reads one JSON key per line on stdin and prints one JSON object per line. The keys file has one key per line, and a blank line is the empty key; use the CORR-9 sweep keys plus the empty key, upper case, spaces, accents and digits only. Error texts are compared by presence only.

**Self-checks** compare a value the learner types with the expected one, without the page holding the value:
- `html/checks.json` holds only salted SHA-256 digests. Make each entry with `--hash-check` from a value of a real run [CORR-13], then add `"after": "<start of a heading>"` (the check goes at the end of that section, inside its card) and `"label"`. The build refuses any other field, so a plain value cannot slip in.
- **exact** checks are for words and integers: the text is NFC-normalised, trimmed, lower-cased, with spaces collapsed, and plain decimals are canonical ("3.0" = "3").
- **band** checks (`--tol t`) are for measured numbers: the digests cover bands of width t/2 (or `--width`) around the value. The page accepts every value within ±t, and can accept up to one band width beyond it. A decimal comma is accepted.
- The page compares digests with `crypto.subtle`, or with an inline SHA-256 when that is missing. Python builds and the page checks with the same normalisation; test both on a few inputs when you change it.
- **Say plainly what a digest does not do.** It keeps the value out of the page's source, but a value with few possibilities (a small integer, a yes/no) can be found by trying them all. Use self-checks for learning feedback, never for graded items. A value that depends on the learner's seed cannot be hashed into a page shared by every key: leave it to the shipped check script, and say so in the sheet.

**Never in the page:** the answer key, anything read from `answers/`, a planted bug's fix, an open task's solution. `--check` fails on a path inside `answers/`, on any value of the series' deny list (the key's answer tokens, kept in the author's tree and never handed out [DELIV-7]), on an external URL in an attribute or CSS rule that loads a resource (`src`, `srcset`, `<link href>`, `url()`, `@import`; ordinary `<a href>` links are fine, but a web-font link is not), on a network call in an inline script, and, with `--source`, on a heading sequence, code block or table count that differs from the sheet [SCAFF-2]. The build refuses an input under `answers/`, an output that is not `.html`, and an SVG with a script, an event handler or an outside link.

**The budget check** (`--budget`) measures the page as the learner sees it [PAGE-3]. Words are counted on the visible text, with the bodies of closed folds, scripts, styles, SVG text and code blocks left out. Summaries, legends and step numbers count. Pictures are `<img>` elements, folded ones included, and SVG diagrams are counted apart. It reports the components found, the words, pictures and do-line sentences of every step card, the concept cards, the hero, the longest paragraph and visible code block, and any rule tag in the learner text. It exits 1 when a limit is exceeded or the sheet has no step cards. A sheet given as `.md` is rendered in memory first.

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

## Page notes [PAGE-4, PAGE-6]
<What left the learner pages: for each TP, the rule ids behind each section, how each picture and value was made (states set by a script, values read by a script, clicked through by a person on <date>), and the `--budget` word count before and after every fix round.>

## GUI click-through [CORR-10]
<The protocol (each GUI step in order, what to save, the captures to take), the diff tool, and the log of who ran it, when, and on which version.>
```
