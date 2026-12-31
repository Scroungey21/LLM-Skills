# Protocol

## Task kinds

`search` (query a platform), `read` (fetch a queued link), `investigate` (analyse a saved page),
`verify` (second origin or a conflict), `disprove`, `prior-art`, `connect` (is there a relationship?),
`evaluate` (reconsider or rate), `method` (find a new source or approach), `measure` (one missing number
or audience layer), `diverge`, `evolve`.

States: `pending`, `investigating`, `investigated`, `duplicate`, `inaccessible`, `deferred`, `irrelevant`.
A task held by a worker that vanishes returns to `pending` after 45 minutes; `next` gives you your own
held task again, so a restarted session loses nothing.

## Where new tasks come from

- Each saved page queues its analysis; each fetched page queues its links.
- Each idea, opportunity and hypothesis queues `prior-art`, `investigate` and `disprove`.
- Each concept queues a search.
- Each live idea queues one missing measurement at a time, least tried first; each audience one unstudied
  layer. The kind of thing with the fewest ideas gets a search.
- When the queue is thin or links keep repeating, `next` reads the graph for gaps (conflicting findings,
  untested or single-source ideas, unconnected concepts, rejected ideas with new support) and then writes
  new directions: other query families and lenses, and one `method` task.

The last step always yields a task, which is why saturation cannot end a run.

## Graph

Nodes: objective, source, finding, entity, concept, component, recipe, idea, opportunity, hypothesis,
question, method, frame, metric, audience. Relations: `discovered-from`, `mentions`, `supports`, `contradicts`,
`derived-from`, `variant-of`, `competes-with`, `solves`, `depends-on`, `combines-with`, `inspired-by`,
`failed-because`, `requires-investigation`, `duplicate-of`, `related-to`, `unrelated-to`.

## How it learns where to look

- A site whose analysed pages yield nothing loses priority; one that pays gains it.
- `next` suggests the platform to try from what has paid off, while still trying untried ones (UCB1).
- `report.py strategy RUN` shows yields and failures. Change the walk with `--mix relevance,novelty,...` or
  `--disable reddit`, with `--why`. The change is versioned and rolled back automatically if, after at
  least 20 tasks, it finds less than before.
- Record what worked as a `method` node. `report.py methods RUN file.json` saves methods and platform
  records; `scour.py init --methods file.json` starts the next run with them.

The strategy can reorder and disable. It cannot switch off evidence checks.

## Commands

`scour.py`: init, next, done, lead, fetch, collect, video, add, show, finding, node, link, rate, reject,
pause, resume. `measure.py`: signal, need, competitor, channel, audience, layer, precedent,
record, define, category, card, rank. `interview.py`: questions, answer, ask, summary. `report.py`: brief, milestone, publish, audit, numbers, strategy, methods, blind, import,
probe. Every command takes `--help`.

`show RUN S3 --part 2` prints saved page text between markers that label it untrusted.
`report.py import NEWRUN export/scour.json` rebuilds a run without loss.
