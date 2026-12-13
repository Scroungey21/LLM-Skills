---
name: code-quest-engine
description: Build a pixel-game coding course that teaches a programming system by doing (explain, instruction cards, watch line by line, fill gaps, write by hand) with a bundled compiler/simulator that checks learner code by behaviour. Use for "teach me to code X", hands-on algorithm mastery, exam code practice, ADHD-friendly coding lessons.
---

# Code Quest engine

Turns any set of algorithms into an interactive, pixel-game styled course in ONE self-contained HTML page. The learner never just reads: every example goes through three phases, and hand-written code is judged by running it in a simulator, so different-but-correct code passes.

Bundled and ready: C subset + **MPI** simulator (ranks as coroutines, real deadlock detection), C subset + **CUDA** simulator (host/device memory, every thread runs, out-of-bounds and data-race detection, `__shared__`/`__syncthreads`, atomics, events), Python subset + **Qiskit** statevector simulator, plain Python functions (number theory etc.).

## The teaching method (keep this order, it is the product)

Per system ("world"), in this order:

1. **How it works** (`sys`): 4-6 short pages, one idea each, each with a diagram and an everyday analogy. No code yet.
2. **Instruction cards** (`cmds`): every instruction the levels use, grouped. Each card: one real example line, each argument underlined in its own colour, one plain meaning per argument, one trap. Then **drills**: the learner types that single instruction; it is parsed and compared argument by argument ("argument 4 (dest) is not right").
3. **Levels**, easiest to hardest. Each level is one complete, runnable example and always has three phases:
   - **WATCH**: reference code beside a diagram; stepping highlights the active lines, explains them in <= 45 words, shows variable values.
   - **FILL**: the same code with 4-8 gaps on the parts that carry the idea (arguments, index formulas, conditions, the key call). The assembled program is run through the checker, so equivalent answers pass.
   - **WRITE**: empty editor with syntax colouring. A short "rules of this stage" contract fixes only what the tests must find (function/variable names, printed text). Everything else is free.
4. An **index page** links every phase of every level and every explanation page (hash routes, e.g. `#mpi-ring-code`).

Rules that make it work for restless learners: one idea per screen; under ~80 words visible per step; a concrete analogy per level; instant specific feedback (line number + what + why); progressive hints after each failure; progress saved locally; never a wall of text.

## Workflow

1. **Read the source material first** (course files, labs, exam guides). List the systems, the instructions each algorithm uses, and which algorithms the learner must fully master. Ask only if the list of algorithms is unclear.
2. Copy this skill folder to the working directory. Write one course pack file per world in `course/` and list them in `course/course.json` (title, tagline, search description, order). Read `references/schema.md` for the exact format, the diagram types and the test kinds. `course/` ships a complete worked example (MPI, CUDA, Qiskit: 24 levels) - imitate it.
3. Write each level's reference solution **inside the simulator's language subset** (see schema). Mark gaps with `«...»` directly in the reference code: one source of truth for watch, fill and write.
4. **Verify, never assume**: `node test.js course` must print `all levels and drills verified`. It runs every reference solution through its own tests, checks that every gap, when broken, is detected (a gap the tests cannot detect is a weak test: add an `expect`), checks every step's highlighted line exists, and that every drill answer is accepted.
5. Also feed the checker 2-3 *alternative* correct solutions and 2-3 classic mistakes per mastered algorithm (different names, another valid method, the deadlock, the missing guard) and confirm pass/fail and that the error message teaches.
6. `python3 build.py course dist/index.html`, open it in a real browser at phone and desktop width, click through one level of each world (watch, fill, write, a failing run).
7. Publish the built page as an artifact (or send the HTML file). Report what the simulator does not cover.

## Honesty rules

- The checker is a simulator of a subset, not the real compiler. Say so in the page (`sim` text of each world) and in your report. Code using features outside the subset gets a clear "not supported" message, never a false pass.
- Every number shown in a diagram or step must be produced by the reference code (compute it; do not guess).
- If the learner's real toolchain differs (version, API), follow their course files.

## Extending

- New instruction of an existing system: add a builtin in the matching runtime in `engine/lang.js` (`runMPI`, `runCUDA`, `runPy`) and its signature in the `*SIG` table so wrong argument counts/kinds produce position-by-position messages.
- New system on C or Python syntax (OpenMP, pthreads, NumPy...): add a `runX` function next to the others, register the `lang` in `check()`. Blocking operations `yield { wait: '...' }` so the scheduler can detect deadlock.
- New diagram type: add a renderer to `SC` in `engine/ui.js` (returns `[svgString, height]`, 320 logical px wide, colours only via tokens).
- Theme: all colours and fonts are tokens at the top of `engine/engine.css`.

## Files

- `engine/lang.js` - lexer, C and Python parsers, generator-based interpreter, MPI / CUDA / Qiskit simulators, `check()`, one-line `drill()` checker, syntax highlighter. No DOM; runs in node.
- `engine/ui.js` - router, pixel diagrams, the three phases, drills, editor, progress.
- `engine/engine.css` - pixel-game theme (tokens, hard borders, stepped shadows, no radius).
- `build.py` - assembles one HTML page from engine + course pack.
- `test.js` - headless verification of a course pack.
- `references/schema.md` - course pack format, diagram types, test kinds, supported language subsets.
- `course/` - worked example pack (parallel programming: MPI, CUDA, Qiskit, Fermat, Shor, matrix multiply).
