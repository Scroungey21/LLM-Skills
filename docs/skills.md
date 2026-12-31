# Skill catalog

Full description of every skill in this repo. The short version, grouped by what you want to do, is in the [README](../README.md).

## Available Skills

### 1. `ghosty-spec`
**Spec-Driven Development & Wave DAG Engine**
Injects the Ghosty Spec-Driven Development (SDD) workflow and a parallel execution engine natively into the workspace, using the exact on-disk spec format read and written by the Kiro IDE.
- **Kiro-Compatible Format:** Reads and writes `.kiro/specs/{feature}/` with `.config.kiro` metadata, EARS-formatted requirements, and Kiro's own checkbox/task-numbering conventions, so specs are interchangeable with the real Kiro app in both directions.
- **Documentation First:** Forces the creation of rigorous requirements, architectural designs, and task lists before execution, honoring `workflowType` (requirements-first or design-first) and `specType` (feature or bugfix).
- **Resumable Wave DAG Execution:** Parses tasks into dependency waves, dynamically schedules them across specialized agents in parallel, and writes progress back into `tasks.md` so a run can be closed and resumed exactly where it left off.
- **Quality & Trackability:** Trades immediate speed for deliberate correctness, allowing drafts to be reviewed and modified before code is written.
*Use this when starting complex, multi-step projects where code quality, architectural integrity, and strict traceability matter more than raw speed.*

### 2. `aggregate-deep-research`
**Multi-Phase Deep Research Pipeline**
A robust, model-agnostic pipeline for comprehensive research. It transforms a simple prompt or topic into a full-fidelity interactive HTML guide through a strict multi-phase process:
- **Capability Probe & Web Research:** Gathering 50-1000 sources.
- **Decomposition:** Breaking the topic down into isolated aspects.
- **Standalone Reports:** Generating specific reports with claim-source bindings and numbers ledgers to prevent hallucinations.
- **Synthesis:** Aggregating data into a master synthesis and a final interactive HTML lesson.
*Ideal for critical personal research or generating comprehensive educational materials.*

### 3. `app-idea-to-build-prompt`
**App Idea → Concept GUI → Build Prompt**
Guides the full workflow for turning a raw app or product idea into concrete artifacts.
- **Concept GUI:** Creates an interactive HTML/CSS/JS concept that you can click through.
- **Build Prompt:** Generates a comprehensive and structured prompt designed to be handed off to an autonomous coding agent (like Claude Code) for the actual build.
*Use this when pitching an idea to flesh out features, make UI/UX design choices, and prepare a solid spec before development starts.*

### 4. `context-handoff`
**Lossless Conversation Exporter**
Exports the current conversation context into a structured, lossless package.
- Creates a human-readable Markdown transcript and a canonical JSON record.
- Bundles any uploaded files or images into a zip.
*Perfect for long conversations hitting context limits, sharing context with team members, or migrating a session to a new AI workspace without starting from scratch.*

### 5. `context-resume`
**Context Loader & Resumer**
The receiving-end counterpart to `context-handoff`.
- Reads the handoff package (`handoff.json`, `handoff.md`, and zip archives).
- Rehydrates the AI's context with all prior decisions, constraints, and files so work can continue seamlessly.
*Triggered at the start of a new conversation by uploading the handoff package to pick up exactly where you left off.*

### 6. `external-delegation`
**Cross-Session AI Handoff Prompt Generator**
Crafts a self-contained delegation prompt for handing off work to another AI session on a different account or platform.
- Translates current context, decisions, and codebase state into an over-specified prompt.
- Ensures the receiving model has exactly what it needs to continue without assumptions.
*Use when you need another model to continue work but the session boundary erases context.*

### 7. `project-uphaul`
**Project Audit & Overhaul Pipeline**
Runs a full, dynamic audit-and-overhaul pipeline on a project or codebase you didn't build or aren't familiar with.
- **Sequences specialist skills:** Calls router, review, and autoresearch skills in a specific order.
- **Diagnosis & Execution:** Classifies the project, scopes what's wrong, checks with the user, and executes the fix on a branch.
- **Bundled Capabilities:** Built using the Meta Skill Router, Code Overhaul Skill, Autoresearch Skill, and ARA Rigor Reviewer.
*Trigger this when you inherit a messy project, want to audit code built by a weaker model, or need a structured quality review.*

### 8. `yt-deep-extraction`
**YouTube Channel Deep Research & Extraction**
Deeply and losslessly extracts everything from a YouTube channel, playlist, or video list.
- **Gathers metadata, full transcripts, visuals, chapters, and creator claims.**
- **Compiles per-video research files, a cross-referenced master report, and an interactive HTML lesson.**
- Model and runtime agnostic; operates with whatever tools the host agent has available.
*Use this whenever you want to learn from, archive, build a course from, or mine knowledge out of any YouTube channel or set of videos.*

### 9. `scenario-coverage-testing`
**Full-Coverage Scenario QA for Agentic-AI Projects**
A domain-agnostic testing methodology that simulates realistic end-to-end user journeys across an entire project instead of isolated feature checks, with continuous monitoring and fix-forward recovery on every failure.
- **Universal Pipeline:** Maps any real project onto a 10-stage skeleton (intake → agent generation → wait/poll → review/edit → validation → issue detection → fix cycle → re-validation → finalization → post-completion check), then instantiates it with the actual screens, commands, and tools of the specific system.
- **Continuous Monitoring:** Every step is a checkpoint — watch logs, console output, network responses, exit codes after each action rather than only when something visibly breaks, catching silent failures (swallowed exceptions, degraded fallbacks) before they cascade into someone else's bug three steps later.
- **Fix-Forward Protocol:** When something breaks, stop at the exact failure point, diagnose root cause, apply the smallest correct fix, verify in isolation, then resume the scenario from that step so the persona's journey stays continuous and realistic — never restart-and-hope, never silently skip a step.
- **Coverage Matrix & Personas:** Builds an exhaustive surface inventory (GUI screens, CLI commands, API endpoints, agent handoffs, background jobs), designs 5-6 diverse personas covering every cell of that matrix with different entry points, tool combinations, data scales, and failure injection points, ensuring "full coverage" is a deliverable not a hope.
- **Deliverables:** Coverage matrix filled in, bug log for every incident found (with reproduction steps if unfixable), and a plain-language verdict summary of what's solid, risky, or needs human decision.
*Use this when you want to stress test or "break" an app built with Claude Code/Codex/omp.sh/Antigravity CLI, prep something for shipping, or run full QA on any agentic-AI project.*

### 10. `subject-full-guide`
**Comprehensive Course & Document Study Guide Generator**
Produces a complete, structured, printable course revision guide from attached course documents or a specified subject, delivered as a self-contained LaTeX document ready for PDF compilation or Markdown.
- **Exhaustive Coverage:** Captures every chapter's definitions, theorems, formulas, algorithms, worked examples, and comparative tables without silently cutting or shrinking material.
- **Strict Grounding:** Faithfully transcribes facts, formulas, and terminology exactly as presented in the source documents, preventing hallucinations and approximations.
- **Exercise-Solving Strategies:** Analyzes TD/TP practical materials and generates generalized problem-solving strategies grouped by topic, rather than isolated solved problems.
- **Multi-Part Splitting:** Automatically partitions extensive course materials into clean, numbered multi-part guides when content exceeds single-output constraints.
- **Publication Ready:** Formats output with complete document structure, tables of contents, standardized mathematical notation, and artifact-completion signaling.
*Use this when you need a complete, exhaustive, printable course guide or revision handout from lecture notes, slides, or textbooks instead of a surface-level summary.*
### 11. `galacticus-maker`
**Course Files → Galacticus Skill-Tree Study Pack**
Turns course files (slides, PDFs, notes, past papers) into a "galaxy": a validated skill tree of topic nodes with verbatim-quoted key facts, links, and the teacher's pathway.
- **Full Lessons:** Nodes on the learner's focus pathways get a guide, an interactive presentation, and a checkpoint; the galaxy also includes a main guide and a practice paper.
- **Validated Output:** Bundled scripts check ids, references, quote matching, lesson completeness, and hashes until the validator reports 0 errors.
- **Delivery:** A `.galaxy` file plus a self-contained offline HTML reader; supports handoff packages and "next part" continuation of an existing galaxy.
*Use this to turn a whole subject into an explorable study map.*

### 12. `galacticus-pathway`
**One Lesson → A-to-Z Interactive Course**
Builds a pathway-profile galaxy from a single lesson, lecture, or chapter that takes a learner from zero to mastery.
- **Ordered Steps:** Each step has a quote-grounded card, a guide, an interactive presentation (steppers, flows, comparisons, sandboxes, terminal replays), and a checkpoint.
- **A-to-Z Guide & Final Quiz:** The whole lesson on one page, plus a closing quiz.
- **Delivery:** A `.galaxy` file and one self-contained HTML page, validated by the bundled scripts.
*Use this for "teach me this lesson step by step"; for a whole subject use `galacticus-maker`.*

### 13. `game-builder`
**Agent-Built Games with One Standard**
A fixed architecture, code style, and vetted $0 toolchain for building complete, playable, human-readable games with an AI agent (Godot 4 by default; mapped to Unity and Unreal Engine 5).
- **Per-Genre Playbooks:** Party/co-op, platformer, shooter, racing, puzzle, strategy, survival, and more, solo or multiplayer.
- **Agents, Templates & Scripts:** Specialist agent definitions, code templates, a project scaffolder, a structure checker, boot-gate and networking tests.
- **Reference Library:** Engines, MCP tools, assets (CC0), networking, architecture, and QA checklists.
- **Sound Mix Board:** `scripts/make_mix_board.py` cuts real recordings into takes and builds one HTML page where the owner picks and tunes every sound by ear (20-band equaliser).
- **Text Unslop Inside:** say "unslop the text" and it rewrites every player-facing line by `sub-skills/text-unslop.md`.
*Use this to make, extend, or structure a game of any type.*

### 14. `game-idea-to-build-prompt`
**Game Idea → Build Prompt**
Guides a discussion that settles a game's vision, mechanics, style, engine, and toolchain, then writes one structured build prompt for a coding agent.
- **Discussion First:** Captures the idea, checks $0 feasibility, recommends style and engine, and runs a toolchain round.
- **Verified Prompt:** Includes a checker script and a worked example; the prompt is self-contained.
- **Companion:** Pairs with `game-builder`, but works without it.
*Use this when pitching a game idea and you want a ready-to-hand-off build prompt.*

### 15. `mass-game-builder`
**Guided, Question-First Game Building**
Asks what job to run, proposes answers, then loads only that path: `game-builder`'s method (Godot, Unity, Unreal, web), Roblox (Luau, Rojo) or Minecraft modpacks (NeoForge).
- **Optional Modules:** Idea research and vision speccing, a step-by-step build loop, juice and polish, playtesting, audit/remaster/remake and porting.
- **Kept Current:** `scripts/sync_from_game_builder.py` copies `game-builder`'s pages, the sound mix board and the text unslop sub-skill.
*Use this when you want to be walked through the choices. For a clear brief in Godot, Unity or Unreal, `game-builder` is enough.*

### 16. `minimal-code`
**"Minimal Code, Maximal Power" Coding Philosophy**
Writes, fixes, reviews, and refactors code with the fewest files, functions, and lines that still read clearly: one place per job, no wrapper or tape-function patches, readable by a beginner without memorizing the codebase.
- **Anti-Bloat:** Applies whenever the urge arises to add a helper, wrapper, utils file, abstraction, config layer, or workaround.
- **Companion:** Pairs with `game-builder` and `mass-game-builder`.
*Use this for any build, debug, refactor, or review request on an app, site, script, tool, bot, API, or game.*

### 17. `code-discipline`
**Navigable-Codebase Architecture Contract**
Builds, reviews, and audits any codebase (any language or architecture) so every file is findable in a minute and the whole project is learnable in under an hour.
- **Enforced Conventions:** A written architecture contract, one file per owned thing, full-word names, a header plus three ordered banners per file, short plain functions, and scale-ready stateless key-value data.
- **Navigation Kit & Checker:** `ARCHITECTURE.md`, `AGENTS.md`, `DECISIONS.md`, and a checker script.
*Use this for clean, readable, easily handed-over codebases.*

### 18. `explain-code`
**Codebase Explainer**
Explains a codebase so the reader understands it as if they wrote it.
- **Deliverables:** A step-by-step guide, UML diagrams, and an animated arcade-style HTML file-flow explainer.
*Use this for "explain/understand this code" requests.*

### 19. `model-routing`
**Sub-Agent Model & Effort Routing**
Chooses the model and reasoning effort for every sub-agent in long-horizon, multi-agent work, so top-tier tokens go only where they pay off.
- **Routing Table:** Finds the project's routing table, or builds one by asking a few questions fitted to the project.
- **Applied Per Stage:** Sets `model` and `effort` on every agent call and workflow `agent()` call.
*Use this before launching several sub-agents, writing or resuming a workflow script, or planning a multi-phase job. Not needed for a single quick sub-agent.*

### 20. `ai-video-factory`
**AI-Assisted YouTube Video Pipeline**
Plans, produces, QAs, and schedules AI-assisted YouTube videos and Shorts of many types: tech-news and everyday-mechanism explainers (2D/Blender 3D), physics-simulation Shorts, found-clip caption cards, 10-hour ambient videos, and theme formats (horror stories, manga recaps, chat stories, stickman storyboards, and more).
- **Bundled Tooling:** Pipelines, quality gates, a toolkit (dots.tts server, Remotion, VoiceStudio client), and release-calendar tooling.
*Use this to make, script, voice, render, review, schedule, or upload a video, or to start a new channel or format.*

### 21. `learning-animation-maker`
**ADHD-Friendly Learning Product Builder**
Builds a full-coverage learning product for any subject.
- **Contents:** An animated story, mechanic-based sandbox games scored by real simulators, a pathway mode, and 2h/4h mock exams.
*Use this when the learner should be able to pass using the product alone.*

### 22. `exam-answer-guide`
**Open-Book Exam Cheat Sheet**
Builds a dense, printable open-book exam answer guide from course documents and past papers, modelled on how the professor designs exams (LaTeX → PDF).
*Use this for an answer guide, cheat sheet, or formula sheet.*

### 23. `exam-variants-pack`
**Past Exam → Correction + Variant Mocks**
Turns a past exam (photos, PDF, or text) into a typeset exam with a full step-by-step correction, a model of how the professor designs exams, and variant mock exams in the same format with full corrections, all in one LaTeX PDF.
*Use this for past papers, "correct this exam", or "make variants".*

### 24. `revision-project-export`
**Revision Project Packager**
Packages a revision or study project (course inputs, generated guides and PDFs, sources, HTML artifacts, docs) into one zip with a handoff and a paste-ready context prompt.
*Use this to export, back up, move, or hand off a project to another account or chat.*

### 25. `github-expressive-page`
**GitHub Page Builder**
Builds or rebuilds a repo page: README, real screenshots, demo GIFs, About text, topics and a legal note. It first classifies the project (game or mod, desktop app, CLI, library, reverse-engineering tool, web app, AI skill repo), then follows the layout that works for that type, drives the real app to capture media, writes in plain language, and lints the README for filler phrases, semicolons, long sentences, missing alt text and oversized media.
- **Writing rules:** the owner's conditions on top of ASD-STE100 Simplified Technical English, the same base as `text-unslop`.
- **Researched layouts:** section orders per project type taken from about 75 real READMEs and GitHub's docs.
- **Scripts:** a Windows window driver and recorder, a frames-to-GIF tool with a size budget, and a README linter.
*Use this when you want a repo that looks good, explains itself, and does not read like generated text.*

### 26. `anything-tplab`
**Any Subject → A Series of Practical Labs (TPs)**
Builds a university-style lab course for any subject: a researched knowledge tree (beginner, career-capable, expert), a syllabus with an alignment matrix, then one TP sheet at a time.
- **Every step says what to expect:** each sheet shows the expected output at every step, asks the learner to predict and explain, and plants one debugging moment.
- **Hard to copy:** each learner gets their own variant. Answer keys are separate files, and their reference solutions were actually run.
- **Output:** one Markdown source rendered as an offline interactive HTML page and as a printable PDF (`md2html.py`, `md2pdf.py`, `annotate.py`).
- **Two inputs:** your own course files, or just the subject's name (it researches and pins versions of the sources).
- `tplab-lessons-ledger.md` at the repo root lists the lessons from past review rounds that were folded back into the skill.
*Use this for "teach me X by doing", lab sheets, travaux pratiques. Not for revision guides, mock exams or cheat sheets: use the exam and subject skills for those.*

### 27. `short-gamey-lesson`
**Study Material → One Interactive Lesson Page**
Turns code, reports or course notes into a single HTML page built for someone who needs to learn fast and has a short attention span.
- **One idea per tab,** in study order. Every tab follows the same rhythm: a short summary, a sentence to say out loud, a step-through "machine" that shows the mechanism, short cards, code with a note on every line, and self-check questions.
- **Numbers come from the sources or from a run.** If there is code, it is compiled and run on the course examples first.
- **Hands-on skills become a game** (fill the table, trace the algorithm) with instant feedback.
- **Last tab is an exam kit:** formulas, a jargon decoder, exact demo commands and flash questions.
*Use this when an exam, presentation or oral defence is close and the material has to go in fast.*

### 28. `subject-short-resume-summary`
**Whole Course → Short Visual PDF Résumé**
Builds one compact PDF (about 9 to 10 A4 pages) that covers every concept of a course in the course's own order, from the big picture down to the fine print.
- **Beginner pattern for every concept:** plain-words sentence, real-life analogy, picture, code or formula, then the classic trap.
- **Syntax breakdowns** word by word for the important instructions, plus how they combine into a working program.
- **Figures are inline SVG** drawn by the skill. The page is built as HTML and printed to PDF with headless Chrome, then checked for overflow and page count.
*Use this for a subject summary or a quick-memorise sheet. Not for full revision guides, mock exams or open-book cheat sheets.*

### 29. `download-drive`
**Keep Downloads Off the C: Drive**
A standing rule for any session on a Windows machine: downloads and heavy resources go to `<project>/temp/<name>/` and never to C:.
- **Ask only when needed:** the project drive is too full, the item is permanent or shared between projects, or there is no project folder. The question names the item, its size and the drives with free space.
- **Redirects caches** (`TEMP`, `HF_HOME`, pip, uv and npm caches) so tools do not write to C: behind your back.
- **Cleans up** the temp folder when done, adds `temp/` to `.gitignore`, and checks a published checksum before running a downloaded executable.
*It decides where a download goes. Whether to download at all is still your call.*

### 30. `good-design`
**One Direction, A Hard Floor, Checked In A Browser**
A method for UI that looks designed, built as a thin layer over the specialist design skills installed on the machine.
- **A dealt direction:** ten complete looks (palette, fonts, radius, motion, density, signature, what to avoid) in `references/directions.json`. `scripts/deal.py` picks one for the brief and skips the last three used, so consecutive builds do not converge. `--check` verifies the contrast of every entry.
- **A floor that does not bend:** tokens only, contrast, focus, 44 px targets, transform and opacity only, reduced-motion fallbacks, no invented metrics, no purple-blue gradient.
- **Checks:** `scripts/lint.py` finds floor violations in the source, and for concept GUIs also missing ids, undefined handlers and script syntax errors. `scripts/shoot.py` takes headless screenshots at 1440, 768 and 390 px.
- **Concept-GUI standards** adapted from `app-idea-to-build-prompt`: interactive the first time, one token set, verified before shown, the GUI is the literal implementation reference.
- **A router** that says which installed skill owns typography, colour, layout, motion, accessibility, writing, charts, Figma builds and reviews.
- Informed by Hallmark, Taste Skill, UI/UX Pro Max and Jakub Krehel's skills (all MIT). Nothing from them is bundled; `references/sources.md` lists what shaped it.
*Use this when you design, mock up, restyle or review any UI and want it to look made, not generated.*

### 31. `text-unslop`
**Plain, Human Text**
ASD-STE100 Simplified Technical English with the owner's conditions on top: clear first, one sentence rather than two, no repeated words, short, and no marketing or business tone.
- **One phrase is enough:** "unslop the text" rewrites the text in front of it, or every line a player can read in a game or app project.
- **Reversible:** a sheet of old and new lines, translations and text fit checked, the owner's own lines left alone.
- The same file travels inside `game-builder` as `sub-skills/text-unslop.md`.
*Use this when text sounds like AI, marketing or business writing.*

### 32. `game-marketing`
**Store Page, Demo, Creators**
One order of work for marketing a game, with checklists, rule pages to read again before each claim, and a record per game.
- **Store page first:** three concepts to choose from, then a checklist for each platform.
- **Then a demo, then creators:** each creator claim needs a link that was opened, and messages are drafted for you to send.
- **Nothing goes out** without your yes: no posting, sending, publishing or paying on its own.
*Use this when you market or release a game. It does not promise sales.*

### 33. `algorithm-step-visualizer`
**Algorithms, One Instruction at a Time**
Turns an algorithm from notes, code or a request into an interactive picture of each instruction and the state it changes.
*Use this when you need to see how an algorithm runs, or how two of them differ.*

### 34. `code-quest-engine`
**A Coding Course That Checks Your Code**
A pixel-game course that goes from explanation to writing by hand, with a bundled compiler or simulator that checks your code by behaviour.
*Use this to learn a programming system by doing.*

### 35. `exam-coach-interactive`
**Past Exams as a Study Page**
Turns past exams and lesson files into corrections, mock exams, animations and answers that you try before you open them.
*Use this when you have past papers and want to practise.*

### 36. `html-presentation-lesson`
**Course Review Deck**
Turns PDFs, slides or notes into one HTML deck with simulations, exercises with hidden answers and a final quiz.
*Use this to review a whole course in one file.*

### 37. `irl-simulation-lab`
**How It Really Works**
One HTML lesson that simulates networking, memory, storage, operating system or database concepts as real hardware and APIs do them.
*Use this when an abstract explanation is not enough.*

### 38. `scour`
**Continuous Research and Invention**
Asks about your goal, deadline and limits, then keeps a research graph in a local database. It studies audiences, measures proven and potential demand, competition ratio and uniqueness against a target line, accepts a claim only with a quote from the saved page, queues a prior-art and a disprove task for every idea, and always has a next task. Writes a notebook page, an Obsidian canvas, linked notes and a JSON export. Divergence (isolated viewpoints) and Evolution (recombined parts over generations) are optional. Whether it finds better ideas than a single prompt has not been measured: see [its benchmark results](../skills/scour/benchmarks/RESULTS.md).
*Use this to hunt for video, app, Steam or game ideas until you tell it to stop.*

## Claude.ai packages only

These six have a `.skill` file in `claude-web-skills/` and no folder in `skills/`.

- `context-intake`: asks a short set of questions with suggested answers before a task starts.
- `interactive-full-guide`: turns a whole course into one HTML exam course.
- `mc-mod-idea-to-build-prompt`: turns a Minecraft mod or modpack idea into a creative vision and a build prompt.
- `scene-idea-to-build-prompt`: turns a short idea into a build prompt for a 3D scene.
- `vn-maker`: makes a 3D visual novel as one offline HTML file.
- `ytp-twister`: makes old-school YouTube Poop edits from a song or a clip.

## HQ coded SFX (`hq-coded-sfx`)

Makes game and app sound effects from code and CC0 recordings. You choose per sound and at each step: CC0 only, HQ coded only, a mix with either side first, or your own files. `game-builder` and `mass-game-builder` carry a copy in `assets/hq-coded-sfx.zip`. Based on owoevan-dev/sfx-skill 0.5.3 (MIT).
