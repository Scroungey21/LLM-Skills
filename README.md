# LLM Skills

Skills for Claude Code and Claude.ai that make an agent follow a fixed method for a long job: study a topic, turn course files into lessons, build an app or a game, test it, hand the work to another chat.

[Install](#install) · [The 45 skills](#the-45-skills) · [Full descriptions](docs/skills.md)

![A lab sheet with a time tag, three goal chips, two idea cards and a first numbered step with Python code](docs/media/sample-lab.png)

A lab sheet built by the `md2html.py` script of `anything-tplab` from [this sample file](docs/media/sample-lab.md).

A skill is a folder with a `SKILL.md` file, which says when to use it and what to do, and sometimes scripts and reference files. The agent reads the short description first, and loads the rest when your request matches.

## Install

**Claude Code, or another agent that reads a skills folder.** Clone the repo, then copy the folder of each skill you want. Copy the whole folder, because some skills run their own scripts.

```powershell
git clone https://github.com/Scroungey21/LLM-Skills.git
```

```powershell
New-Item -ItemType Directory -Force $HOME\.claude\skills
```

```powershell
Copy-Item -Recurse LLM-Skills\skills\minimal-code $HOME\.claude\skills\
```

On macOS or Linux, the last two commands are `mkdir -p ~/.claude/skills` and `cp -r LLM-Skills/skills/minimal-code ~/.claude/skills/`.

**Claude.ai.** Upload the matching file from [`claude-web-skills/`](claude-web-skills) (for example `minimal-code.skill`) on the plugin upload page, which accepts `.skill` files. A `.skill` file is a zip with the skill folder at its root.

## The 45 skills

39 are folders in [`skills/`](skills): 16 are a single `SKILL.md`, 19 ship scripts and 4 ship reference files. The last 6 exist only as Claude.ai packages.

### Research and learning material

| Skill | What it makes | Use it when |
|---|---|---|
| `aggregate-deep-research` | A source-checked interactive HTML guide on a topic (50 to 1000 sources, each claim bound to its source) | You need to understand a topic and trust the numbers |
| `scour` | A growing research graph: findings tied to quotes, demand and competition measured per idea, a notebook page and an Obsidian canvas | You want digging or inventing that goes on until you stop it |
| `yt-deep-extraction` | Transcripts, visuals, chapters and creator claims from a channel or playlist, a master report and an HTML lesson | You want to learn from or archive a whole YouTube channel |
| `anything-tplab` | A series of practical labs with expected outputs, planted bugs and run-tested answer keys, as HTML and PDF | "Teach me X by doing", from course files or a subject name |
| `short-gamey-lesson` | One interactive lesson page: tabs, step-through machines, a game, an exam kit | An exam is close and you have a short attention span |
| `learning-animation-maker` | An animated story, sandbox games scored by real simulators and timed mock exams | The learner should be able to pass with the page alone |
| `algorithm-step-visualizer` | Interactive, instruction-by-instruction pictures of how an algorithm runs | You need to see how code changes state |
| `code-quest-engine` | A pixel-game coding course with a bundled simulator that checks your code by behaviour | "Teach me to code X" |
| `irl-simulation-lab` | One HTML lesson that simulates a technical concept the way real hardware and APIs do it | "Show me how this really works" |
| `galacticus-maker` | A skill-tree study pack with full lessons and a practice paper, with an offline reader | You have a whole subject's files |
| `galacticus-pathway` | An A-to-Z interactive course from one lesson | "Teach me this lesson step by step" |
| `explain-code` | A step-by-step guide to a codebase, UML diagrams and an animated file-flow page | You want to understand code as if you wrote it |

### Exam and course packs

| Skill | What it makes | Use it when |
|---|---|---|
| `subject-full-guide` | A full revision guide with every exercise corrected, and a mock final exam | You want one subject in one printable file |
| `subject-short-resume-summary` | A 9 to 10 page visual PDF summary of a course, built for beginners | You want a sheet to memorise fast |
| `exam-answer-guide` | A dense open-book sheet modelled on how the professor sets exams | The exam lets you bring documents |
| `exam-variants-pack` | A corrected past exam and more mock exams in the same format, in one PDF | You have a past paper and want more like it |
| `exam-coach-interactive` | A study page from past exams: corrections, mock exams, animations, answers you try first | You have past exams and want to practise |
| `html-presentation-lesson` | One HTML review deck with simulations, exercises with hidden answers and a final quiz | You have course slides or notes |
| `revision-project-export` | One zip of a revision project with a handoff and a prompt to paste | You move the project to another account or chat |

### Build apps, games and video

| Skill | What it makes | Use it when |
|---|---|---|
| `app-idea-to-build-prompt` | A clickable concept screen and a structured build prompt for a coding agent | You have an app idea and no spec |
| `game-idea-to-build-prompt` | A complete build prompt for a game, reached through discussion | You have a game idea and no spec |
| `game-builder` | A readable game on one architecture with free tools, with a playbook per genre | You want a game built |
| `mass-game-builder` | `game-builder` behind a question-first guide, with Roblox and Minecraft modpacks | You want to be walked through the choices |
| `ai-video-factory` | Planned, produced, checked and scheduled videos in several formats | You run or start a video channel |
| `minimal-code` | Code with the fewest files and functions that still read clearly | Any build, fix or refactor |
| `code-discipline` | A codebase with written architecture rules, one file per thing and a checker script | You want a beginner to find any part fast |
| `scenario-coverage-testing` | End-to-end testing through realistic multi-step user scenarios | You want to break an app before you ship it |
| `project-uphaul` | An audit and overhaul of a project you did not build, with specialist skills in order | You inherited a messy project |
| `ghosty-spec` | Kiro-format specs and a task runner that runs tasks in parallel and resumes | You need to trace complex work |

### Work with agents

| Skill | What it does | Use it when |
|---|---|---|
| `context-handoff` | Writes `HANDOFF.md` and `handoff.json` so another chat can continue | A long conversation hits its limit |
| `context-resume` | Loads a handoff and checks it against the real files | You start the new conversation |
| `external-delegation` | Writes a self-contained prompt for another AI | The next model cannot see this session |
| `model-routing` | Picks the model and effort for each sub-agent | You launch several sub-agents and watch token cost |
| `download-drive` | Sends downloads and caches to the project drive, never C: | An agent downloads or installs something heavy (Windows) |

### Design and publish

| Skill | What it makes | Use it when |
|---|---|---|
| `good-design` | A UI from one chosen direction and a token set, checked by a linter and screenshots at three widths | You want a page or app screen that looks made, not generated |
| `text-unslop` | Plain, human text, from ASD-STE100 Simplified Technical English with a few more rules | Text sounds like AI, marketing or business writing |
| `github-expressive-page` | A repo page: README, real screenshots, About text, topics and a legal note | You want a repo that explains itself |
| `game-marketing` | A store page, then a demo, then a checked list of creators with draft messages | You are about to release a game |

### Claude.ai packages only

| Skill | What it does |
|---|---|
| `context-intake` | Asks a short set of questions with suggested answers before a task starts |
| `interactive-full-guide` | Turns a whole course into one HTML exam course |
| `mc-mod-idea-to-build-prompt` | Turns a Minecraft mod or modpack idea into a creative vision and a build prompt |
| `scene-idea-to-build-prompt` | Turns a short idea into a build prompt for a 3D scene |
| `vn-maker` | Makes a 3D visual novel as one offline HTML file |
| `ytp-twister` | Makes old-school YouTube Poop edits from a song or a clip |

## Limits

- A skill is a set of instructions, so the result depends on the model and on the files you give it. I have not benchmarked them: this page says what each one is built to make, not how often it succeeds.
- Several skills are written around my own courses: lab sheets in the French TP/TD style, and exam packs modelled on a professor's past papers.
- Some packages in `claude-web-skills/` differ from their folder. The package is newer for `aggregate-deep-research` and `game-idea-to-build-prompt`. The folder is newer for `ai-video-factory`, `context-handoff`, `context-resume`, `game-builder`, `good-design` and `mass-game-builder`.
- The zips in the 1.0.4 release are older than this page. Clone the repo to get the current set.
- `download-drive` and `window_capture.py` in `github-expressive-page` run on Windows only.
- Some skills need tools on your machine: LaTeX for the exam packs, Chrome for `subject-short-resume-summary`, `pip install markdown` for `anything-tplab`, and ffmpeg (with `numpy`, `scipy` and `soundfile`) for GIFs and the game builder's sound work.

## Folder map

```text
skills/<name>/                the skill: SKILL.md, references/, scripts/
claude-web-skills/*.skill     one zip per skill, for Claude.ai
docs/skills.md                the full description of each skill
MODEL_ROUTING.md              the sub-agent model table that model-routing uses
tplab-lessons-ledger.md       lessons folded back into anything-tplab
```

## License

Not chosen yet.

## Credits

`project-uphaul` bundles and builds on these open-source skills:

- Meta Skill Router: ananddtyagi/cc-marketplace (Anand Tyagi)
- Code Overhaul Skill: ehmo/code-overhaul-skill (Rasty Turek)
- Autoresearch Skill: ehmo/autoresearch-skill (Rasty Turek)
- ARA Rigor Reviewer: Orchestra-Research/AI-Research-SKILLs (Orchestra Research), originally from ARA-Labs/Agent-Native-Research-Artifact
