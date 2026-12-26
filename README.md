# LLM Skills

Skills for Claude Code, Claude.ai and other agent harnesses. Each skill is a folder of instructions, and sometimes scripts, that makes an agent follow a fixed method for a long job: research a topic, turn course files into study material, build a game, QA a project, hand work to another chat, make a repo page.

33 skills. Thirteen are a single `SKILL.md`, fifteen ship scripts, and five ship reference files only. The long description of each one is in [docs/skills.md](docs/skills.md). This page is the short version.

## Pick a skill

### Research and learning material

| Skill | What it makes | Use it when |
|---|---|---|
| `aggregate-deep-research` | A researched, source-checked interactive HTML guide on a topic (50 to 1000 sources, claim-to-source bindings, numbers ledger) | You need to understand a topic properly and trust the numbers |
| `yt-deep-extraction` | Transcripts, visuals, chapters and creator claims from a channel or playlist, a cross-referenced master report, an HTML lesson | You want to learn from or archive a whole YouTube channel |
| `anything-tplab` | A series of practical labs (TPs) with expected outputs, predict-and-explain checks, planted bugs and run-tested answer keys, as HTML and PDF | "Teach me X by doing", from course files or just a subject name |
| `short-gamey-lesson` | One interactive lesson page: tabs, step-through machines, line-by-line code, a game, an exam kit | An exam or oral defence is close and you have a short attention span |
| `learning-animation-maker` | An animated story, sandbox games scored by real simulators, a pathway mode and 2h/4h mock exams | The learner should be able to pass using the product alone |
| `galacticus-maker` | A validated skill-tree study pack with full lessons and a practice paper, as a `.galaxy` file and an offline HTML reader | You have a whole subject's files |
| `galacticus-pathway` | An A-to-Z interactive course from one lesson | "Teach me this lesson step by step" |
| `explain-code` | A step-by-step guide to a codebase, UML diagrams and an animated file-flow page | You want to understand code as if you wrote it |

### Exam and course packs

| Skill | What it makes | Use it when |
|---|---|---|
| `subject-full-guide` | A full revision guide with every exercise corrected, plus a mock final exam with its correction | You want everything on one subject, printable |
| `subject-short-resume-summary` | A 9 to 10 page visual PDF résumé of a whole course, built for beginners | You want a quick-memorise sheet |
| `exam-answer-guide` | A dense open-book cheat sheet modelled on how the professor sets exams | The exam lets you bring documents |
| `exam-variants-pack` | A corrected past exam plus variant mock exams in the same format, in one PDF | You have a past paper and want more like it |
| `revision-project-export` | One zip of a revision project with a handoff and a paste-ready prompt | You are moving the project to another account or chat |

### Build games, video and software

| Skill | What it makes | Use it when |
|---|---|---|
| `app-idea-to-build-prompt` | A clickable concept GUI and a structured build prompt for a coding agent | You have an app idea and no spec |
| `game-idea-to-build-prompt` | A complete build prompt for a game, reached through discussion first | You have a game idea and no spec |
| `game-builder` | A complete, readable game on one architecture and a free toolchain, with per-genre playbooks, a sound mix board and a text unslop sub-skill | You want a game of any type built |
| `mass-game-builder` | `game-builder` behind a question-first guide, plus Roblox, Minecraft modpacks and optional jobs | You want to be walked through the choices |
| `ai-video-factory` | Planned, produced, checked and scheduled YouTube videos of several formats | You run or start a video channel |
| `minimal-code` | Code with the fewest files and functions that still read clearly | Any build, fix or refactor |
| `code-discipline` | A codebase with an architecture contract, one file per thing and a checker script | You want it findable in a minute and learnable in an hour |
| `scenario-coverage-testing` | End-to-end QA through realistic multi-step user scenarios, with fix-forward recovery | You want to break an app built with an agent before shipping |
| `project-uphaul` | An audit and overhaul of a project you did not build, run as a pipeline of specialist skills | You inherited a messy project |
| `ghosty-spec` | Kiro-format specs (`.kiro/specs/`) and a resumable parallel task runner | Complex work where traceability beats speed |

### Work with agents

| Skill | What it does | Use it when |
|---|---|---|
| `context-handoff` | Writes `HANDOFF.md` and `handoff.json` so another chat can continue | A long conversation hits its limit |
| `context-resume` | Loads a handoff and checks it against the real files | You start the new conversation |
| `external-delegation` | Writes a self-contained prompt for another AI on another account | The next model cannot see this session |
| `model-routing` | Picks the model and effort for each sub-agent | You launch several sub-agents and want to spend tokens where they pay off |
| `download-drive` | Sends downloads and caches to the project drive, never C: | Any session that downloads or installs something heavy (Windows) |
| `virtual-display-testing` | Tests games and apps without opening windows on your monitors: headless first, then a virtual display | Test windows keep covering your screen |

### Design and publish

| Skill | What it makes | Use it when |
|---|---|---|
| `good-design` | A UI built from one dealt direction and a token set, checked by a linter and screenshots at three widths; routes detail to the installed typography, colour, layout, motion and accessibility skills | You design or mock up a page, app screen or launcher and want it to look made, not generated |
| `text-unslop` | Plain, human text: the owner's writing rules on top of ASD-STE100, for one paragraph or every line in a game | Text sounds like AI, marketing or business writing |
| `github-expressive-page` | A repo page: README, real screenshots, demo GIFs, About text, topics, legal note, with text written by ASD-STE100-based rules | You want a repo that explains itself and does not read like generated text |
| `game-marketing` | A store page, then a demo, then a checked list of creators with message drafts, with events placed around them | You are about to market or release a game |

## Example results

These examples use fictional inputs and show the kinds of files a skill can produce. They contain no real project names, course files, user paths or account details.

### Model routing

Input: "Plan a small documentation update with research, editing and link checks."

The `model-routing` skill assigns a separate tier to each stage instead of running every stage at the highest tier:

| Stage | Example assignment | Output |
|---|---|---|
| Research | sonnet, high | A short source-backed outline |
| Writing | sonnet, medium | Updated documentation draft |
| Verification | sonnet, high | Link and consistency checklist |

The table is illustrative. A project's own routing table and the user's instruction take precedence.

### Study material

A fictional request to explain "how a sorting algorithm works" can produce an interactive lesson with a step-through visualization, a short practice task and an answer key. `short-gamey-lesson` is built for this output; it does not need a real course archive for this example.

### Scenario testing

For a made-up shopping app, `scenario-coverage-testing` can turn "add an item, change its quantity, then remove it" into a user-flow checklist with expected results and recovery checks. This demonstrates the report format; it does not claim a test was run against a real app.

### Repo pages

Given a fictional command-line tool that renames files by date, `github-expressive-page` can draft a README with a one-line description, a sample command, install instructions and a limitations section. The skill requires real project evidence before it makes claims or creates media for an actual repository.

## Install

**Claude Code and other agents that read a skills folder.** Copy the skill's folder from `skills/` into your skills folder, for Claude Code `~/.claude/skills/<name>/`. Skills with scripts need the whole folder, because the agent runs those scripts.

```powershell
Copy-Item -Recurse skills\github-expressive-page $HOME\.claude\skills\
```

**Claude.ai.** Upload the matching file from `claude-web-skills/` (for example `github-expressive-page.skill`) on the plugin upload page, which accepts `.skill` files. A `.skill` is a zip with the skill folder at its root.

## Folder map

```text
skills/<name>/SKILL.md      the instructions, with name and trigger description at the top
skills/<name>/references/   longer rules the agent reads when it needs them
skills/<name>/scripts/      helpers the agent runs
skills/game-builder/sub-skills/  skills that travel inside their parent (claude.ai takes one SKILL.md per upload)
claude-web-skills/*.skill   one zip per skill, for Claude.ai
docs/skills.md              the full description of each skill
MODEL_ROUTING.md            the sub-agent model and effort table used by model-routing
tplab-lessons-ledger.md     lessons folded back into anything-tplab
```

## Limits

- A skill is a set of instructions. The result depends on the model and on the files you give it. I have not benchmarked any of them, so this page says what each one is built to produce, not how often it succeeds.
- Several skills are written around my own courses: lab sheets in the French TP/TD style, and exam packs modelled on a professor's past papers.
- `download-drive`, `github-expressive-page/scripts/window_capture.py` and `virtual-display-testing/scripts/vdisplay.py` are Windows only.
- Some skills need tools on your machine: LaTeX for the exam packs, headless Chrome for `subject-short-resume-summary`, `pip install markdown` for `anything-tplab`, ffmpeg for GIFs; ffmpeg with `numpy`, `scipy` and `soundfile` for the game builder's sound mix board; the Parsec Virtual Display Driver for `virtual-display-testing`.
- There are no screenshots of the study-pack skills in this repo, because their real outputs are built from private course material.

## License

Not chosen yet.

## Credits

`project-uphaul` bundles and builds on these open-source skills:

- Meta Skill Router: ananddtyagi/cc-marketplace (Anand Tyagi)
- Code Overhaul Skill: ehmo/code-overhaul-skill (Rasty Turek)
- Autoresearch Skill: ehmo/autoresearch-skill (Rasty Turek)
- ARA Rigor Reviewer: Orchestra-Research/AI-Research-SKILLs (Orchestra Research), originally from ARA-Labs/Agent-Native-Research-Artifact
