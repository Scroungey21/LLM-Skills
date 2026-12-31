# Architecture

Style: functional core, imperative shell. The model reads, judges and invents; scripts remember, gate and
choose what is next. One SQLite file per run is the source of truth; every other output is rebuilt from it.

## Contract

| role | holds | may import |
|---|---|---|
| `scripts/rules` | decisions and formats; no files, network, clock | rules |
| `scripts/connections` | database, web, run folder | rules, connections |
| `scripts/entrances` | commands | rules, connections |
| `tools`, `benchmarks`, `tests` | checks and measurements | see `architecture-rules.json` |

Header and three banners in every script, functions about 30 lines, files about 400, no abbreviations.

## Map

| file | owns |
|---|---|
| `scripts/rules/frontier.py` | what to work on next, strategy choice, gap and expansion tasks |
| `scripts/rules/evidence.py` | quote gate, copy detection, source levels, idea status |
| `scripts/rules/evaluation.py` | idea standing, scores, graph gaps, metrics |
| `scripts/rules/evolution.py` | components, operators, parent selection |
| `scripts/rules/opportunity.py` | one idea's scorecard: demand, competition ratio, target line |
| `scripts/rules/audience.py` | how deeply an audience is understood |
| `scripts/rules/tuning.py` | how interview answers move the line |
| `scripts/rules/exports.py` | Canvas, linked notes, notebook data, blind sheet |
| `scripts/connections/store.py` | the SQLite database and atomic task claims |
| `scripts/connections/web.py` | fetching, robots, adapters, video captions |
| `scripts/connections/intake.py` | turning a retrieved page into source, tasks and links |
| `scripts/connections/workspace.py` | writing outputs and milestones into the run folder |
| `scripts/entrances/scour.py` | the research loop |
| `scripts/entrances/report.py` | resume brief, milestone, audit, strategy, import |
| `scripts/entrances/measure.py` | demand, needs, competitors, audiences, metrics |
| `scripts/entrances/interview.py` | questions for the user and their answers |
| `scripts/entrances/diverge.py` | optional isolated viewpoints |
| `scripts/entrances/evolve.py` | optional idea generations |
| `scripts/entrances/runner.py` | opt-in external loop |
| `tools/check_discipline.py` | this contract's checker |
| `tests/test_rules.py` | pure rules |
| `tests/test_commands.py` | end-to-end behaviour |
| `benchmarks/run_benchmarks.py` | mechanism experiments |
| `benchmarks/synthetic_world.py` | the invented webs they run in |
| `benchmarks/llm_arms.py` | six-arm comparison with a real agent |
| `benchmarks/concurrency.py` | parallel fetch timing |

Data files: `assets/adapters.json`, `assets/frames.json`, `assets/rubrics.json`, `assets/notebook.html`,
`assets/measures.json`, `assets/audiences.json`, `assets/questions.json`.
Instructions: `SKILL.md`, `references/protocol.md`, `references/evidence.md`, `references/evaluation.md`,
`references/sources.md`, `references/runtimes.md`, `references/objectives.md`, `references/divergence.md`,
`references/evolution.md`, `references/interview.md`, `references/measurement.md`,
`references/audiences.md`.

## One task, end to end

1. `scour.py next` refills the queue if thin (`frontier.py`), claims a task in one transaction (`store.py`).
2. The agent does it. A page enters through `intake.py`: source node, `investigate` task, `read` tasks.
3. `finding` passes the quote gate (`evidence.py`) or is refused; `measure.py` records pass the same gate.
4. `done` counts what was recorded under the task; that gain feeds strategy and site memory.
5. `report.py milestone` rebuilds outputs (`workspace.py`, `exports.py`).

## Where to change things

A new platform: `assets/adapters.json`. A new rating dimension: `assets/rubrics.json`. A new viewpoint:
`assets/frames.json`. A new breeding operator: `scripts/rules/evolution.py`. A new task kind: `HOW` in
`scripts/entrances/scour.py`. A target-line criterion or weight: `assets/measures.json`. A question:
`assets/questions.json`. An audience layer: `assets/audiences.json`. A new node kind: `PREFIXES` in `scripts/connections/store.py`.

## Data

Tables: `node` (id `I4`, `S12`...), `edge`, `task`, `page` (saved text), `sketch` (copy detection), `event`
(milestones, strategy versions, failures), `setting`. The divergence and evolution modules add nodes and
tasks only; nothing in the core imports them.

Run `python tools/check_discipline.py` and `python -m unittest discover -s tests`.
