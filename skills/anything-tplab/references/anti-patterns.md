# Anti-patterns: defects seen in real TP material

Every entry here was seen in real university lab, tutorial or exam material, or, from AP-54 on, in independent reviews of series written with this skill, and, from AP-63 on, in the learner's own verdict on those series. Each one gives:
- **Symptom**: what the designer or critic sees.
- **Harm**: why it hurts learning.
- **Check**: a mechanical test to run on the series.
- **Rule**: the rule in `design-rules.md` that prevents it.

The critic runs every check listed here (`critic-rubric.md`). Entries marked **[blocking]** cap the score.

---

## A. Alignment and coverage

**AP-1. The exam tests what no TP trained.** [ALIGN-2]
- Symptom: an assessment item (a pointer-arithmetic prediction, an exception class, plotting a decision boundary, a design question) with no TP step of the same form.
- Harm: the grade measures preparation done elsewhere, and the learner meets the form for the first time under exam conditions.
- Check: for each assessment item, find the TP step that trains it in the same form, with the same tool and vendor. Any item without a match is a defect.

**AP-2. A trained skill is never checked.** [ALIGN-2]
- Symptom: whole TP strands (solver work, notebooks, front-end layout) with no checkpoint, rubric line or exam item.
- Harm: the learner rationally skips the strand, and effort and grade come apart.
- Check: for each objective, find a check. A TP with no item in any assessment or capstone rubric is flagged.

**AP-3. Promises never delivered.** [ALIGN-3]
- Symptom: a syllabus, outline or closing slide announces a language, framework, troubleshooting lab, project or chapter that no file contains.
- Harm: the learner searches for missing material and loses trust in the series.
- Check: list every noun in the outline and objectives (tools, topics, labs). Each must map to a TP section, or appear under "not practised".

**AP-4. The TP hands over the exam's skill.** [ALIGN-2, SCAFF-2]
- Symptom: the design step that the exam asks for (schema, hierarchy, model) is given ready-made in the TP.
- Harm: the central skill is examined but never practised.
- Check: for each "design" item in the assessment, the TP must contain an unaided design step before any given design.

**AP-5. Vendor or tool assessed ≠ vendor or tool practised.** [ALIGN-2]
- Symptom: certification or exam on one vendor's CLI while the labs use another's; code questions in a language the labs never use.
- Harm: the skill does not transfer at the moment it is graded.
- Check: compare the tool and vendor names in the assessments with those in the TPs.

## B. Prerequisites and conventions

**AP-6. A tool or formula used before it is taught.** [PREREQ-2]
- Symptom: a command, API, keyboard shortcut or metric appears for the first time inside a task, or inside an assessment (a speedup formula defined in the graded challenge).
- Harm: the TP becomes a documentation hunt, and the graded metric is ambiguous.
- Check: index every command, function and formula used in each TP. Each must appear in an earlier lesson, an earlier TP, or a reference card in this TP.

**AP-7. Hidden conventions.** [PREREQ-3]
- Symptom: currency or unit prefixes mixed without a flag; depreciation, payback type or priority direction unstated; a constant given without its unit.
- Harm: two correct answers differ, and a wrong power of ten passes.
- Check: every number has a unit. Every rule that changes the answer (a convention) is stated in the statement. Every unit conversion is either flagged as intended or removed.

**AP-8. Lesson and lab live in different worlds.** [PREREQ-4, CONSIST-2]
- Symptom: the lecture uses hosts, names, addresses or daemons different from the lab's; the tool's vocabulary contradicts the lesson's without a mapping.
- Harm: the learner translates between two worlds and makes errors that belong to neither.
- Check: diff the identifiers (hostnames, IPs, entity names, tool terms) between lesson and TP.

## C. Guidance and scaffolding

**AP-9. Starter code leaks the answer.** [SCAFF-2] **[blocking]**
- Symptom: a declared type, variable name, comment, file name or sample output reveals an answer to an open design question; full solutions sit in the starter archive; a notebook already holds a solved task; the statement prints its own answers.
- Harm: the "write" and "propose" verbs check nothing.
- Check: for each open question, write the answer's key tokens (class names, the relationship, the value). Grep the starter, its comments, its data and all shipped files for them, and also the sheet's objectives, header, hints, cards and trap boxes, the figures with their source text, the shipped check scripts, and the HTML pages with their inline scripts. Diff the shipped files against the key. Only an open task's solution found this way is this blocking defect. A predicted value found there is AP-25, a planted bug's fix is AP-56, and a check's readable rule is a SCAFF-2 defect; none of these caps the score unless it is an open task's solution.

**AP-10. Given code does not run as given.** [SCAFF-3, DEBUG-8]
- Symptom: a typo in supplied code, an undeclared variable, a demo that does not compile, stale page references in stubs, placeholders that crash with no message.
- Harm: the session is lost on an accidental defect, and weak learners copy it.
- Check: build and run every supplied file on the pinned environment. List every failure as either "declared gap" (stated in the TP) or defect.

**AP-11. A walkthrough with no thinking.** [FADE-6]
- Symptom: pages of click or command steps with no prediction, no question, no decision; BI or install TPs that stay about 95 % guided in every session.
- Harm: a learner finishes every step without understanding any of them.
- Check: count the steps between two knowledge-check questions or decisions. More than about 8 consecutive steps with neither is a defect.

**AP-12. No fade, or a cliff.** [FADE-3, STEP-5]
- Symptom: every TP equally guided; or a jump from "function names and steps given" to "implement X" with no starter, larger than the jump in content.
- Harm: either no independence is built, or the learner fails on the structure rather than the concept.
- Check: compare each TP's declared guided/open ratio with the FADE-3 targets. Flag any drop of more than about 30 points between consecutive TPs without a bridge exercise.

**AP-13. Several new things at once.** [STEP-1]
- Symptom: one TP adds three mechanisms (for example interface, abstract class and generic lists), or a new tool and a new concept in the same exercise.
- Harm: the learner cannot tell which novelty caused the failure.
- Check: count the "New" items in each TP header, and the new concepts its sections actually practise (a new data model counts). More than one concept plus one tool is flagged, and so is a header whose "New" line differs from its syllabus row.

**AP-59. Open tasks eroded by their scaffolding.** [SCAFF-8] (not blocking)
- Symptom: a card, worked example, hint or trap-box example that already meets a graded criterion of the open task (it gives the task's skeleton, the operator it needs, or the fix it asks for), so the open task becomes a completion task.
- Harm: the last exercise, where independence is built, checks nothing; each item looks defensible alone, so the erosion recurs in every TP.
- Check: for each open task, list its graded criteria. For each shipped card, example, hint and trap box, mark which criteria it already meets. Any mark is a defect.

## D. Expected outputs and verification

**AP-14. No expected output.** [VERIFY-1] **[blocking when systematic]**
- Symptom: steps that produce output with no stated result; "plot it and discuss" with no expected shape; queries with no row count; behaviour asked with no description of the correct behaviour. In the material, a learner implemented a 400 ms period where 1 s was asked, and nothing told them.
- Harm: a plausible wrong result passes, and the learner learns the error with confidence.
- Check: list every step whose action produces an observable. Each needs an expected result (text, count, value with tolerance, status, state plus revealing command, or figure). Coverage under 90 % is a defect; under 50 % is blocking.

**AP-15. Test values where the effect is invisible.** [MEASURE-3, CONSIST-6]
- Symptom: a filter tested three decades below its corner frequency, so all curves are identical; a dataset whose leftover state makes a query empty and a DISTINCT do nothing; inputs that all solve on the first try, so time cannot grow with size.
- Harm: the experiment shows nothing, and "discuss" has nothing to discuss.
- Check: run the reference. For each varied parameter, the measured output must change by more than its noise. No expected result may be empty or trivial unless the TP says so on purpose.

**AP-16. Theory that contradicts its own experiment.** [MEASURE-3]
- Symptom: the TP asks to compare a measurement with a complexity or law that the lesson itself rules out (an O(n) algorithm compared with O(n²)).
- Harm: following the statement produces an experiment that cannot agree with its theory.
- Check: for each "compare with theory" step, find the taught result in the lesson or key and check that they agree.

**AP-17. A sample output from another version or machine.** [VERIFY-2, FIG-3]
- Symptom: a version banner that differs from the pinned version, a log line dated years earlier, screenshots from three releases of an office suite, someone else's username in the captures.
- Harm: the learner cannot tell a version difference from their own error.
- Check: grep every sample and caption for version strings and dates, and compare them with the pins (ENV-1).

**AP-18. Exit code taken as proof.** [VERIFY-9]
- Symptom: "the command returned 0" used as the success check, for a tool that can exit 0 having written nothing (a render with no camera), or a check that fails on a fresh install for reasons unrelated to the design (missing global library tables).
- Harm: false passes, and false failures that teach the wrong diagnosis.
- Check: every automated check also verifies the artefact (exists, count, size, content). Every check script is run once on a clean install.

**AP-19. Numbers without bounds.** [VERIFY-4]
- Symptom: computed speeds, impedances or currents with no plausible range; a 335 V result from a small source passing unremarked.
- Harm: order-of-magnitude errors, the most frequent kind in computed physical values, go uncaught.
- Check: every numeric result in the key has a tolerance or a sanity range in the statement.

**AP-54. Only the showcase seeds verified.** [CORR-9, VERIFY-13] **[blocking when a shipped check rejects the reference]**
- Symptom: the key and the check script were run for two named keys only. A shipped check fails correct code on some cards (a body hits a wall in a small, fast arena). A reference fix breaks when the seed has already put an item in the target state. A sheet claim about seeded values ("a 5-digit seed") is false for many keys.
- Harm: a correct learner is told they are wrong, or meets a branch nobody ran. They learn to distrust the checks.
- Check: script the seed→parameter function. Run every reference and every shipped check over about 20 random keys, plus the keys at each parameter's minimum and maximum and one per seed-dependent branch. Every check must pass the reference for every key. Grep the sheets for claims about seeded values and test each one on the sweep. Where the seed space is finite, a script proves each check's margins over every seed from the check's own constants. Each check fails on an empty key, and so do all its siblings (VERIFY-13).

**AP-55. The writer's harness replaces the learner's procedure.** [CORR-10]
- Symptom: the reference outputs come from a script that does things differently from the sheet: both actors launched at the same instant, a database pre-seeded, a step skipped. A timed human step ("start window B within 10 s") was never tried at human speed.
- Harm: followed as written, the step does not produce the Expected result, so the lab's lesson (here, the race anomaly) disappears.
- Check: for each step, compare the sheet's commands and order with what the harness ran. Repeat at least one run by the sheet's procedure, and run every timing-dependent step at the slowest plausible human pace. Every GUI step was done once by a person, with a click-through log and a diff of the saved files against the sheet; otherwise its header says "not clicked through" (CORR-10). Each GUI step leaves a result in a saved file that a shipped check reads.

**AP-58. The spec is narrower than its Expected.** [CORR-12] (not blocking)
- Symptom: a later Expected or a shipped check needs a helper, field or call that the task's spec never asks for; the reference passes only because its author knew it.
- Harm: a learner who follows the spec exactly cannot reach the Expected, and concludes their correct work is wrong.
- Check: for each open task and TODO, run a solution built only from the spec's bullets through every later Expected and check, over the seed sweep, plus negative controls written to a looser reading that must miss. Grep each starter's TODO comments for helpers the sheet's spec does not name.

**AP-61. Evidence that cannot vouch for the current files.** [CORR-13, CORR-14] (not blocking)
- Symptom: a check reads a stored log ("737 of 737 runs OK") without checking that its inputs are unchanged; pasted blocks are matched against the union of all outputs; superseded runs still sit in the folder the check reads; a number in prose or a figure that no output file holds.
- Harm: a stale or wrong claim passes every check, and the learner meets a value the material never produced.
- Check: each evidence log starts with input hashes, and the series check recomputes them. Each pasted block names its output file and matches it. Every number in prose, figures and objectives is found in a named output file.

**AP-62. A tool that hides environment failures or touches protected state by default.** [VERIFY-14] (not blocking)
- Symptom: a stopped server, a crash or a missing binary reported as FAIL (or as PASS); a sweep summary that counts such keys; an author tool that, given no argument, runs on the learner's reference keys or rebuilds protected data.
- Harm: environment faults are filed as series defects or hidden by them, and a routine command destroys the state the keys were produced from.
- Check: run each check and tool against an unreachable server (a port where nothing listens) or a wrong binary path, never by stopping a server others rely on; each must report an ENV ERROR with its own exit code. Run each author tool with no argument; it must print usage and stop.

## E. Figures

**AP-20. A target image that contradicts its own data.** [FIG-4]
- Symptom: a histogram that does not match the table it is drawn from; a target page that shows other subjects or fields than the instructions; the author's typos inside the target.
- Harm: once a target is caught being wrong, the learner stops trusting every target.
- Check: recompute every figure from its stated data (counts, bars, labels) and diff its text against the instructions.

**AP-21. A figure missing where the geometry defines the problem.** [FIG-1]
- Symptom: an electrostatics, optics or topology statement with no figure, where the correction has to draw one; a wiring step described only in text.
- Harm: errors of reading are scored as errors of reasoning.
- Check: for each exercise, does any unknown depend on an angle, an orientation, a position, a connection or a topology? If yes, a figure must exist.

**AP-22. A figure that exists only as an image.** [FIG-6]
- Symptom: automata, grammars or skeleton code available only as pictures; nothing copyable or searchable.
- Harm: the exercise disappears in text pipelines, and the learner must retype.
- Check: every diagram has a text source file, and every code figure has the code as text.

**AP-23. A screenshot that does not guide.** [FIG-2]
- Symptom: a low-resolution capture where values cannot be read; no marker on the control to click; the empty dialog shown instead of the filled one.
- Harm: the screenshot adds pages without removing the ambiguity.
- Check: each GUI screenshot has one decision, one marker, legible values, and the pinned version in its caption.

## F. Knowledge checks and debugging

**AP-24. Prompts that check nothing.** [KCHECK-3]
- Symptom: "What do you notice?" with nothing designed to be noticed; "Discuss" alone; MCQs mapped to single slides with absurd distractors; a word game that shows its answer list.
- Harm: they pass by memory or guessing and give false confidence.
- Check: each question has a key listing its expected elements (KCHECK-4). A question whose key is "free" or empty is a defect.

**AP-25. Questions only after the action.** [KCHECK-1]
- Symptom: every question follows a step whose output is on screen; no prediction anywhere in the TP.
- Harm: answers are read off the screen, not reasoned.
- Check: each TP contains at least one prediction that the learner records before the corresponding action. Each predicted value is absent from all the text above its prompt (header and objectives included) and from every Expected block before its reveal, and its answer sits in the sheet's closing section, or in a folded reveal right after its prompt, not in the key (VERIFY-3).

**AP-26. A debugging moment that exists by accident and is not used.** [DEBUG-1, DEBUG-8]
- Symptom: a given program with a hidden defect, an undocumented hardware limit that makes a launch fail silently, a diverging step size in a plot, bugs in the answer key. None of them is named or questioned.
- Harm: weak learners copy the defect; strong learners lose time; the best lesson in the TP is wasted.
- Check: run everything you give. Every observed defect is either fixed or turned into a labelled task with a question. Each TP has at least one *labelled* debugging moment.

**AP-27. Traps announced instead of met.** [DEBUG-11]
- Symptom: every known pitfall is listed in advance ("two common mistakes", "remember the date format") with no step that confirms its effect.
- Harm: the warning is read and forgotten.
- Check: each announced trap is followed by a question or step that makes the learner observe its effect.

**AP-28. Shared-state topics taught only on paper.** [DEBUG-10]
- Symptom: transactions, locks, races or deadlocks exist only as schedules on paper or one-line slides.
- Harm: the phenomenon is never seen, and wrong slides (for example "this locking protocol prevents deadlock") cannot be falsified.
- Check: each concurrency or isolation topic has a two-actor lab with an observed anomaly.

**AP-56. The trap box solves the debugging task.** [DEBUG-9, SCAFF-2]
- Symptom: an "old-tutorial trap" box, a reference card, a conventions note, a hint, an objective line, a figure or the starter that prints the fix for the same TP's planted bugs, or a hint that maps each fault to the row that fixes it. Placing the card after the debug moment does not change this.
- Harm: the planted-bug task is solved before it starts, and the learner never practises the search.
- Check: for each planted bug, list its fix tokens (the fixed line, the renamed API, the corrected base type). Grep the whole TP's learner material for them: sheet, header, objectives, cards, hints, Expected blocks, trap box, explain-back, figures and their sources, starters, and the syllabus row. They may appear only in the key. A planted bug on the API this TP's card must teach is flagged (DEBUG-2).

## G. Anti-copy and personalisation

**AP-29. Identical data and accounts for everyone.** [COPY-1, COPY-2]
- Symptom: the same constants, datasets, graphs and VM account for every learner; screenshots with no personal marker.
- Harm: any solution or screenshot can be reused, and nothing proves the learner ran anything.
- Check: grep each TP for the seed or identity marker. The expected outputs in the key must be functions of the seed, not constants. The shipped config holds no key the checks accept, and every check refuses the sheets' example keys outside a marked example mode (COPY-1).

**AP-30. Variants that change only the numbers.** [COPY-4]
- Symptom: "variant B" with the same structure and new constants; old editions filed as if they were variants.
- Harm: a memorised method passes every variant.
- Check: the variants differ in at least one constraint or in the task's structure. Edition files are labelled as editions.

**AP-31. Hidden or invisible instructions in the material.** [COPY-6, CONSIST-9]
- Symptom: white-on-white or tiny text, or text addressed to AI tools, that a reader does not see but a text extractor does.
- Harm: it checks nothing the learner can see or learn from, screen readers read it aloud, and it fails silently when the tool ignores it. The skill never produces this; use the transparent devices of COPY-1 to COPY-5.
- Check: extract the text of each published file and compare it with the visible rendering. Flag text whose colour matches the background, font size below about 4 pt, and text addressed to assistants or models.

## H. Environment and safety

**AP-32. Version drift between files.** [ENV-1, ENV-3]
- Symptom: build plugin or driver versions that differ between consecutive labs; "latest" next to pinned values; stale years in headers; tutorials for an older major version used as-is.
- Harm: failures that cannot be diagnosed, and a learner who cannot tell which instruction is current.
- Check: extract every version string from all files. Each tool must have exactly one version series-wide, and it must match the pin table.

**AP-33. A setup with no failure branch.** [ENV-2]
- Symptom: the install steps show only success; the failure is "see the demo"; no verification command; no fallback.
- Harm: the learner's first failure is undiagnosable and happens before any content.
- Check: each setup step has a verification command, its expected output, and at least one known failure with cause and fix. Each failure row was run: its message reproduced, and its fix applied until the gate prints PASS (ENV-2).

**AP-34. Engine or shell switched silently.** [ENV-5]
- Symptom: the answers use one SQL dialect while a later sheet names another engine; shell syntax for a shell the OS does not use by default.
- Harm: syntax that works in one place fails silently in the other.
- Check: run each command and query on the declared engine and shell.

**AP-35. A safety notice the environment does not enforce.** [SAFE-1, SAFE-3] **[blocking for physical or security TPs]**
- Symptom: a legal paragraph, then scans aimed at external hosts; a safety box that protects boards but not people; mains, ESD or flyback never mentioned; the network mode left to the learner; a defence disabled with no restore step.
- Harm: real injury, damage or legal risk; the safety habit is never formed.
- Check: physical TPs carry a safety box, a gate with evidence, and no mains circuit. Security TPs carry a scope box and enforce host-only and synthetic targets. Each disabled defence has a restore-and-retest step.

**AP-36. Printed credentials and secrets.** [SAFE-7]
- Symptom: default logins, Wi-Fi keys, encryption keys or API keys printed in the handout; passwords stored in clear text in seed data with no remark.
- Harm: learners copy insecure habits, and shared keys make all groups' outputs mixable.
- Check: grep for password, key and token patterns. Each hit must be synthetic and per-learner, and the TP must have a secrets-handling step.

**AP-37. Hardware assumed, no fallback.** [ENV-6]
- Symptom: a GPU, board, phone or OS-specific tool required with no alternative; results reported without the machine used.
- Harm: the TP cannot be done, or its numbers cannot be compared.
- Check: each hardware requirement has a fallback and a "machine" line in the deliverable.

## I. Data and consistency

**AP-38. Truncated or inconsistent data files.** [SCAFF-5, CONSIST-5]
- Symptom: import lines cut mid-name; a CSV with fewer columns than its table; scripts that create a foreign key before its table; "..." placeholders in inserts; a duplicated row label; a model inconsistent with its instance.
- Harm: failures far from their cause, which the learner cannot repair.
- Check: load every data file with the shipped scripts, in file order, on a clean database. Compare column counts with the schema, and row counts with the stated counts.

**AP-39. Data not shipped, or encoding unstated.** [SCAFF-5]
- Symptom: "load the data" with no file; a dataset in a legacy encoding that changes the query counts under UTF-8; case rules ambiguous.
- Harm: the TP is blocked, or every count is silently wrong.
- Check: every file referenced exists in the bundle, and its encoding and expected counts are stated and verified.

**AP-40. Broken internal references and numbering.** [CONSIST-1, CONSIST-3]
- Symptom: "the table above" that does not exist; missing pages; question numbers that jump; two TPs with the same number; file names that disagree with titles; an outline promising a part that is never practised.
- Harm: the learner stops to search, or follows the wrong file.
- Check: resolve every cross-reference. Number sequences must be contiguous, and file name, title and header must agree.

**AP-41. Copy-paste leftovers.** [CONSIST-4]
- Symptom: objectives, OS names, headers or configuration snippets copied from another lab, naming the wrong board or topic.
- Harm: the learner trusts text that describes a different lab.
- Check: diff each TP's header and objectives with every other TP, and review identical blocks.

**AP-42. Thresholds and cases that disagree.** [CONSIST-7]
- Symptom: "≥ 10" in one method and "> 12" in another; the statement and the key use different bounds; the equality case of a multi-way condition is uncovered.
- Harm: a correct program disagrees with the reference.
- Check: extract every comparison constant from the statement and the key. Each must be one named constant, and each boundary value must appear in a test.

**AP-43. A statement never run on its target.** [CONSIST-8]
- Symptom: pins that are input-only used as outputs; reserved pins assigned; a configuration impossible on the named board or version.
- Harm: the TP fails at once on real hardware.
- Check: run the statement's configuration once on the target or its simulator before release.

## J. Corrections and deliverables

**AP-44. The correction does not match the statement.** [CORR-6]
- Symptom: a different number of answers than questions; constraints applied to the wrong column; different names, values or thresholds; static vs instance mismatch.
- Harm: a correct learner looks wrong.
- Check: align the key with the statement item by item. Every identifier and value in the key exists in the statement.

**AP-45. A reference solution never run.** [CORR-2] **[blocking]**
- Symptom: keys with off-by-one bounds, uninitialised accumulators, unread inputs, wrong arithmetic totals, outdated headers, or no output at all.
- Harm: learners study from the key, so its errors become theirs.
- Check: run each key on the pinned environment with the shipped data. Its output must match the TP's expected results, and the real output must be pasted beside it. Every printed copy of reference code in the key or the sheet must be identical to the file that ran (CORR-11). A printed copy that differs counts as not run, because it is what the learner studies.

**AP-46. A key shipped with the statement.** [CORR-1]
- Symptom: the solution in the same file or archive, or pages after the statement.
- Harm: the attempt is skipped.
- Check: no key content in statement or starter files; keys revealed only after submission. Grep every sheet, HTML page and starter for `answers/` and `answers\`. Any instruction to open, copy from or read that folder before the attempt is this defect, even for a "baseline" (THREAD-2).

**AP-60. Learner material that cites the author's workshop.** [DELIV-7] (not blocking)
- Symptom: a sheet caption, key, starter comment or syllabus that names an author tool, a review round, a fix note, an evidence folder or a research file; a syllabus with no learner-package manifest; an author tool that holds a solution, named in learner material.
- Harm: the learner looks for files they never receive, or finds the one that holds the answers; review history reads as if the material were unfinished.
- Check: grep every learner-facing file for the author tool names, `critic/`, `tools/` paths of the author's tree, review and fix-round wording, and research file names. Only the manifest's "never handed out" line may name them. The syllabus has a manifest and states the delivery rule.

**AP-47. Correction = final answer only.** [CORR-3, CORR-4]
- Symptom: boxed values with no steps; "see the lesson"; a photographed notebook; no common errors.
- Harm: the learner cannot find where their reasoning broke.
- Check: each key item has its steps with the rule used, and the key has a common-errors section.

**AP-48. Unlabelled unverified keys.** [CORR-7]
- Symptom: AI-made or student-made corrections filed as official, with power-of-ten errors; a wrong "answers" file next to a real exam.
- Harm: the error is learned as truth.
- Check: each key states how it was verified (run, or checked against a bound). Unverified keys are labelled.

**AP-49. No rubric for open work.** [DELIV-4]
- Symptom: a project with an empty criteria box; essays, diagrams, dashboards, drawings, joints or animations graded with a flat score.
- Harm: grading is arbitrary, and feedback cannot name what to improve.
- Check: every open deliverable has a rubric with 3–6 criteria and level descriptors, given before the task.

**AP-50. No deliverable block, or conflicting limits.** [DELIV-1]
- Symptom: deliverables only on an empty LMS page; page limits that conflict between a guide and a lab; no statement of what is graded.
- Harm: the learner does not know what "done" is.
- Check: each TP ends with a deliverable block that has names, format, limits, evidence and time. The limits agree across files.

**AP-51. A report template from another subject.** [DELIV-5]
- Symptom: a parallel lab asked to analyse "initial order of data"; no slot for hardware or speedup.
- Harm: reports answer the wrong questions.
- Check: each field of the template maps to a variable of this TP.

**AP-52. Over-length sessions.** [DELIV-6]
- Symptom: parts that add up to 160 minutes for a 2-hour slot; 45 tasks and 26 written questions in one sheet.
- Harm: the open final part, where most of the learning is, is never reached.
- Check: sum the stated minutes and compare with the session length.

**AP-53. Integration dropped.** [THREAD-3]
- Symptom: a series of component TPs with no end-to-end session; a capstone with no checkpoints or criteria.
- Harm: integration, a skill of its own, is never practised.
- Check: the series has a capstone that runs every component together, with staged checkpoints and a rubric.

**AP-57. A tool rewrites the source.** [CORR-11]
- Symptom: a "layout fixer" or "print layout" script that edits the Markdown in place, rewrapping code lines, moving fences or reflowing text to make the PDF look right. Printed code then differs from the files that ran (wrapped comments swallow the next statement), and a "continuation is indented" convention appears in the sheets to explain it.
- Harm: the code the learner reads or copies no longer runs, while every check on the real files still passes.
- Check: no script under `tools/` writes to a `.md` file except to insert code generated from a run file. Diff every printed code block against its source file. Render with `scripts/md2pdf.py`, which fixes layout in memory.

## K. The learner page

Seen in the learner's own verdict on the first sheets written with this skill (2026-12-05), not in the archive.

**AP-63. A wall of text.** [PAGE-1, PAGE-2, PAGE-3] (not blocking)
- Symptom: paragraphs where step cards should be; a part with no picture; explanations before the action; a full TP showing thousands of visible words. Seen: 492 words and 0 pictures for a part that look A showed in 272 words and 9 pictures; full sheets of 4,700–6,100 words with 2 images.
- Harm: the learner reads before doing, loses the action among the explanations, and judges the page "very confusing".
- Check: `python scripts/md2html.py --budget <sheet.md>` on every sheet. Any limit exceeded, or no step cards, is this defect.

**AP-64. Rule tags in learner text.** [PAGE-4] (not blocking)
- Symptom: "[ENV-2]", "[DEBUG-*]", "[COPY-*, KCHECK-*]" in a sheet's headings or paragraphs.
- Harm: the learner reads the author's bookkeeping as if it were content.
- Check: the budget check counts rule tags in the visible and folded text of each page; the count must be 0. The key and `INSTRUCTOR.md` may carry them.

**AP-65. Listings in the learner text.** [PAGE-4, VERIFY-1] (not blocking)
- Symptom: a pasted 20-line Expected output, a folder listing or a long setup transcript left open on the page; the TP opens with setup instead of its goal picture.
- Harm: the one line that matters (the verdict, the value) drowns, and the first screen is setup, not the goal.
- Check: the budget check's "longest visible code block" stays within the limit. The setup sits in a folded setup block, and each long listing is folded or printed by the shipped check.

**AP-66. Fix rounds that grow the page.** [PAGE-6] (not blocking)
- Symptom: each review round adds caveats, notes and provenance to the learner page, and none is removed. Seen: the critic rubric never measured readability, so fix rounds kept adding text.
- Harm: the page gets longer with every round of "fixes", and less usable.
- Check: the fix report quotes the `--budget` word count of each page it touched, before and after. A page that grew while over its whole-TP target is this defect.
