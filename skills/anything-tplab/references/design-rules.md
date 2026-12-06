# Design rules for a TP series

These rules apply to every TP and every series this skill writes, whatever the subject. `subject-natures.md` adds the rules for each nature, `anti-patterns.md` lists the defects with checks, and `critic-rubric.md` scores the result.

How to read a rule:
- **ID**: stable, so a critic can cite it.
- **Rule**: imperative.
- **Why**: one line, cause → effect.
- "Seen:" notes are generic evidence from real course material.
- "(gap: proposed)": the material never showed this. The rule comes from tool research or judgement.

The reader is a self-learner, often with no teacher. Wherever a classroom relies on a teacher, these rules swap in something the learner can do alone (section 18).

---

## 1. Learning objective and alignment

- **ALIGN-1.** Open each TP with 1–3 objectives. Each one names an observable act on a named object, for example "place three boxes in a row with flexbox" or "measure the speedup for P = 1, 2, 4". Never write "get familiar with X". Set the objectives first, then re-derive their lines from the finished sheet: every number or observable an objective names appears in the Expected of a step that objective feeds, and no objective holds an answer token (SCAFF-2). *Why:* a generic objective hides the target skill → the learner cannot tell what to practise or when they are done. Seen: the same "basic tags" objective reused for CSS and forms labs. Seen in reviews: objective lines that kept counts from an earlier draft of another section, or printed the answer to a prediction.
- **ALIGN-2.** Before writing any TP, build an alignment matrix: *objective → TP step that trains it → check that verifies it → final assessment item*. Each assessed item must have been trained in the same form, with the same tool and vendor. Each trained skill must be checked somewhere. *Why:* in the material this was the most common defect (two subjects in three). Exams tested skills that no lab trained, and labs trained skills that nothing checked → effort and grade come apart.
- **ALIGN-3.** List every topic of the syllabus or source lesson with its TP. Under "not practised", name the topics left out; a niche skill can be left out or moved to "Going further" on the grounds of its low use (STEP-6). Never promise a lab, tool, chapter or project that the series does not deliver. *Why:* a promise that is never delivered leaves the learner hunting for missing material. Seen: "Python for data structures", a framework chapter and three troubleshooting labs, all announced and never delivered.
- **ALIGN-4.** If the learner faces a paper exam, end each TP with one transfer item in exam form (by hand, no machine) built on the same skill, and list it in the TP's graded parts. *Why:* lab skills done with a tool do not transfer by themselves to a paper exam that forbids the tool.

## 2. Prerequisites and the gap between lesson and practice

- **PREREQ-1.** Open each TP with a prerequisites box: the concepts and earlier TPs it assumes, plus a 3–5 question entry check with answers hidden. If the learner fails it, link back to the lesson. Name every language or notation the open tasks need, including a host language that is not the subject (the scripting language of a database shell, the formula syntax of a spreadsheet), and test it in the entry check. *Why:* a missing prerequisite looks like a failure on the new topic → the learner debugs the wrong thing.
- **PREREQ-2.** Use nothing (command, API, function, formula, notation, metric) that no earlier lesson or TP taught. If a TP needs it, put a half-page reference card in the TP, with a worked example. Define every graded metric (speedup, efficiency, p-value...) before the first TP that grades it. Build a TP's cheat sheet from its own cards and steps, never from the key: it lists nothing the steps do not teach. *Why:* in the material, untaught job-control keys, solver syntax, tool functions and speedup formulas each first appeared inside the task → the TP turns into a hunt for documentation. Seen in a review: a cheat sheet copied from the key listed an operator that no card taught, and a graded query needed it.
- **PREREQ-3.** State every convention the answer depends on: units and prefixes, currency, sign and priority conventions, the depreciation or timing rule, the scheduling assumption. Flag each conversion you make on purpose. *Why:* unstated conventions → two correct answers differ, or a wrong power of ten passes unnoticed.
- **PREREQ-4.** Keep the lesson and the TP in one world: the same names, addresses, topology and tool vocabulary. Where the tool's term differs from the lesson's (for example "table" in the tool vs "column family" in the lesson), print the mapping. *Why:* a learner who has to translate between two worlds makes errors that belong to neither.

## 3. Fading from guided to open

- **FADE-1. Inside a TP**, go from a worked example to a completion task (fill holes), then a modification (change one condition), then a free task. The last exercise of each TP is open. *Why:* each step removes one support → the learner reaches independence inside one session.
- **FADE-2. Across a topic**, the first TP on each new tool or topic starts guided again, and later TPs on it fade. *Why:* a new tool resets competence → full openness on a new tool means failure on setup, not on the skill.
- **FADE-3. Across the series**, aim for these shares of instructions that are spelled out (exact commands or code), against tasks the learner decides alone:

  | Point in the series | Guided / open |
  |---|---|
  | TP 1–2 (setup and first contact) | about 80 / 20 |
  | first third | about 60 / 40 |
  | middle third | about 40 / 60 |
  | last third | at most 30 / 70 |
  | capstone | at most 10 / 90 |

  State the ratio in each TP header. *Why:* in the material, series stuck at 95 % guided trained only clicking. A jump from fully named functions to "implement X" with no starter was larger than the content jump → both failed.
- **FADE-4.** For a core skill, give it twice: once with every command, once with blanks to fill and a reference appendix that the learner tries not to open. *Why:* recalling the syntax is a separate skill from following it.
- **FADE-5.** Withdraw the method in stages. First name the method in the statement, then list the candidate methods, then leave it free. Fix simplifying assumptions first, and release them later. *Why:* choosing the method is the hardest step → withdraw it last.
- **FADE-6.** Every walkthrough step that installs, clicks or configures gets either a prediction before it or a "what would happen if ..." question after it. Each walkthrough TP has at least one decision the learner makes alone. *Why:* pure walkthroughs let a learner finish every step without understanding any of them.

## 4. Figures and screenshots

- **FIG-1. When a figure is required.** Add one when:
  - the object is itself a picture (circuit, topology, automaton, UML diagram, relation, domain);
  - geometry or orientation defines the unknown (angles, field directions, port numbers);
  - a GUI step has several similar controls;
  - the expected result is visual (page, dashboard, frame);
  - hidden state must be seen (pointer links, object lifetimes, packet flow).

  *Why:* in these cases text alone lets the learner pick the wrong object → the error is in reading, not in the skill. Seen: an electrostatics problem with no figure, whose correction had to draw it.
- **FIG-2. GUI screenshots.**
  - One screenshot per decision.
  - Box or arrow the exact control: orange for what the learner does, cyan for what the tool changes (PAGE-5).
  - Show the filled dialog, not the empty one.
  - Say which defaults to keep and which fields to leave empty.
  - Crop tight, at readable resolution.
  - Add the reference value the learner should then see.

  *Why:* most "I clicked something else" errors come from similar buttons → one marked decision per image removes the ambiguity.
- **FIG-3.** Every screenshot and sample output is taken on the pinned version (ENV-1). State the version in the caption, or once in the page's footer line for all its pictures (PAGE-4). *Why:* a learner cannot tell a version difference from their own error.
- **FIG-4.** A target image must agree with its own data and with the instructions. Check counts, labels and text against the statement, and every number against the run it comes from (CORR-13). *Why:* once a target is caught being wrong, the learner stops trusting all targets.
- **FIG-5.** For UIs that change often (cloud portals, online tools), name the exact fields and values instead of showing screenshots, and make the learner take the screenshots as evidence. *Why:* a portal screenshot goes stale within months, but field names last longer.
- **FIG-6.** Keep every diagram as text source (Mermaid, Graphviz DOT, SVG, a table) next to the rendered image. The text source is the real source: render the image from it, or write both from the same code, so that every label and number in the image is in the source. Every number a figure prints comes from a run (CORR-13). *Why:* a diagram that exists only as an image cannot be searched, copied, diffed or checked by a script. Seen in a review: the `.mmd` files were descriptions while a separate script drew the PNGs, which then printed a duration no run produced and a fix the source did not show.
- **FIG-7. How to produce a figure as an AI**, in this order of preference (gap: proposed):
  1. **Real capture on the pinned install with your tools**:
     - a browser or desktop screenshot;
     - a headless render (`--write-movie` frames, `kicad-cli pcb render`, a Blender Workbench render);
     - a plot from the actual run.
  2. **An official documentation image**, linked or embedded with attribution, and only if its licence allows reuse (see `research-workflow.md` R5; otherwise link only).
  3. **A generated diagram or plot** (Mermaid, DOT, SVG, matplotlib), made from the same data or code as the statement.
  4. **As a last resort, a precise description**: every element, label, position and value; marked "figure described, not shown".

  Never invent a screenshot of a UI state you did not observe. Rung 4 never stands in for running a GUI walkthrough: the steps themselves are done once by a person (CORR-10), and that click-through supplies the rung-1 captures. *Why:* an invented UI state looks authoritative and is wrong → it teaches a false path.
- **FIG-8.** When the learner must read a value from a figure, make the reading gradable: print the counts on histogram bars, draw dashed reference lines, print the axis scale, and use exact values for first readings. *Why:* "estimate the median" from an unmarked figure grades eyesight, not method.
- **FIG-9.** Print each convention on the figure: in/out-of-page symbols, angle orientation, port numbers, units. *Why:* a sign or direction error caused by an unstated convention is not a reasoning error.
- **FIG-10.** In sensory subjects (music, film, painting, language listening), put the primary material (audio, clip, plate) next to every item named. *Why:* a genre that the learner never hears cannot be recognised.

## 5. Expected outputs and self-verification

- **VERIFY-1.** After every step that produces an observable result, give the expected result in a form the learner can check:
  - exact console text or log line;
  - row count or ids;
  - a value with its tolerance;
  - a status code;
  - a state named by a command;
  - a target figure.

  On the learner page the expected result is the step card's annotated picture or its one "You should see:" line; a longer listing folds, or is printed by the shipped check (PAGE-2, PAGE-4).

  *Why:* in the material, the missing expected output was the most frequent single defect → a plausible wrong result passes, and the learner learns the wrong thing with confidence. Seen: a timing task finished with 400 ms instead of 1 s because no behaviour was stated.
- **VERIFY-2.**
  - When the output is text, give it as text, never as a screenshot of another machine.
  - Mark the parts that vary by machine ("addresses will differ"; "timing varies"), in one fixed form across the series (for example `(varies: ...)` after the line) that the series check reads as a wildcard.
  - Date and version every sample.

  *Why:* the learner must know which differences are errors and which are normal. Seen in a review: the series check failed a line that the sheet marked "varies", because the marker was free text.
- **VERIFY-3.** When the point of a step is understanding, show its expected result only after the learner writes a prediction.
  - Put the prediction answers, and every Expected block that shows a predicted value, in the sheet's own closing sections ("Check yourself: the runs behind your predictions", then "Prediction answers"; template B). The step keeps a short Expected line that says what to look at and points to that section.
  - Never put them in the key: a prediction reveal is not key content, and no sheet sends the learner into `answers/` (CORR-1, SCAFF-2).
  - A predicted value appears nowhere before its prompt either: not in an earlier step's Expected, a header, an objective or a figure (KCHECK-1).
  - A guess-and-reveal (PAGE-1) is the one exception to the closing sections: its answer sits right after the prompt, written as a "Reveal" paragraph, and stays folded until the learner opens it. The HTML folds it in place; the printable twin moves it to a closing section "Your guesses: the answers" (template D).

  *Why:* an answer shown before the prediction removes the prediction. Seen in reviews: sheets pointed into the full key ten times for prediction answers, so the learner opened the file that also held the open-task solutions; and an earlier step's Expected block answered a later prediction.
- **VERIFY-4.** Every number the learner computes or measures gets a tolerance and a sanity bound. Examples: resistor tolerance and meter loading; v < c; α > 0; the plausible range of an impedance; the expected order of magnitude (gap: proposed). *Why:* power-of-ten errors were the most common error in computed physical values, and no material stated a tolerance → a stated range catches them at once.
- **VERIFY-5.** Choose inputs so that the correct output is easy to recognise:
  - one constant value everywhere;
  - a known total;
  - a planted known answer (a known open port, a known password, a known missing record).

  *Why:* a known result lets the learner check without a reference run, and shows a silent failure at once.
- **VERIFY-6.** Build in redundant verification:
  - the same quantity by two methods;
  - a hand result first, then the tool on the same data;
  - a library function as referee for the learner's own implementation;
  - the first rows of a hand table must equal the program's first rows.

  Say explicitly that the two must agree. *Why:* agreement between independent routes is the cheapest proof, and disagreement locates the error.
- **VERIFY-7.** Pair each command family with the command that reveals the resulting state (`ls -l`, `ip neigh`, `show vlan brief`, `SELECT` after `UPDATE`). End each TP with a validation table: each check, the command that shows it, and the expected result. *Why:* many results are side effects that the action itself never displays.
- **VERIFY-8.** Where the tool allows it, give machine checks:
  - an assert after each code step, whose message names the missing step;
  - a `check` script that prints PASS or FAIL and returns an exit code;
  - the tool's own checker (simulator completion score, `--check-only`, ERC/DRC exit codes, test runners).

  *Why:* feedback at the moment of error works without a teacher.
- **VERIFY-9.** Never accept an exit code alone as proof. Check that the artefact exists and has the expected size, count and content. This holds for the plan too: no syllabus target, capstone criterion or acceptance line accepts "exits with code 0" alone. *Why:* some tools exit 0 having done nothing (for example a render with no camera) (gap: proposed).
- **VERIFY-10.** For visual targets (a page, a layout, a dashboard), give the target image plus 3–5 measurable constraints (sizes, colours, order) and say what may differ ("text is free; structure and colours must match"). *Why:* without stated constraints, "match the picture" is impossible to judge, so the effort goes to arbitrary details.
- **VERIFY-11.** Make test data discriminate. Include at least one query or run with a tiny result the learner can check by eye, and one with a large result checked by counting. Make sure no expected result is empty or trivial by accident. *Why:* in the material, a leftover dataset made one query return nothing and a DISTINCT remove nothing → right and wrong answers looked the same.
- **VERIFY-12.** Turn every classroom checkpoint ("call the teacher") into an evidence checkpoint. The checkpoint names the state reached and the evidence to capture: command output, screenshot with personal prompt, photo with checklist, multimeter reading. The AI grades it (section 18). *Why:* a state that cannot be inferred from a file needs proof captured at the moment it exists.
- **VERIFY-13. Checks that hold for every learner.** A check script shipped to the learner must:
  - accept the reference solution for every key in the seed sweep (CORR-9);
  - reject at least one known-wrong solution;
  - stay valid over each seeded parameter's whole range. Size its test runs, margins and tolerances, and every range the sheet states, from the worst case over the whole parameter space, never from one sample: the smallest arena with the highest speed, the shortest list, the station that is already in the target state. When the seed space is finite, prove the margins over every seed with a script that reads the check's own constants;
  - fail on an empty or unusable key, with a message that names the fix;
  - test the rule, not an outcome that correct work may legitimately avoid (a worker that wins no conflict, a list that happens to be empty);
  - accept every correct form: check the behaviour or the resulting state, not the source text. A pattern over the code rejects valid variants and accepts dead code.

  When one check gets a guard (empty key, wrong target, timeout), audit every sibling check and tool for the same gap.

  *Why:* seen in reviews. A movement check started at the centre and ran for one second. On small, fast cards the body hit a wall, so the check failed correct code for about 28 % of keys. A check that rejects a correct learner teaches them to distrust every check. Other checks required both workers to succeed, rejected a valid spelling of a parent call, and got an empty-key guard that their sibling checks lacked.

- **VERIFY-14. Three outcomes, explicit targets.** Every shipped check and every author tool (reference runner, sweep, generator, diff tool) reports one of three outcomes: PASS, FAIL, or ENV ERROR (a crash, a missing binary, a stopped server, a missing project file), with its own exit code. An ENV ERROR never counts as a pass or a fail, and a sweep refuses to summarise while any key has one. Author tools that write or drop state take an explicit key and target and never default to the learner's reference keys or to protected state: given no argument, they print usage and stop. *Why:* seen in reviews. A sweep key "failed" because the server had stopped mid-run; and a tool run with no argument defaulted to the two reference keys and rebuilt two databases that had to stay untouched.

## 6. Knowledge-check questions

- **KCHECK-1. Placement:** *predict* before the action, *act*, then *explain* after it using the learner's own result. Put at least one predict-explain pair in every TP. The answers go in the sheet's closing sections, or in a folded reveal right after a guess prompt, never in the key (VERIFY-3). Check each predicted value against all the text above its prompt, header and objectives included, and against every Expected block between the prompt and its reveal. *Why:* a prediction made before the result makes the learner commit, so the result can surprise them. Questions asked only afterwards get answered from the screen.
- **KCHECK-2. Kinds that check understanding** (use several per TP):
  - predict an output or state;
  - "why did no error appear?";
  - "what would happen if ...";
  - "which method does not apply here, and why";
  - find a counterexample;
  - near-pairs (`T[i]+4` vs `T[i+4]`);
  - give the same object in three forms (table, diagram, code);
  - "why not" for a rejected input;
  - "conclusion?" after a change of parameter;
  - propose a definition from your own result;
  - classify a new case;
  - justify one choice among several valid designs;
  - "could the tool's report have predicted this?";
  - "how would the other approach have done it?".

  *Why:* each of these needs a model of the mechanism → it cannot be answered by copying a step.
- **KCHECK-3. Avoid:**
  - a single fact recalled from one slide;
  - "What do you notice?" with no observation designed to be noticed;
  - "Discuss" with nothing to compare;
  - MCQ distractors that are obviously absurd;
  - games that show the answer list.

  *Why:* these pass by memory or by guessing → they measure nothing.
- **KCHECK-4.** Every interpretive question has a key. The key lists the elements a good answer contains and the known misconceptions (for example "the p-value is P(H0)"). Use the misconceptions as distractors in closed questions. *Why:* without a key, the AI's grading drifts. With known misconceptions, it can name the exact error.
- **KCHECK-5. Explain-back.** End each TP with 3–5 prompts the learner answers in their own words, quoting their own numbers. The AI grades the answers against KCHECK-4. Reject placeholders (empty, "...", under about 2 sentences), and ask one follow-up on the weakest answer. *Why:* this replaces the classroom oral check. A report that only pastes commands proves the learner typed, not that they understood.
- **KCHECK-6. Spaced retrieval.** Open each TP with 3–5 quick questions from TPs two or more sessions back, and bring back items the learner missed. *Why:* a one-pass series fades. Items retrieved again at growing intervals stay.

## 7. Planned debugging and figure-it-out moments

- **DEBUG-1.** Each TP contains at least one labelled debugging moment. State the symptom, the task (diagnose, explain, fix), and where the evidence lives (log, stack trace, capture, measurement; not just "the page looks wrong"). *Why:* most programming series in the material had none, and all their bugs were accidental → learners met debugging first in real work, with no method.
- **DEBUG-2. Planted bugs ("build it wrong on purpose").**
  - Give a broken file or project with the real error text, or with a defect that has a symptom.
  - Announce how many faults there are ("three anomalies").
  - Take the faults from the subject's typical-mistakes and version-trap lists.
  - Plant them on what an earlier TP taught, or on mistakes that this TP's own cards do not answer. Never plant a rename or misuse of the API this TP's card must teach (DEBUG-9).
  - Ask for line, cause and fix, and one commit per fix where Git is used.

  *Why:* a counted, typical fault trains the search method, and the count tells the learner when to stop.
- **DEBUG-3. Announced failures.** Say "this will not work yet; find out why" or "do not fix anything yet". Break one thing at a time with an *apply → observe → explain → undo* table. *Why:* single-cause, announced faults teach the link from symptom to cause. Several faults at once teach frustration.
- **DEBUG-4. Silent-failure traps.** Include at least one step where the result is wrong and no error appears (a query matching 0 rows, an ignored field, a kernel that did not launch). Ask "why no error?", then add the check that would have caught it. *Why:* "no error" is not "correct" → this is the habit real work needs most.
- **DEBUG-5. Failure before fix.** Show the problem before the mechanism that solves it: negative stock before the lock, a one-way ping before the return route, a refused command before the privilege. Let a tool prove the failure. Make the naive solution fail by design. *Why:* a mechanism met before its problem looks arbitrary.
- **DEBUG-6. Counterexamples (mathematics).** Pair each block of proofs with true/false items, each settled by one counterexample. Add a trap whose answer flips at a special value. Let the learner find a counterexample numerically before proving the general case. *Why:* a counterexample is how mathematics debugs a false claim.
- **DEBUG-7. Divergence cases (numerical methods, signals, ML).** Make the learner run one parameter that diverges, oscillates or aliases (step too large, sampling period too long, learning rate too high). Ask for a prediction from theory first, then an explanation. *Why:* in the material, divergence showed up in plots but was never asked about → its lesson was lost.
- **DEBUG-8.** Run every file you give: starter, data, statement code, key. Fix each accidental defect, or turn it into a labelled "find the error" item. Never leave an accidental bug unmarked. *Why:* weak learners copy an unmarked defect, and strong ones lose the session on it.
- **DEBUG-9. Version traps.** For each TP, look up the pinned version's renamed or removed APIs, moved menus and changed defaults (see `research-workflow.md` R2). Probe them on the pinned tool, in the given code *and* in the idioms the sheet teaches or primes (the patterns its cards, examples and entry checks suggest the learner write), in each mode the learner uses (script and interactive). Put one "old-tutorial trap" box per TP: the wrong snippet, the symptom on the pinned version, and the fix.
  - **A planted bug's fix appears nowhere in its TP's learner material**: not in the sheet, header, objectives, cards, hints, Expected blocks, trap box, explain-back, figures, starters or the syllabus. It lives only in the key, which the learner opens after the hand-in. Ordering is not protection: a card placed after the debug moment is still in the same sheet.
  - So the trap box covers only traps that are not this TP's planted bugs, or gives the symptom alone. Hints point to evidence (a log, a manual section, an earlier step); they never map each fault to its fix.
  - When the TP must teach the very API a bug would plant, plant the bug elsewhere (DEBUG-2).

  *Why:* learners copy tutorials written for older versions, and this is where they will actually break. Seen in reviews: trap boxes, reference cards, a figure, a hint and an objective line printed the fixes for the same TP's planted bugs, so the debugging task was solved before it started; moving the card after the debug moment did not help. Another sheet primed a pattern that failed on the pinned shell with a misleading report, because only the given code had been probed.
- **DEBUG-10. Shared state.** Every topic about concurrency, transactions, caches or races gets a two-actor lab: two sessions or threads, a run that gives a different total each time, a run that hangs. The learner reproduces it, explains it and fixes it. *Why:* on paper the phenomenon cannot be observed. The material taught it only on slides.
- **DEBUG-11.** Announce a known trap only when meeting it costs more than the lesson is worth. When you do announce it, ask the learner to confirm its effect on the output. *Why:* a trap that is only announced is read and forgotten. One that is met, or confirmed, is remembered.

## 8. Graphs and measurement

- **MEASURE-1.** Require a plot when the claim is about a shape or a trend: growth rate, convergence or divergence, a comparison of conditions, a signal in time or frequency, a sampling distribution, a fit. Every plot must have:
  - one idea;
  - axes with units;
  - the predicted curve laid over the measured one;
  - log scales when values span decades;
  - a one-line caption saying what it shows.

  *Why:* a growth rate or a convergence is seen on a plot, not in a table of numbers.
- **MEASURE-2.** Give a measurement protocol for every timed or measured quantity:
  - sizes (doubling);
  - repeats and how to average them;
  - seed;
  - the timer and its unit;
  - warm-up;
  - build flags;
  - a minimum duration (enlarge tiny workloads);
  - a "machine" line (cores, GPU, versions);
  - a table template;
  - a ratio check (t(2n)/t(n)).

  *Why:* without a protocol the curves come out flat or noisy, and two learners get different speedups from the same code.
- **MEASURE-3.** Before publishing, check two things. First, the test data really makes the measured quantity vary. Second, the expected theory curve agrees with the theory taught. *Why:* in the material, one input set was solved on the first try every time, and one statement asked for an O(n²) comparison on an O(n) algorithm → the experiment could not agree with its own theory.
- **MEASURE-4.** Put a "what to look for" sentence with every plot, then ask for the learner's own reading. *Why:* a first-time reader does not know what features a plot can show.
- **MEASURE-5.** In physical, signal and electronics subjects, run a **measure → model → compare** loop: predict a value, measure it (bench, simulator or given noisy data), state the uncertainty, compare, and explain the gap (gap: proposed). *Why:* without the comparison step the model is never tested. It was missing in every physics and signals course of the material.
- **MEASURE-6.** Grade quantities that do not depend on the machine (iteration counts, operation counts, correctness). Treat time as relative (before/after on the same machine). *Why:* absolute times depend on the learner's hardware.
- **MEASURE-7.** Ask for an estimate (order of magnitude) before each new kind of computation, then compare (gap: proposed). *Why:* estimating first builds the sense that catches wrong results.

## 9. Anti-copy and personalisation

The aim for a self-learner is not to police anyone. It is to make sure the result can only come from the learner's own run and reasoning, so that copying a solution online or pasting it from an AI does not complete the TP.

- **COPY-1. Per-learner parameters.** Derive constants, starting points, dataset samples, graph weights, thresholds or chart data from a learner seed (a chosen number or a name hash), and print the seed in every evidence item. The shipped config holds no key the checks accept as a hand-in (ship it empty, so the gate fails until the learner writes one). The sheets' example keys are refused as own keys, or run only in an explicit example mode whose every line and verdict says "example key, not your hand-in". *Why:* a copied solution then gives the wrong numbers. In most of the material all students had identical data. Seen in a review: the starter's config held the showcase key behind every Expected block, so a learner who never changed it reproduced the sheet exactly and nothing noticed.
- **COPY-2. Identity in the evidence.**
  - Put the learner's name or seed in the shell prompt, hostnames, device names, topic prefixes and file names, so that every screenshot shows it.
  - A screenshot without it does not count.
  - Never give all learners a shared account.
  - Where someone grades, bind the key to an identity: the instructor assigns it (for example a student number), the report's first line repeats the key, seed and parameter card, and the grader compares them with the class list. Say what this does not prove (who ran the checks).

  *Why:* identical accounts make every screenshot interchangeable, and a key the learner chooses freely can be a friend's, which reproduces all their outputs legitimately.
- **COPY-3. Interpret your own numbers.** Ask questions that can only be answered with the learner's run: "quote two differences you measured", "why is your third value lower?", "what does your sensitivity report predict for +1 unit?". *Why:* the interpretation then depends on data no one else has.
- **COPY-4. Variants differ in structure.** When you give variants, change a constraint or the shape of the task (in place, no extra array, one pass, no library, another data domain), not only the numbers. Plan in the syllabus, from the first TP, what the seed changes structurally (which fault is silent, which constraint applies, which pattern is required). *Why:* a memorised solution survives a change of numbers, but not a change of constraint. Seen in a review: structural variants requested after three TPs were written were not applied, because they would change every test vector, reference, baseline and sweep key.
- **COPY-5. Explain-back.** For key TPs and the capstone, the AI asks 2–3 follow-up questions on the learner's own code or result: change one line and predict, explain one design choice. See KCHECK-5. *Why:* an oral defence was the strongest check in the material. Explain-back is its version for a learner working alone.
- **COPY-6. Only transparent devices.** Every check in a TP this skill writes is visible to the learner and stated: seeds, identity markers, own-number questions, explain-back. The skill never puts hidden or invisible instructions in a TP (white or tiny text, text addressed to AI tools, payloads meant to trap generated answers). *Why:* a visible device trains the skill it checks. A hidden one trains nothing, shows the learner nothing, is read aloud by screen readers, and fails when the tool ignores it. Seen: one take-home exercise carried invisible text addressed to AI assistants. The transparent devices above check the same thing in the open.
- **COPY-7.** Give the work done without supervision (take-home, capstone) the strongest devices: personal data plus explain-back. *Why:* unsupervised work is where copying is easiest.
- **COPY-8.** Use a per-learner seed, never a shared fixed seed, when randomness matters. Say explicitly what changes when the seed changes. *Why:* a shared seed removes both the variation and the lesson. An unexplained seed creates a hidden trap ("why do I get the same result every run?").

## 10. Scaffolding and starter files

- **SCAFF-1.** In starter files, write the plumbing (input handling, data loading, printing, build files) and leave the target skill blank. Mark each file with a legend: `TODO` (learner writes), `NEW` (learner creates), `DO NOT MODIFY`. Number the placeholders and refer to those numbers in the text. *Why:* time goes to the skill, not to boilerplate, and a bounded hole tells the learner what to write.
- **SCAFF-2. Leak check.** For each open question, prediction and planted bug, search for its answer everywhere the learner can see before answering:
  - the sheet's objectives, header, hints, cards, trap boxes, Expected blocks above the prompt, and the syllabus;
  - figures, and the text or script they are drawn from;
  - the starter, its types, names, comments, file names and sample data;
  - every shipped file, check scripts included;
  - the HTML pages, with their inlined scripts and self-check data (template D).

  If it is there, remove it, or turn the question into "justify why". Never ship the solution with the starter. A shipped check says *that* an answer is wrong without holding the rule in readable form: it compares against stored ids, counts or a digest, and plants values that are the same for every seed where it can. No sheet names a path inside `answers/`, and no starter reads from it; the learner should never need to open that folder before attempting. The series check runs these leak checks over the HTML pages too (`md2html.py --check` with the series' deny list of answer tokens). *Why:* in the material, a variable's declared type gave away the design asked for, and shipped zips held the full solutions → the "write" verbs checked nothing. Seen in a review: one series leaked three answers through channels its leak check did not scan, a figure, an objective line and a check script's predicate.
- **SCAFF-3.** The starter compiles and runs as given, except for the gaps you declare, and those are listed in the TP. *Why:* an accidental typo in given code costs the session and teaches nothing.
- **SCAFF-4.** Where the grading is mechanical, impose the contract (names, signatures, form fields, file names) and give a test that checks it. Do not impose the design where designing it is the skill. *Why:* a fixed interface allows automatic checking, but imposing it removes the design decision.
- **SCAFF-5. Data.**
  - Ship the data with the TP: a deterministic generator script or a versioned file bundle.
  - State the encoding, the case rules and the expected row counts.
  - Start with a dataset small enough to inspect every row, rejects included.
  - Then shape larger data so the lesson shows up by counting (a hot key, a missing reference, a skewed partition).

  *Why:* missing or drifting data blocks the TP. An encoding change silently changed the result counts in one archive lab.
- **SCAFF-6.** Put the reference material the TP needs inside it: datasheet pages, a pseudocode card, a command cheat sheet linked to the exercise numbers, formula reminders. *Why:* a dependency outside the TP breaks for a self-learner.
- **SCAFF-7. Notebooks** are exercises, not demos:
  - a parameter cell;
  - one folded toolbox cell for plumbing;
  - `TODO` cells, each followed by an assert;
  - a results table to fill;
  - no pre-executed outputs.

  *Why:* a pre-executed demo cannot be wrong, so it cannot teach, and its stale outputs lock in mismatches.
- **SCAFF-8. Scaffold budget.** For each open task, list the graded criteria of its rubric. Then check every shipped card, worked example, hint, trap-box example and entry-check item against that list: none may already meet a graded criterion of the task. A card gives the pattern with placeholders, on another object than the task's. *Why:* seen in a review. Each card, hint and trap example was defensible alone, but together they handed over the skeleton of the open task, so it became a completion task in every TP after the first.

## 11. Environment, version pinning and the setup gate

- **ENV-1.**
  - Pin exact versions in every TP header: tool, runtime, OS, image tags, packages.
  - Say why each pin was chosen, and what breaks if the learner upgrades.
  - Use identical pins in every file of the series.
  - Pin non-software subjects to a method, standard or kit (see `research-workflow.md` R2).

  *Why:* labs written against two versions fail in ways the learner cannot diagnose.
- **ENV-2. Setup gate (TP 0 or Part 0): "empty but running".** Before any content, the learner reaches a visible working empty state. On the page it is a folded setup block with one visible line saying what the gate proves (PAGE-4). It includes:
  - install steps per OS;
  - a verification command with its exact expected output;
  - for each step, its known failure message and the cause, ordered by likelihood;
  - a fallback route;
  - downloads to do before the session;
  - first-run traps found by probing the tool (PATH, first-run wizards, missing library tables).

  Run every failure row end to end: reproduce the message, then apply the printed fix and confirm that it reaches the gate's PASS with the series' own guards and checks (a fix that changes a port, path or name must be accepted by every script that hard-codes it).

  *Why:* setup failures are the first obstacle. A gate that has passed lets every later failure be placed in the content. Seen in a review: a failure row's fix (move to another port) was rejected by the series' own gate and generator, which hard-coded the original port.
- **ENV-3.** Date and version every handout, sample output and screenshot, with a "valid for versions ..." line. Re-check them when the pin changes. *Why:* stale years, links and panels tell the learner the material is unreliable.
- **ENV-4.** Later TPs reuse the setup by reference ("as in TP 1") and describe only what changes. Reuse the same names for environments, containers and projects across TPs. *Why:* repeated setup text drifts, but a stated change gets read.
- **ENV-5.** Name the engine, OS, shell and privileges once. Check every command in the series against them. Never switch engine or syntax mid-series without a TP that says so. *Why:* in the material, shell syntax taught on the wrong shell and two SQL dialects used without notice both failed silently.
- **ENV-6.** State the hardware needed, give a fallback for learners without it (simulator, CPU path, hosted notebook), and ask for a "machine" line in reports whenever a result depends on timing, hardware or load. *Why:* a GPU or board the learner lacks makes the TP undoable, and results without the hardware stated cannot be compared.
- **ENV-7.** Choose between simulation and real hardware on purpose. Say what the simulation hides (wrong pins, voltage levels, contact bounce), state any time scaling ("30 s here stands for 1 h"), and prefer "simulate, then build" with the same schematic. Build a mechanism by hand before using the tool that automates it. *Why:* a simulator removes the failures the real thing would teach, and a tool that hides its mechanism hides the lesson.

## 12. Safety and isolation

- **SAFE-1. Physical work.** Put a safety box on page 1 of every TP with physical risk, and repeat the hazard at the step where it applies. It protects the person first, then the equipment. In soldering and electronics, include:
  - no mains-powered circuits;
  - power off while wiring;
  - ventilation on before heating;
  - eye protection;
  - lead hygiene;
  - burn first aid;
  - ESD.

  *Why:* in the material, the only safety box protected the boards, and mains, flyback diodes and ESD were never mentioned.
- **SAFE-2. Wiring gate without a teacher.** Before first power-up the learner submits three things:
  - a photo of the wiring next to the schematic;
  - a ticked checklist (polarity, values, level shifting);
  - multimeter readings: no short between supply and ground, continuity on each net.

  The AI checks them before saying "power on". Then use a current-limited or battery supply. *Why:* this replaces the teacher's wiring check, which caught errors before they damaged parts or people.
- **SAFE-3. Security labs.** Each TP opens with a scope box: allowed hosts, network mode, forbidden actions, what to do if unsure. Then make the environment enforce it: host-only network, synthetic accounts and specimens, time limits. Use no external targets, unless the TP names them as hosts intended for practice. Give technique and structure, not attack sequences beyond what the TP needs. *Why:* a legal notice that the environment does not enforce is skipped, and permission is never practised.
- **SAFE-4.** Never tell the learner to disable a defence without a later step that restores it and re-tests with the same tool. Pair each attack with one defence measured on the same traffic. *Why:* an attack guaranteed by a disabled defence teaches the tool, not the security.
- **SAFE-5. Destructive commands.** Confine the blast radius: a VM, a namespace, copies, a tree the learner built. Script an idempotent cleanup that removes only that TP's objects and names what must survive. Say what the isolation does *not* cover (for example, namespaces share the filesystem). Teach a snapshot or rollback before the first destructive step. *Why:* a mistake should cost seconds, not the machine.
- **SAFE-6. Cost.** Before creating any billed or irreversible resource, put a check step in front of it (evidence of region, size and quota). Add a budget-alert step, and make deletion a numbered step with evidence. *Why:* a forgotten cloud resource costs real money.
- **SAFE-7. Secrets.**
  - Never print real credentials or shared keys.
  - Use synthetic or per-learner credentials.
  - Include a step that stores secrets outside the code (a secrets store or environment variable) and checks that they are not in Git.

  *Why:* learners copy what the handout shows, including bad secret habits.
- **SAFE-8.** Download only official builds and verify hashes where they are published. Open third-party project files with auto-run scripts off. Treat add-ons and plugins as code (gap: proposed). *Why:* project files and plugins can run code on the learner's machine.
- **SAFE-9.** In photo-based or people-based labs: use the learner's own or openly licensed references, get consent from any model, offer alternatives without people, and strip location metadata from submitted photos (gap: proposed). *Why:* submitted photos can expose third parties and the learner's location.
- **SAFE-10. Third-party assets and their provenance.** Third-party models, textures, HDRIs, sounds, fonts, rigs and add-ons may be used when their licence permits the series' use of them. Prefer CC0; with CC BY, print the attribution.
  - Give each file one manifest row: source URL, licence, version or date, file name, size and SHA-256.
  - The learner downloads each file from its source, asked file by file. The series ships a file itself only when its licence allows redistribution.
  - Rigs and add-ons are code: before a TP relies on one, test it on the pinned release by the TP's own steps, and record the tested version in its row (SAFE-8). A platform's compatibility metadata is a claim, not a test.
  - The series check verifies every hash. A mismatch is an ENV ERROR whose message says to download the file again; it is never a learner FAIL (VERIFY-14). Evidence logs record the hashes (CORR-14).
  - Photos or recordings of people or private places also follow SAFE-9.

  *Why:* a file re-uploaded under the same name silently changes renders and counts; a bundle shipped against its licence cannot be shared; and listed add-ons can exclude the pinned release (gap: proposed). Seen in research: three free extensions listed on the official platform declared a maximum version that excluded the pinned release.

## 13. Deliverables, grading and rubrics

- **DELIV-1.** Every TP ends with a deliverable block:
  - file and folder names;
  - format;
  - size or page limit;
  - the evidence required ("every command with its output");
  - the time budget;
  - what is *not* graded.

  Put it in the TP itself, not elsewhere. The syllabus's deliverable cell, the sheet's "You hand in" header and its deliverable block list the same files; generate two of them from the third, or check them against each other. *Why:* in the material, deliverable pages were often empty, and limits contradicted each other. Seen in a review: the syllabus omitted files that all three sheets asked for.
- **DELIV-2.** Each evidence item has three parts: *the command or action*, *the proof* (output, screenshot with personal marker, photo), and *the technical explanation* in the learner's words. Ask the learner to interpret each capture, not just attach it. *Why:* reports that only paste output become transcripts.
- **DELIV-3.** Grade practical TPs by checkpoints reached, with published equal weights, plus a short explanation. *Why:* checkpoints reward progress made on real states, and a small report proves understanding.
- **DELIV-4. Rubrics for open-ended artefacts** (diagrams, designs, drawings, joints, animations, essays, recordings, dashboards). Each rubric has 3–6 criteria. Each criterion has:
  - 4 levels (1 not present, 2 partly, 3 reliable, 4 deliberate and controlled), each with an observable descriptor;
  - the *facts every acceptable answer must show* and the *legitimate choices*, with a one-line justification required for each choice;
  - its measurable part where one exists (photo-measured ratio, script check), separate from its judged part.

  Give the rubric before the task. The learner scores themselves first, the AI scores second, and both scores are recorded. Use an external standard when one exists (for solder joints, the acceptability categories and the clause of the standard). (gap: proposed) *Why:* there was no rubric for any open task in the material, so grading was arbitrary and feedback absent.
- **DELIV-5.** Fit the report template to the subject. For a parallel lab: hardware, sizes, process counts, a T/S/E table and one plot. Never reuse another course's template. *Why:* a template that asks about the wrong variables gets answers about the wrong variables.
- **DELIV-6.** Give each exercise a time budget in minutes, and check that they add up to the session. *Why:* over-long TPs end with the open part, where the learning is, left undone.
- **DELIV-7. Learner package and instructor note.**
  - The syllabus has a learner-package manifest: what the learner receives at the start, what arrives with each TP, what arrives after each hand-in (the key), and what is never handed out (`answers/` beyond the released keys, author tools, review files, research notes, the instructor note).
  - State the delivery rule the baselines depend on (THREAD-2): TPn's folder is handed out after TPn−1's hand-in. For self-study, say plainly that this rests on the learner's honour.
  - Author tools are described in a separate instructor note (template E), which says for each tool what it reads and exactly what it writes or rewrites, by-products included.
  - Learner-facing files (syllabus, sheets, starters, figure captions, released keys) never cite author tools, review rounds, evidence logs, fix notes or research files. The manifest's "never handed out" line is the one exception.

  *Why:* seen in reviews. A learner syllabus named an author tool that held the first TP's solution; captions and keys cited review rounds and evidence folders the learner never receives; and a reviewer was not told which tools rewrote saved outputs.

## 14. Complexity steps between sessions

- **STEP-1.** Each TP header lists three things. **New**: at most one new structural concept, plus at most one new tool. **Reused**: named earlier TPs and skills. **Jump**: small, medium or large, with the reason. Never add a new tool and a new concept in the same exercise. Split any TP that would add more.
  - The header's "New" line equals the TP's syllabus row. A TP's parts may be listed under its one concept, but count novelty by what the sections practise, not by the label.
  - A new data model, execution model or paradigm is a new concept, even when the row names only the tool.
  - When a tool needs a companion (a server and its client), name both in the header as one tool chain, with the reason they come together.

  *Why:* when a TP changes several things at once, the learner cannot tell which one caused the failure. Seen in reviews: headers listed three new concepts while their syllabus rows named one, and rows that named only a tool hid a new data model.
- **STEP-2.** Introduce a new notation or tool on a task the learner has already solved: the same exercise first as an algorithm and then in code, an index version then a pointer version, one benchmark through each new method. *Why:* only the new element is unknown, so it is learned faster.
- **STEP-3.** Create the need before the feature. Scale the task until the naive approach fails (5 values, then 100; one result, then three). *Why:* a feature that answers a felt need is understood and kept.
- **STEP-4.** Build staircases where each question breaks the previous solution: blocking delay → timer → button → toggle → state machine. *Why:* each break motivates the next mechanism.
- **STEP-5.** Insert a bridge exercise wherever the series changes level of abstraction, for example operation counting before recurrences, or a numeric case before the general model. *Why:* in the material, the steepest failures happened at unbridged jumps.
- **STEP-6. Fundamental tools first, most-used first.**
  - Teach the fundamental tools first, each on its own small task. Later TPs adapt them to scenarios that combine them.
  - Within that order, put the skills practitioners use most first and the niche ones later. Rank them by the core or niche mark of the levels research (`research-workflow.md` R4: how many job postings, syllabi and official getting-started paths name each skill), or by the learner's course.
  - The syllabus carries one line justifying the order (template A). The topological order of the tree (Step 3) still holds; STEP-6 breaks its ties.

  *Why:* the learner asked to learn "the fundamental tools first, then adapt them to scenarios; the most-used skills first, niche ones later"; a niche skill met early costs time the core skills need.

## 15. Recurring threads and the capstone

- **THREAD-1.** Run one domain, dataset or system through the series, with a vocabulary that persists (message names, entity names). Each TP adds to it. *Why:* the learner's attention moves from the new domain to the new skill, and the parts later connect in the capstone.
- **THREAD-2.** When a TP builds on the previous one, provide a baseline state, a checklist of what must already exist, and a step that runs the old version first.
  - The baseline for TPn is the reference state at the end of TPn−1, shipped inside TPn's own `starter/` folder. It holds what TPn−1's checks require and nothing more: no keys, no tools, and nothing from TPn's own tasks. Because it does hold TPn−1's answers, TPn's folder is handed out only after TPn−1's hand-in (DELIV-7).
  - One copy rule for every TP, stated once in the syllabus: run the previous TP's check, then copy only the files of the checks that fail, one file per command. The copy is safe to repeat (it never nests a folder inside itself) and never overwrites the learner's own files wholesale. Give the table *check → file* in the sheet, and run each row once as a learner would.
  - Never send the learner into `answers/` for it (SCAFF-2).

  *Why:* otherwise one failed TP cascades into every later one. Seen in reviews: sheets told learners to copy the baseline from a folder that also held the answer keys; then two TPs used two different copy rules, one of which overwrote the learner's own finished files.
- **THREAD-3.** End the series with an integrating capstone that makes every component run together end to end. Give it staged checkpoints, the DELIV-4 rubric, an explain-back defence, and a short design document. *Why:* integration is a skill of its own. Where the material dropped its integration lab, the components were never run together.
- **THREAD-4.** When the series compares methods, tools or designs, end with a comparison TP: one table, one overlaid plot, a written verdict. *Why:* the comparison data already exist, and the synthesis is where the series pays off.
- **THREAD-5.** Train transfer: repeat a done task in a second tool or vendor, with documentation only. *Why:* transfer shows the concept was learned, not just the clicks.

## 16. Corrections and answer keys

- **CORR-1.** Keep keys in separate files and reveal them only after the learner has submitted an attempt. Never put them in the statement, the starter or its comments. Prediction answers are not key content: they live in the sheet's closing sections (VERIFY-3), so the learner never opens a key mid-TP. *Why:* a key that the learner can read before attempting replaces the attempt.
- **CORR-2.** Run every reference solution on the pinned environment, with the shipped data, and paste its real output beside it. A key that has not been run is not a key. *Why:* in the material, wrong keys (off-by-one bounds, uninitialised variables, wrong totals, mismatched columns) were the most harmful errors, because learners study from them.
- **CORR-3.** Write full reasoning: a method reminder, then every step with the rule it uses and its intermediate values, the invariant or state meaning, a "why not" for each rejected option, and a second method where one exists. *Why:* a final answer alone cannot show the learner where their reasoning went wrong.
- **CORR-4.** Add a "common errors" section: each error, its symptom, why it happens, the fix (gap: proposed). *Why:* this section was missing in nearly every subject, yet it holds the feedback a learner needs most.
- **CORR-5.** Put verification checks in the key (totals that reconcile, identities that must hold, a bound respected). *Why:* a key that checks itself catches its own slips, and shows the learner how to check.
- **CORR-6.** Check that the key matches the statement: numbering, names, thresholds and values. *Why:* a mismatch makes a correct learner look wrong.
- **CORR-7.** Mark any key that has not been executed or checked as "unverified", and test at least one of its numbers against a bound. *Why:* unverified keys (including AI-generated ones) carried power-of-ten errors that nothing caught.
- **CORR-8.** For open artefacts, give a model solution with the reason for each key choice, the alternatives that are also accepted, and the rubric scores the model itself would get. *Why:* a single photographed diagram suggests that only one answer is right.
- **CORR-9. Seed sweep.** Verifying two showcase keys is not enough. Run every reference solution and every shipped check over:
  - about 20 random keys;
  - the keys that hit each seeded parameter's minimum and maximum;
  - one key for each branch that depends on the seed (an item already in the target state, an empty group, an equal value at a threshold).

  To find those keys, script the seed→parameter function and search the key space. Every claim a sheet makes about seeded values ("a plausible 5-digit number", "station S03 is active") must hold for every key in the sweep, or be reworded.

  *Why:* seen in reviews of two series. Both writers verified two keys only. A reference fix failed for 1 seed in 20, a "5-digit seed" claim was false for half the keys, and a check failed correct code for 28 % of them.
- **CORR-10. Run the learner's procedure, not your harness.** A reference run follows the sheet's own steps: its commands, its order, its windows and its timing. A helper script may repeat the run, but it does not replace one run done as written.
  - When a step depends on human timing ("start window B within 10 s"), either test it at the fastest and slowest plausible human, or remove the timing dependence. For example, the setup script writes a start time that both actors wait for.
  - **GUI steps are done once by a person** on the pinned version, at human pace, before release. A script that writes the same files does not count. Prepare a click-through protocol (each GUI step in order, what to save, the FIG-7 captures to take) and a diff tool that compares the files the GUI saved with the sheet's Expected blocks, ignoring generated ids. Until a person has run it, the page's footer line names the steps "not clicked through" (PAGE-4) and the key says "not run: needs a person".
  - Design every GUI step so that it leaves its result in a saved file that a shipped check reads (weights, painted pixels or a node tree in a saved project), not only a flag the learner sets.

  *Why:* seen in reviews. The writer launched both actors of a race together from one script, but the sheet asked a human to start the second window "within 10 s". Done by hand, the race showed no anomaly, so the lab's lesson disappeared. In another series every editor step was produced by scripts and menu paths came from the manual, across three rounds.
- **CORR-11. Printed code is the code that ran.** Every code block in a sheet or key that mirrors a file must be identical to the file that was run (generate the block from the file, or extract and run the block). A block that prints only part of a run (the query inside a print wrapper) is marked "extract of <file>", and its text is byte-identical to that part of the file. No tool may rewrap, reflow or reformat text inside code blocks. Layout problems belong to the renderer (`scripts/md2pdf.py` handles long lines, lists and code inside quotes). *Why:* seen in a review. A layout script wrapped comments onto code lines in a key. The `.js` files ran correctly, but the functions the learner reads in the key gave a SyntaxError.
- **CORR-12. Spec-minimal solutions.** For each open task and each TODO, write a solution built only from the sheet's stated spec (each line names the bullet it implements), without the author's extra knowledge. Run it through every later Expected block and every shipped check that depends on it, over the seed sweep. Add negative controls: solutions written to a looser or older reading of the spec, each of which must miss its Expected. Every helper, field or call that a later Expected needs is named in the spec, and every helper a TODO comment names is named in the sheet. *Why:* seen in a review. A later step expected a crash that only appeared if the learner called a helper the earlier step never asked for. The reference passed because its author knew the helper, so no reference run or sweep could find it.
- **CORR-13. Every number and output comes from a named run.** Each number and output line in prose, figures, objectives, Expected blocks and keys comes from a run on the pinned environment (the pinned shell included: prompt prefixes and line formats as that shell prints them).
  - Each pasted block names the one output file it comes from, and the check compares it with that file, not with the union of all outputs. Labels inside a pasted output (step numbers, window names) match the sheet's.
  - Prose claims about runs ("three different values", "about 70 s") are checked against their named files too.
  - Superseded outputs move out of the folder the checks read, so an old run cannot vouch for a new claim.

  *Why:* seen in reviews. A figure printed a duration no run produced; a prose claim drifted from its runs; a check matched pasted lines against every output file at once, so it could not tell which run a line came from; and a pasted transcript carried step labels off by one.
- **CORR-14. Evidence is current.** Every evidence log (reference runs, seed sweep, spec-minimal runs, probes) starts with a hash of every input it ran (starters, baselines, references, data, its own scripts) and the tool versions. A check that reads a stored log instead of re-running recomputes those hashes and fails when any input changed after the run. *Why:* seen in a review. The series check passed a sweep by reading "737 of 737 runs OK" from a stored log, which did not show that the sweep still held for the current files.

## 17. Consistency checks across the materials

Run these before publishing, mechanically where possible (see `anti-patterns.md`):

- **CONSIST-1.** Use one numbering and naming scheme across files, titles and headers. Label editions, and never mark old versions as alternatives. *Why:* collisions send the learner to the wrong file.
- **CONSIST-2.** One source table (addresses, names, values) feeds the text, the commands and the checks. *Why:* addresses swapped between text and commands were common.
- **CONSIST-3.** Every reference inside a document ("the figure below", "the table above", objectives listed) exists, and says what it claims: a header or matrix link to "paper item (e)" names an item that tests that objective. Check the references inside starter comments ("step 3.4"), forward references ("Git (TP10)") and the fade plan's wording ("skeleton", "complete") against the sheets and files too. *Why:* a missing referent stops the learner. Seen in reviews: links that resolved to existing items testing something else, and starter comments and forward references left stale by later edits.
- **CONSIST-4.** Proofread anything copied: headers, objectives and prompts carried over from other TPs. *Why:* copied objectives describe the wrong lab.
- **CONSIST-5.** Data files agree with the schema: column counts, complete lines, scripts that run in file order. *Why:* a truncated or misaligned file fails far from its cause.
- **CONSIST-6.** Check the parameter scales: the test values put the effect where it can be seen (for example test frequencies near the corner frequency). *Why:* in the material, an effect tested three decades from where it happens produced identical curves.
- **CONSIST-7.** Every threshold is a named constant shared by all its uses, and every branch of a multi-way condition is covered, including equality. *Why:* in the material, two thresholds differed and a correct program disagreed with the reference.
- **CONSIST-8.** Run each statement once on the target (tool, board or simulator) before release. *Why:* wrong pins and impossible configurations survive on paper, but fail at once on the target.
- **CONSIST-9.** Published material contains no hidden or invisible text. The text a script extracts must match what a reader sees. *Why:* see COPY-6.
- **CONSIST-10.** Declare every repeated exercise as deliberate repetition, or remove it. *Why:* an unexplained duplicate looks like an error and wastes time.
- **CONSIST-11. Prove the series check by mutation.** Keep a script that copies the series to a temporary folder, puts each known defect back into the copy (one per mutation: every defect a review or self-review has found), and confirms that a named check fails on it, while the unmutated copy passes. Tamper-test the evidence logs the same way (CORR-14). Add a mutation for every new check. *Why:* a check that has never been seen to fail may check nothing. Seen in reviews: checks that passed defects because they tested presence, not agreement; a mutation script then caught 13 of 13 reintroduced defects.

## 18. Adapting classroom devices for a self-learner

| In a classroom | In this skill |
|---|---|
| Teacher checks the wiring before power | SAFE-2: photo beside the schematic, checklist, multimeter short and continuity readings, then current-limited power |
| "Call the teacher" checkpoint | VERIFY-12: evidence checkpoint (output, screenshot with personal prompt, photo), graded by the AI |
| Oral check or defence | KCHECK-5 / COPY-5: explain-back with follow-up questions on the learner's own code or numbers |
| Teacher demonstrates the failure branch | ENV-2: failure message, cause and fix printed at the step |
| Answers handed out after the session | CORR-1: key revealed after the learner submits an attempt |
| Peer comparison of results | VERIFY-6 / COPY-1: independent second method, and the learner's seed in every number |
| Instructor-supplied specimen or target | SAFE-3: synthetic specimen generated or shipped with the TP |
| Teacher grades open work | DELIV-4: rubric given first; learner scores, then the AI scores, and the gap is recorded |
| Lab room equipment | ENV-6: hardware list with a fallback (simulator, CPU path, hosted service) |

## 19. Order of work when designing a TP

1. Objectives and the alignment row (ALIGN-1, ALIGN-2).
2. New, reused and jump, equal to the syllabus row (STEP-1); prerequisites box, host language included (PREREQ-1, PREREQ-2).
3. Environment pins and the gate, or a reference to the gate; every failure fix run (ENV-1, ENV-2); the baseline and its copy rule (THREAD-2).
4. Steps with a fading plan (FADE-1), one action per step card (PAGE-2); expected result for each, varying parts marked (VERIFY-1, VERIFY-2); predict-explain pairs, answered in the closing sections or a folded reveal (KCHECK-1, VERIFY-3).
5. Debugging moment(s): planted on earlier material, announced, silent, divergence or counterexample; version traps probed in the taught idioms (DEBUG-1..7, DEBUG-9).
6. Personalisation: seed, empty default key, identity markers, own-number questions, structural variants (COPY-1..4).
7. Figures, made by the FIG-7 ladder from their real text source; plots and protocol (FIG-6, MEASURE-1..2).
8. Starter files, the leak check over every channel and the scaffold budget (SCAFF-1, SCAFF-2, SCAFF-8); data (SCAFF-5).
9. Safety box where relevant (SAFE-1..7); every third-party asset in the manifest, with its hash (SAFE-10).
10. Deliverable block, time budget and rubric, matching the syllabus (DELIV-1, DELIV-4, DELIV-6); explain-back (KCHECK-5); the objective lines re-derived from the finished sheet (ALIGN-1).
11. The key, run for real by the sheet's own procedure, GUI steps by a person, with common errors (CORR-1..5, CORR-10, CORR-11).
12. The spec-minimal solutions and their negative controls (CORR-12).
13. The seed sweep over the references, the spec-minimal solutions and the shipped checks, with margins proven over the parameter space (CORR-9, VERIFY-13); every tool with three outcomes and explicit targets (VERIFY-14).
14. Every number and pasted block traced to a named run, and every evidence log hashed (CORR-13, CORR-14).
15. The learner-package manifest and the instructor note (DELIV-7).
16. The learner page (section 20): the component set, the theme from the nature's look line, real annotated screenshots, and `md2html.py --budget` passing for every sheet (PAGE-1..8).
17. The consistency pass (section 17), the series check proven by mutation (CONSIST-11), then the critic (`critic-rubric.md`).

## 20. The learner page: visual first, doing first

The learner judged the first sheets "very ugly and very confusing because they include a lot of text", and picked a look ("Studio", look A) in which pictures carry the steps and words only fill gaps. These rules make that look the default for every sheet, whatever the subject. The HTML page is the learner's face (template D); the PDF is its printable twin from the same Markdown. The rules above still decide *what* a TP contains; this section decides how it reaches the learner's eyes.

- **PAGE-1. A fixed component set.** Build the learner page only from these components, in this order. Nothing else sits at the top level, apart from part titles and the closing sections.
  1. **Hero:** the goal picture (the finished result), the title, one lead line, goal chips (the objectives as short targets, ALIGN-1) and a tag line (TP, part, minutes).
  2. **Concept strip:** at most 3 small cards, each a drawn diagram (SVG) plus one or two sentences. Only the concepts and dependencies the steps need.
  3. **Step cards:** one per action (PAGE-2).
  4. **Folded "why?":** the extra explanation, reference or note, folded inside the card it clarifies. Use it only where it clarifies a technical, context-specific or tool-specific detail.
  5. **Guess-and-reveal:** before a surprising result, a one-line guess prompt with its answer folded below it (KCHECK-1, VERIFY-3).
  6. **Checkpoint:** a box listing the 2–4 states to check by eye, with the scripted check folded inside it (VERIFY-8).
  7. **Hints in increasing strength:** numbered hints, each folded, pointing to evidence and never to a planted fix (DEBUG-9).

  A safety box (SAFE-1) or a scope box (SAFE-3) is the one other top-level block: it sits right after the hero, before the setup, and is never folded. The build refuses one inside the setup block.

  The setup gate, the debug moment, the open task, the explain-back and the deliverable use the same components: the setup becomes a folded setup block, the debug moment a card with its symptom picture and hints, and the open task a card of goal chips. *Why:* a fixed set lets the learner read the page by its shapes (picture, do line, check), and makes every page of the series look alike.
- **PAGE-2. A step card does one action.** It has:
  - a verb title of at most about 6 words;
  - one "do" line, with keys as keys (<kbd>Ctrl</kbd> <kbd>A</kbd>) and menu paths joined by "›". It has one sentence per action, plus at most one more: a second action toward the same result, or what you then see;
  - at least one picture or diagram: a real annotated screenshot (PAGE-8), a render, a plot, or a drawn diagram of the data or flow. Where the result is text, a "You should see:" line with the exact output may stand in for the picture (VERIFY-2), on at most 1 card in 3 of the page (rounded down);
  - optionally one folded "why?", one guess-and-reveal, a legend and a self-check.

  The card's picture or its "you should see" line is the step's expected result (VERIFY-1). *Why:* in look A every step was understood from its picture first; the words only named the keys.
- **PAGE-3. Budgets, measured.** These targets and limits come from look A, measured by the check itself. Visible words leave out folded parts; titles, summaries and legends count.

  | Measure | Look A | Target | Limit |
  |---|---|---|---|
  | Words per step card | 14–52, mean 25 | ≤ 30 | ≤ 60 |
  | Sentences in a do line | 1–2 | 1 | 2 |
  | Pictures or diagrams per step card | 1–2 | ≥ 1 | ≥ 1; a "You should see" line alone on at most 1 card in 3 (PAGE-2) |
  | Concept cards | 3, each with a diagram | ≤ 3 | 3, each with a diagram |
  | Words per concept card | 15–17 | ≤ 20 | ≤ 30 |
  | Hero words | 49 | ≤ 50 | ≤ 70 |
  | Longest paragraph or list item | 27 words | ≤ 30 | ≤ 50 |
  | Longest visible code block | none visible | ≤ 6 lines | ≤ 12 lines; longer ones fold or go to a starter file |
  | Rule tags in learner text | 0 | 0 | 0 |
  | Visible words on the whole TP | 272 for one 30-minute part of 5 steps | ≤ 1,500 | ≤ 2,000 |

  The whole-TP figure is about five parts like look A's (≈ 1,360 words), plus the open task, the debug moment and the explain-back. For comparison, the sheet it replaced used 492 words and 0 pictures for the same part, and its full TP01 showed 3,468 visible words and 2 pictures.

  **Enforced:** `python scripts/md2html.py --budget <page.html | sheet.md>` measures every card and prints PASS, FAIL or ENV ERROR (exit 0, 1 or 2). A build with `--enforce-budget` fails when the budget fails, and the series check runs `--budget` on every sheet. Over a target is reported; over a limit fails. *Why:* the rubric never measured readability, so critic scores never saw it, and fix rounds kept adding text.
- **PAGE-4. What leaves the learner page.** Each of these moves; the machinery behind it stays, presented in one line plus a fold.
  - Rule tags such as "[ENV-2]": into the key and `INSTRUCTOR.md` only; the critic finds rules by section.
  - Expected listings longer than the code limit: a one-line "you should see" (the verdict line, the value) on the page, with the full listing folded or left to the shipped check that prints it.
  - Evidence, provenance and author notes ("values read by a script", "not clicked through", hashes, how a figure was made): into `INSTRUCTOR.md` and the key. The page keeps a one-line footer naming the pinned version and any steps not yet clicked through (CORR-10, ENV-3).
  - Long setup and folder listings: a folded setup block, with one visible line saying what the gate proves. A safety or scope box never moves into it: it stays visible before the setup (PAGE-1).
  - Checks, seed sweeps and debug files stay. The page shows the one command in a fold and the one line that means PASS.

  *Why:* the first sheets opened with PowerShell setup and long folder listings, and carried rule tags in learner text; a learner reads that as noise before the first action.
- **PAGE-5. Two annotation colours with one meaning.** On every screenshot and diagram, **orange means "you do this"** (the control to click, the field to type into) and **cyan means "the tool changes this"** (the value or state that results). Number the marks in step order, use "!" for a value to look at, and add a legend line (`**Legend:** orange 1 = you type · cyan 2 = Blender fills in`) when both colours appear. The page's `--you` and `--tool` theme colours are the same two colours, so the do line, the badges and the pictures agree. *Why:* one fixed meaning lets a glance at the picture answer "what do I touch, and what should change?".
- **PAGE-6. A fix never grows the page.** A fix round that adds words to a learner page cuts at least as many words from the same page, unless the page was under its whole-TP target before the fix. The fix report quotes the `--budget` word count before and after. Text that a fix needs and the page cannot hold goes into a fold, the key or `INSTRUCTOR.md`. *Why:* in the first series every fix round added text, and none removed any.
- **PAGE-7. The look follows the subject's nature.** Each nature in `subject-natures.md` has a look line: where the palette and type come from, the tone, and what the hero and the concept strip show. Write it as the series' theme (`md2html.py --theme`, a preset plus overrides) and state it in the syllabus.
  - Creative and tool subjects take the palette and type from the tool's own interface, use an encouraging tone, and show real annotated screenshots.
  - Technical subjects stay visual first, using a concept or dependency map instead of decoration, diagrams of data or flow, and an exact "you should see" line.
  - Fonts are system stacks, or local font files whose licence allows embedding; the page loads nothing from the network (template D).

  *Why:* the learner asked for pages that are "not dumb and boring", in the subject's own visual world.
- **PAGE-8. Real annotated screenshots for GUI tools.** Produce GUI pictures with the recipe in `references/gui-captures.md`. A windowed run of the pinned tool, driven by a timer, sets each state and saves a capture. A crop-and-annotate pass (`scripts/annotate.py`) then draws the PAGE-5 marks, one decision per picture (FIG-2). The footer says when the states were set by a script; a person's click-through (CORR-10) still checks them. *Why:* the captures in look A took one scripted run; drawn imitations of a UI teach a false path (FIG-7).
