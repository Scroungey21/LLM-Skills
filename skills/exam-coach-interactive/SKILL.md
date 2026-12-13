---
name: "exam-coach-interactive"
description: "Turns past exams (plus optional extra exams and lesson files) into an interactive study page: corrections, professor model, mock exams, animated visuals, try-first collapsible answers and indexes."
---

# Exam Coach Interactive

Input: one or more past exams (PDF, photos, text). Output: one self-contained HTML study page (plus an optional LaTeX/PDF print copy) containing the corrected exams, the professor model, predicted mastery, mock exams, and for every question an animated visual that sits beside the written answer inside a collapsible box.

## Step 0: Intake (ask once, defaults included)

1. Past exams: are all pages there? Which are blurry or missing? Same professor and course as the coming exam?
2. **Optional but recommended:** more past exams from the same professor, and the lesson documents (slides, labs, TD/TP, notes). Say what each adds: more exams sharpen the professor model; lessons give the concepts, vocabulary, numbers and lab programs that answers must cite. If none are given, work from the exams alone and say which answers rely on general knowledge instead of course files.
3. Coming exam: duration, language, allowed documents, format announcements.
4. Number of mocks (default 2) and difficulty (default: same blueprint, medium distance).

In an unattended run take the defaults and state them on the first page. Never invent pages that were not provided: state exactly what was received (for example 'page 1 of 3') and do not fabricate the rest.

## Step 1: Read and transcribe

- Read every exam and lesson file. Transcribe wording, points, outcome labels (CO1...), code blanks, tables. Redraw figures. Flag anything reconstructed as `[reconstructed]`.
- Build a concept inventory from the lessons: every concept, formula, number, protocol, tool, lab. This is the vocabulary the answers and the predictions draw from.

## Step 2: Analyse and model the professor

- Blueprint table: exercise, outcome, points, form, per exam. Note recurring questions (appear in 2+ exams), forms (draw a schema, compare A/B/C, explain and give an example, design a system), and what is never asked yet.
- Decision rules (5-8), each as 'what he does, so you must'. Typical: every question comes from a taught page; pairs to compare; one design question at the end; a drawing question each time; points tell the length of the answer.
- **Predicted mastery:** list what the professor expects students to master, ranked as: certain (asked every time), likely (asked once, or one step from an asked topic), possible (taught, never asked). Tie each item to the exam or lesson page that justifies it.

## Step 3: Correct every question (answer chain)

For each question write: Read, Link, Adapt, Iterate (check with a number, a counter-example or the classic wrong answer), Write (the model answer exactly as it goes on the paper), then Traps and Marking. Run any code; recompute every number with a script. Keep the question text, the answer and the reasoning in the same card.

## Step 4: Mock exams in his style

Keep the blueprint exactly (exercises, points, forms, outcomes). Move each question one step along its axis (twin concept, next protocol, new numbers, new scenario). Every mock question gets a full correction with the same chain. Spread the mocks so together they cover every chapter and every question form. Add a rapid question bank (one-line questions with one-line answers) and a must-memorise summary (formulas and numbers, comparison tables, design recipe, night-before checklist).

## Step 5: Visual explainers (one per concept, inside the answer box)

For each question, pick the concept(s) and attach an interactive SVG/JS widget, placed first inside the answer box:

- A static three-line frame above every widget: **What** it is, **How** it works (what to try), **Why** it is used.
- The widget lets the student change a parameter and see the result (slider, toggle, click on a part), with a live one-line explanation under it (`vinfo`).
- Prefer these patterns: a **value-vs-parameter plot** (voltage divider, PWM duty, ADC steps); a **waveform stepper** (I2C/SPI/UART frames, with the real bits); a **flow diagram** with moving packets and filter chips (gateway, hot/warm/cold paths, architectures, with a generic node/edge/packet engine); a **sequence diagram** (MQTT QoS, handshakes); a **topology with failure injection** (mesh, kill a router); a **before/after comparison** (edge vs cloud, polling vs push, SQL vs NoSQL); a **step-through** with previous/next (provisioning, pipelines).
- Same concept in two questions reuses the same widget with different options.
- Build a small toolkit once (SVG helpers, controls, one shared requestAnimationFrame loop that pauses off-screen, a flow engine) and write each widget as a function `(box, opts)`.
- Design rules: complete at rest (no information only visible mid-animation); pause and restart buttons; honour `prefers-reduced-motion` (start paused); light and dark theme tokens; text never overlapping (skip labels on short edges); mobile width works (wide SVGs scroll).

## Step 6: The page

One self-contained HTML file: data embedded as JSON (escape `</`), JS and CSS inlined, a `<title>` and the `claude:search` meta tag if publishing as an artifact. Required features:

1. **Try first, collapsible answer box.** Each question shows the question and points, then a closed box 'Try from memory, then reveal'. Opening it shows the visual first, then the model answer, then Why (Read/Link/Adapt/Iterate), Traps, Marks. Provide 'expand all / collapse all', and optionally a self-test mode that blurs answers and a 'got it / review again' marker per question (use localStorage inside try/catch, fall back to memory).
2. **Index for every exam and mock, and for every exercise inside it.** A sticky top navigation lists the documents (professor model, each past exam, each mock, question bank, summary). Inside each document, a sticky contents panel (side column on desktop, a 'Jump to' drawer on mobile) lists every exercise and every question with its points; clicking scrolls to it; the current item is highlighted as you scroll (IntersectionObserver); the URL hash keeps the position. Every question card has a stable id (`e23-1-c`) so links can point to it.
3. Lazy-mount widgets when their card approaches the viewport; build each tab only when first opened.
4. Include the print copy (LaTeX to PDF with XeLaTeX, dense layout) only if the student wants it.

## Step 7: Test before delivering

- `node --check` every script. Then open the page in headless Chrome with Playwright, mount every widget, and collect console and page errors (must be empty).
- Take a screenshot of each unique widget and look at it: text overlapping, clipped labels, empty areas, duplicate controls, wrong numbers.
- Pitfalls already met: a number formatter that strips trailing zeros from integers; callbacks that run immediately inside `seg()` and build a widget twice if you also call build again; variables declared after callbacks that use them; SVG default fill black when a class has no CSS; marker ids that collide between several SVGs on one page; files under /tmp cannot be published (copy into the home folder).
- Check every number the page prints against a script, and facts against the lesson files. If a fact in a widget differs from the written answer (for example a logic threshold), make them agree.

## Step 8: Deliver

- Publish the page (artifact) and also save the HTML file in the project files folder. Give one link and a short summary: what is in it, what was reconstructed, what was not provided, what is untested.
- Offer to add pages when missing exam pages or lessons arrive: re-run Steps 1-6 for the new material only.

## Final check

- [ ] Every question has question text, answer, reasoning, traps, marks, and a visual (or a stated reason it has none).
- [ ] Answer boxes are closed by default, and open with the visual first.
- [ ] Each exam, mock and exercise is reachable from an index, and every question has a stable link.
- [ ] Mocks keep the blueprint; points add up; the predicted mastery list names its evidence.
- [ ] No console errors; every widget screenshot looked at; numbers recomputed.
- [ ] Missing or reconstructed material is flagged, never presented as original.