# Divergence (optional)

Separate viewpoints, so ideas do not all grow from the first one. It only adds tasks and ideas to the
graph; the core works without it.

```
python diverge.py briefs RUN --count 5 --ideas 6
python diverge.py ingest RUN reply.json --frame contrarian --isolation subagent
python diverge.py run RUN --agent "claude -p {prompt}" --count 5      # separate processes, costs usage
python diverge.py frame RUN "night-market-seller" "You sell ... think from ..."
```

## Isolation, best first

1. `subagent`: one subagent per brief, given the brief and nothing else. Run them in parallel.
2. `separate-call`: independent CLI or API calls (`diverge.py run`).
3. `fresh-context`: a new session per brief.
4. `single-context`: you answer them one after another. Say so in your report: these are not independent.

Never paste other branches' ideas, the graph or your own favourites into a brief. Record the isolation that
really happened.

## Frames

Shipped: ordinary people (several), contrarian, first principles, inversion, another industry, competitor,
historian, failure analyst, economist, geographer, automator, biologist, random collision. Add frames for
the objective (the actual customer, a regulator, a speaker of another language). Frames whose ideas later
earn evidence are chosen more often; unused ones still get turns.

A frame changes what gets noticed. It does not make a claim true.
