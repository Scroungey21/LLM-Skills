---
name: "short-gamey-lesson"
description: "Turn study material (code, reports, course notes) into an ADHD-friendly interactive lesson page with short chunks, step-through 'machines', Blip-style drag-and-drop quests and instant feedback."
---

# Short, gamey lesson

Use this when someone needs to learn material fast and deeply (exam, presentation, oral defence), especially when they say they have ADHD, a short attention span, or "understand nothing" about the topic. The output is ONE interactive HTML page (published as an artifact) that teaches by doing, not by reading.

## 1. Gather and verify the material first

- Read every source the person gave: code files, reports, handouts, slides. Unzip archives into their own folder.
- Write down what they will actually be asked to do (e.g. "solve by hand on paper", "run a demo", "explain every line", "give complexity"). Each of those becomes a tab.
- If there is code, compile and run it on the examples from the material. Record real outputs (e.g. exact results, `ok=1` lines). Every number on the page must come from the sources or from a run, never from memory.
- Note surprises the person must know (e.g. "the program does not write the decrypted file, it only compares bytes in memory"). Put these in a clearly marked warning.

## 2. Structure: one idea per tab

- A sticky tab row; only one tab visible at a time (route on `location.hash`). Number the tabs in study order: Start → fundamentals → each topic → exam kit.
- **Start tab**: "the whole thing in 60 seconds" (3 bullets max), one card per project/topic, how to use the page, and a checklist of tabs saved in localStorage (wrapped in try/catch).
- **Every tab follows the same rhythm** (predictability helps ADHD):
  1. **TL;DR box**: 3–4 bullets, key words bold.
  2. **"Say it out loud" box**: one or two sentences the person can repeat verbatim to an examiner.
  3. **A machine**: an interactive, step-through visual of the mechanism (see section 3).
  4. **Short cards** for the remaining concepts (one idea each, 2–4 sentences).
  5. **Line-by-line code** if relevant (see section 4).
  6. **Check yourself**: 2–3 `<details>` questions with hidden answers.
  7. A big "Next →" link to the next tab.
- **Fundamentals tabs** for any prerequisite the person lacks (e.g. MPI, CUDA): explain with the smallest possible program, a vocabulary table, and a machine.
- **Exam kit tab** (last): complexity / formula cheat sheet, jargon decoder (cover each plausible meaning of ambiguous words from the brief), exact demo commands in a dark code block with a Copy button, "numbers to remember", and 20–30 flash questions as `<details>`.

## 3. Machines: show the mechanism working

A machine is a small simulation of what the algorithm or code does, drawn as a grid of HTML divs or a table (more robust than measured SVG), driven by buttons:

- Controls: **◀ Back**, **Next step ▶** (primary), **Auto-play / Pause**, **Reset**, and selectors for parameters (sizes, number of processes, block size, chunk size…). All buttons at least 44px tall.
- A position label ("step 4/7", "launch 3 of 15").
- An **explain box** under the visual that says, in one or two sentences, what just happened at THIS step and why, with real values ("X3 = C, Y2 = D → different → max(up = 1, left = 1) = 1").
- Colour encodes ownership (one colour per process / block / thread group) with a legend; outline marks "current"; faded = done earlier.
- Compute everything live in JS with the same rules as the real code, so any parameter change stays correct.
- Examples of machines: a DP table that fills cell by cell then walks back; a pipeline of processes over time steps with messages; GPU threads on anti-diagonals; collective operations (before/after mailboxes per rank); a thread-index calculator; an algorithm table bit by bit (e.g. modular exponentiation); a candidate strip searched in rounds/batches; warp divergence bars.
- If the person must do a live demo, add a **rehearsal machine** that runs the same algorithm in the browser on their own input (text or dropped file) and shows the same success signal the real program prints.

## 4. Line-by-line code with notes

- Embed code in `<script type="text/x-code">` blocks. Each line is `code ¦ plain-English note`; lines starting with `§` are section headers. Render to a two-column grid (code | note), stacked on phones.
- Code wraps (`white-space: pre-wrap; overflow-wrap: anywhere`) with a hanging indent, so nothing is cut off.
- A "Hide / show notes" toggle so the person can test themselves by covering the explanations.
- Notes explain WHY, not just WHAT: what each argument means, what waits for what, what would break without the line. Skip boilerplate with one summarising line.

## 5. Games: the Blip's IoT Quest format

Games follow the Blip's IoT Quest format (the reference build in the IoT course). Use it whenever the lesson has something to build, sort, wire or fix:
- **Quests from the course's own examples:** one scenario per quest, with a source tag, 6 to 10 at most.
- **Stages in order:** SORT (drag each piece to where it belongs), BUILD (place and link pieces on a board; a wrong link says why), FIX (a symptom appears; the learner replaces the one broken piece), ANSWER (the learner builds the output the system produces).
- **Few elements:** 3 to 6 draggable pieces per board, one goal per screen.
- **Visuals first:** big coloured icons, bouncy buttons, a reacting mascot, short text under each picture, stars for quality.
- **Examples first:** each quest opens on a worked example labelled 'example'.
- **Feedback that teaches:** every wrong drop or link names the rule it broke.
- **Flip cards and a playbook** cover the facts that drag and drop cannot test.
- **Touch works:** drag, or tap to select then tap the target; no sideways scroll at 390 px.

### Hand-work rounds inside a quest

When the person must perform something by hand (fill a table, trace an algorithm, compute a value), run it as the quest's BUILD stage, in the same format:

- Generate random rounds with difficulty levels ("Warm-up", "Medium", "Exam size", "Hard"), plus "use my own input".
- Input cells give **instant feedback**: green when right (auto-advance focus), red when wrong **with the rule that applies**, never just "wrong".
- Multi-stage rounds (e.g. fill → click the trace path → type the final answer).
- Score line: first-try correct / total, mistakes, hints used. A "Hint" button costs a point. Celebrate a PERFECT ROUND and set a goal ("two perfect rounds at exam size").
- Put the paper-method rules in 3 bullets right above the game, and teach a memory trick (e.g. draw arrows while filling, tie → ↑).

## 6. ADHD-friendly writing rules

- Short sentences. One idea per card. Bold the 2–3 words that matter. No walls of text: if a paragraph passes ~4 lines, split it or make it a card.
- Concrete before abstract: real numbers from their own material in every example.
- Repeat the core rules in the same words everywhere (TL;DR, machine explanation, game feedback): repetition builds recall.
- Name traps explicitly ("The trap: ties") and give the exact sentence to say if an examiner pushes.
- Keep everything doable in small sessions; suggest a time per tab in the final reply.

## 7. Look and build

- One self-contained HTML file: inline CSS and JS, fonts from Google Fonts only. Light and dark themes via `light-dark()` and `data-theme`.
- A bold but calm look (e.g. a cobalt title strip, white page, pale tinted boxes, one colour per actor), readable at 390px wide with no horizontal page scroll.
- Respect `prefers-reduced-motion`. Wrap the script in `{ }`, put it last in `<body>`, escape any user text before inserting it as HTML.

## 8. Verify before delivering

- `node --check` the extracted script.
- Test the JS core functions against the real program's outputs (same results on the handout examples).
- Load the page in a headless browser (Playwright + Chrome if available): visit every tab, click through each machine, play the game, run the rehearsal demo; collect page errors; take screenshots at desktop and phone width and look at them. Fix cut-off text, overflow, and layout gaps.

## 9. Deliver

- Publish the page as an artifact. In the reply: 3–5 short bullets on what each group of tabs does, the one critical warning (if any), what was verified, and a suggested study order with times. Don't repeat the page's content in the reply.