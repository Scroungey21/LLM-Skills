# Decisions

| decision | why | undo |
|---|---|---|
| Separate skill; Aggregate Deep Research untouched | it produces a report; Scour never finishes | easy |
| SQLite, standard library only | atomic claims across processes, one file, runs on Windows and Linux | hard |
| Scripts hold state and gates; the model judges | models drift and forget; checks must not | hard |
| Traversal: best-first twice, oldest once, site memory | even hybrid mix lost to best-first; tuned on seeds 0-29 | easy |
| Platform choice: UCB1 | beat rotation, best-average and Thompson variants under drift | easy |
| Parents: Pareto front plus niche elites | first mix (with rejected and unusual) was no better than random | easy |
| Copy detection: all 5-word windows; CJK characters count as words | offset-sampled windows miss shifted copies | easy |
| Optional modules only add nodes and tasks | the core must run without them | easy |
| Public APIs through a JSON adapter file, no keys | new source without code | easy |
| No embedded third-party code; ideas credited in `NOTICE.md` | licences differ or are missing | - |
| External runner is a separate, explicit command | a chat cannot run in the background and calls cost money | easy |
| No PDF output | not asked for; the notebook, Canvas, notes and JSON cover use | easy |
| Checker: benchmarks and tests are relaxed; a function used by another file counts as used | contract scope | easy |
| Run folders are not committed | they hold other people's page text | - |
