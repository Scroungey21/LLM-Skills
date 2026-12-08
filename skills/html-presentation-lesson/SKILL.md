---
name: "html-presentation-lesson"
description: "Turn course files (PDF, PPTX, notes) into one self-contained interactive HTML course-review deck with simulations, per-part exam exercises with revealable answers and a final quiz."
---

# HTML presentation lesson

Build a single-file HTML "course review" that behaves like a slide deck: 1280×720 slides scaled to the window, one accent colour per part, live simulations, an exam-style exercise after each part with answers revealed step by step, and a final interactive quiz. Reference model: "From examples to agents" (AI course review).

## Workflow

0. **Ask which version first.** Before reading anything, ask the user one question (a decision card if available): **Full lesson** (the complete deck below: ~60–75 slides, predict slides, live simulations, glossaries) or **No-fluff exam version** (only what they need to know and understand for the exam, no extra detail). Recommend no-fluff when the exam is close or past papers are available. If the request already says which ("summarized", "no fluff", "just for the exam" → no-fluff; "full", "complete", "with simulations" → full), don't ask. If the user is away, start on the recommended one and say so.
1. **Read the sources.** Extract text from every course file (`pdftotext -layout`, python-pptx for .pptx). Unzip archives into their own new empty directory. Identify which files belong to the requested subject (a module can mix subjects, e.g. cryptography + blockchain).
2. **Language.** Write in the language of the course material (the exam language). Mention it to the user and offer a translation.
3. **Plan 4 parts + closing** (~60–75 slides). Each part gets one colour and follows the same arc.
4. **Reuse the engine.** If the reference HTML is available, copy its CSS and its presentation-engine `<script>` verbatim, changing only the `SECTIONS` names and the footer label. Write slides, extra CSS and simulation JS as separate files and assemble them with a small build script.
5. **Test headless.** Use Chrome with `--dump-dom` and an injected script that visits every slide, reveals every `.frag` and reports elements past the bottom (720 − 30 px) and any JS errors. Take screenshots (`--screenshot`, URL `#sN`) of the simulation slides and dense slides and look at them. Fix overflow by trimming text or reducing font-size on that slide only.
6. **Publish** as an artifact and attach it. Keep the source HTML in the project folder.

## Slide structure (data attributes drive the engine)

Every slide is `<section class="slide [dark|mid|dense] [cover|opener|statement]" data-sec="N" data-t="Short title">`. `data-sec` 0 = cover, 1–4 = parts (accents amber, blue, green, orange-red), 5 = closing. `data-t` feeds the Overview (O key).

The arc for each part:
1. **Opener** (`dark opener`): big roman numeral, a question as the title, a subtitle and a 3-item `.roadmap` of guiding questions, plus `<canvas class="motif">`.
2. **Predict** (`mid`): a concrete scenario or data table, and the answer hidden in a `.callout.frag`.
3. **Concept slides**: `.kicker` + an assertion title (a full sentence that states the point) + evidence: `.cols2/3/4` of `.col` (`.tag` + `h4` + `p`), `table.t`, `.flow` box diagrams (`.b light|tint|acc|ink|nol` with `.ar` arrows), inline SVG `.diag`, `.term` code panels, `.callout` takeaways, `.txt` closing line.
4. **Simulations** (`dense`, kicker "Simulation · …"): `<div class="split grow" data-sim="name">` with a canvas or SVG on one side and controls on the other (`.ctl` range + output, `.btn`/`.btn.pri`, `.seg` toggles, `.toggle` checkbox), live numbers (`data-o="…"`) and a `.txt` message explaining what just happened. Register them as `SIMREG.name = el => ({show, redraw})`. Use real algorithms (for example a real SHA-256) and the course's own numbers.
5. **Key terms** (`mid`): `dl.gloss` of 12 one-line definitions.
6. **Summary**: `.three`, the 3 things to remember, each with a bold lead sentence.
7. **Exercise N**: `ol.exq` of 4–5 exam-style questions with `.pts` marks, built on one realistic scenario and mixing explanation and calculation.
8. **Exercise N · answers** (`mid`): one `.ans.frag` per question (number + bold key answer + justification), then `.meta-ans.frag` with "Common mistake" and "What it tests". The engine adds "Reveal next / Reveal all" buttons, and → reveals before moving on.

Closing part: the whole course in one table (part, mechanism, what it gives, when it fails), an **interactive final quiz** (20 MCQs tagged by part: click an answer → green or red plus an explanation, a dot map of progress, score, per-part bars, a verdict in the title, Restart), a mixed final problem set + revealable answers, an exam checklist (`.cols4` of `ul.check`), and a closing `statement` slide with one sentence.

The cover lists the 4 parts as a `.map` with coloured top borders, the source lectures and professor, and the keyboard hints (← → move · O overview · F full screen).

## No-fluff exam version

Same engine, look and slide markup, but cut to what earns marks. Target ~40–50 slides.

- **Read the past papers and official exam format first** and let them drive the plan. Map the 4 parts onto the exam's exercises when possible (e.g. part N = exercise N), and add an "How the exam works" slide after the cover: a table of every past question with its points, by exercise and year.
- **Keep per part:** a compact opener (numeral, question title, one-line subtitle, 3-item roadmap, no canvas motif needed), concept slides where each one answers a question the exam asks or is likely to ask, a 12-term definitions slide (`dl.gloss`), the exercise and its revealable answers.
- **Tag each concept slide** with the past-paper questions it answers: `<span class="exam">2025 · 1b · 1 pt</span>` inside the `.kicker`. Write "ready to write" model answers in a `.callout` where the exam asks for a definition or a list (e.g. "the 3 advantages to write").
- **Drop:** predict slides, simulations (unless one is the only way to grasp a tested mechanism, max one per part), history or anecdotes that are never asked, summary slides that repeat the concept slides, decorative motifs.
- **Diagrams the exam asks to draw stay** (as inline SVG): reproduce exactly the diagram a student should draw.
- **If the exam has a design or synthesis exercise**, give it its own part: the statement decoded into a step-by-step method, a service/tool map, the past papers answered as model solutions, the mistakes that cost points, then a new exercise + answers.
- **Closing:** the course in one table, the 20-question quiz (tagged by part), a checklist per exercise, the one-sentence statement. Skip the mixed final problem set.
- **Flag gaps honestly:** when an exam question covers a lecture missing from the files, answer from general knowledge in a small line that says so.
- If the reference engine is not available, write a small one: 1280×720 slides scaled to the window, ← → (→ reveals `.frag` first), `#sN` hash, O overview, F full screen, "Reveal next / Reveal all" on answer slides, footer with part name and slide number, progress bar in the part colour.

## Style rules

- Light theme: white slides on a cool grey ground, Georgia/Gelasio titles, Calibri/Carlito body, JetBrains Mono for code and numbers.
- One idea per slide; titles are assertions, not topics. Keep text short: slides are fixed 1280×720 and must not overflow.
- Every number, case and name comes from the course files; check the arithmetic in exercises (run it).
- Simulations explain themselves in a message line, and every state has a sentence.
- Add `<meta name="claude:search">` after the title when publishing as an artifact.