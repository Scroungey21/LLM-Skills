# Benchmark results (2026-12-31)

## What this does and does not show

Everything below tests **mechanisms** in synthetic worlds with scripted policies. No language model took
part. It does not show that an agent using Scour finds better ideas than a single prompt or than Aggregate
Deep Research. That comparison (six arms, `llm_arms.py`) is written and runs against a fake agent, but
**has not been run with real models**.

Choices were tuned on seeds 0-29. The numbers here are seeds 100-129 (strategy: 0-99), 30 per cell.
Full tables: `results/run_log.txt` and the JSON beside it. Re-run: `python benchmarks/run_benchmarks.py`.

## Traversal: hidden opportunities found, of 12, after 300 page reads

| policy | clustered | scattered | spam-heavy | content farms | buried |
|---|---|---|---|---|---|
| breadth-first | 5.9 | 3.0 | **3.7** | 4.5 | **5.4** |
| depth-first | 1.3 | 1.9 | 1.8 | 1.6 | 1.8 |
| best-first | **7.3** | 6.3 | 1.5 | 4.9 | 4.9 |
| novelty | 3.4 | 4.2 | 0.7 | 3.4 | 2.6 |
| random | 3.7 | 1.5 | 1.9 | 1.8 | 3.3 |
| even mix of five | 6.3 | 4.8 | 1.8 | 4.8 | 4.5 |
| shipped blend with site memory | 7.1 | 5.5 | 2.2 | **5.3** | 5.0 |

The shipped blend (two parts best-first, one oldest, plus site memory) is not the best everywhere.
Breadth-first beats it under heavy random spam, and plain best-first beats it on clean link structures.
Site memory is what rescues content farms (without it best-first found 1.4 there) and costs a little
elsewhere.

## Ablation, 300 reads

| variant | found (of 12) |
|---|---|
| single pass (10 reads) | 0.0 |
| fixed research plan (132 reads) | 1.0 ± 1.2 |
| continuous, not following new terms | 3.5 ± 2.0 |
| continuous, no expansion | 5.0 ± 2.4 |
| continuous, no site memory | 4.9 ± 2.7 |
| continuous | 5.0 ± 2.4 |

The arms read different numbers of pages, so the first two rows show the value of reading more, not of
being smarter. Expansion never fired in this world: **it has no benchmark support**.

## Copy detection

| method | copies caught | different pages merged |
|---|---|---|
| Aggregate Deep Research v3 (8-word windows every 4th word, 0.6) | 449/600 | 0/450 |
| Scour (all 5-word windows, sketch, 0.5) | 600/600 | 0/450 |

The first method scores 0.00 when one word is added to the start of an otherwise identical page, because
every sampled window shifts.

## Choosing where to search (total yield, higher is better)

| chooser | slow drift | fast drift |
|---|---|---|
| fixed rotation | 690 | 1013 |
| best average so far | 802 | 1049 |
| Thompson sampling | 858 | 1136 |
| UCB1 (shipped) | 875 ± 174 | 1243 ± 140 |

UCB1 and Thompson are not separable under slow drift.

## Breeding ideas

| parent choice | hidden combinations found | pairs covered |
|---|---|---|
| conventional association (a model of it, not an LLM) | 2.0 ± 1.2 | 869 |
| uniform random | 4.5 ± 1.9 | 1810 |
| breed the top scorers | 4.2 ± 1.3 | 1298 |
| Pareto front | 4.1 ± 1.7 | 1461 |
| MAP-Elites | 4.0 ± 1.7 | 1346 |
| Scour mix: Pareto plus niche elites (shipped) | 5.3 ± 1.7 | 1286 |

The lead over uniform random is under one combination with a wide spread: suggestive, not established. Its
first version (elites, unusual and rejected ideas) was no better than random and was replaced.

## Parallel fetching

32 pages at 0.25 s each: 8.3 s one at a time, 1.0 s eight at once. One local host with the per-host pause
switched off; in real use the pause limits speed per site, so the gain comes from different sites.

## Live check

One real run on 2026-12-31 (objective: an unmet need behind a small game overlay utility): 75 sources
collected, the obvious idea ("pin a guide over the game") rejected on prior art (Steam's own overlay
already does it), one unvalidated question left (which overlay method is anti-cheat safe). It exposed two
bugs, both fixed: GitHub's issue search now needs `is:issue`, and a finding against a rejected idea was
turned into a "conflict" task. One run, operated by the author: an end-to-end check, not an experiment.

## Not measured

The six LLM arms; novelty, usefulness or feasibility of generated ideas; verification error rates on real
claims; model cost; adapters other than GitHub against their live services; any runtime other than plain
Python on Linux; Windows.
