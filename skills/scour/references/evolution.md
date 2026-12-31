# Evolution (optional)

Break what research found into parts, recombine them, research the children, repeat.

```
python evolve.py component RUN mechanism "weekly asynchronous turns" --domain board-games --origin F12
python evolve.py generate RUN --count 12 --seed 1
python evolve.py offspring RUN R4 --title "..." --summary "..."
python evolve.py discard RUN R5 --reason "no coherent product"
python evolve.py archive RUN
```

## Components

Slots: `problem`, `audience`, `mechanism`, `technology`, `format`, `distribution`, `monetization`,
`emotion`, `constraint`. Bank at least two each of problem, audience and mechanism. Take them from
findings (`--origin`), and from far-off domains: `--domain` is what makes distant combinations possible.
A part without an origin is recorded as your own invention.

## Recipes

The script picks parts and an operator; you decide whether the combination means anything.

- Script-chosen parts: pair coverage, crossover, distant swap, eliminate, constraint, inject.
- Meaning is yours: invert, subdivide, generalize.

Recipes are seeded and never repeated within a run. Parents come half from the ideas that nothing beats on
both quality and novelty, half from the best idea of each mechanism-and-audience niche, so strange or weak
lines survive beside popular ones.

## After an idea is born

It gets prior-art, investigate and disprove tasks. Do them before breeding from it again. Rejected ideas
stay; if a part of one later gains support, `next` asks you to reconsider it.

Novel wording is not a new idea. If an offspring is an existing product, record the competitor and reject it.
