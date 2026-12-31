# Measuring an opportunity

## Think below the surface

A list of "ideas to make money" is what everyone has read: treat it as a map of crowded ground. Work
from what makes things matter instead.

1. Find what worked before and why: `measure.py precedent ... --because "mechanism"`.
2. Find what a trade's ordinary work forces it to need: `measure.py need`.
3. Study the people (`audiences.md`).
4. Recombine mechanisms, needs and audiences that have never met (`evolution.md`, `divergence.md`).
5. Measure every new idea, keep the reason when one dies, and start again. A good result is a new
   starting point, not the end.

## Two kinds of demand, never mixed

| | what it takes | record with |
|---|---|---|
| proven | people asking for it, or for a close variant, on a page you opened | `signal` |
| potential | an industry's work justifies it, though nobody asked | `need` |

`measure.py signal RUN I1 --source S3 --quote "I'd pay for this" --type ask|complaint|workaround|paying
--match exact|variant --who handle --account genuine|unknown|seller|bot`

Each person counts once per platform. Sellers and bots do not count. A search snippet is a lead to open,
not proof. Read the profile when it is unclear whether someone is a customer or a seller, and use only
that. "Potential" is justified by two needs from two independent publishers, and stays an inference.

## Competition and uniqueness

`measure.py competitor RUN I1 "Name" --source S5 --match direct|partial --state active|weak|abandoned`

Ratio = weighted competitors / people asking (weights in `assets/measures.json`). It is unknown until
someone asks. Zero needs a real search: several queries on several platforms. Say "none found in N
searches", never "there is none". Search other names, other languages, and substitutes.

## The target line

`measure.py card RUN I1` shows every criterion as pass, fail or unmeasured, and the next step.
`measure.py rank RUN` orders all ideas; `report.py publish` writes `opportunities.md`.

Demand proven; audience understood; competition; not already on public idea lists; value; days to build;
days to first money; AI can build it; marketing cost zero; organic discovery; virality (media only,
from a measured comparable).

The limits are starting choices in `assets/measures.json`; the user's answers move some of them. An
estimate is labelled an estimate, and the least favourable rater counts. Meeting the line means the
evidence asked for is there. It does not mean money will arrive.

Also: `channel` (where to reach buyers, free or paid), `category`, `record I1 "metric" value --by you`.

## When a measure is not good enough

If a criterion stays unmeasured, or passes but you do not believe it, find another way to see it: another
platform, a proxy (job posts, search suggestions, paid substitutes, review counts, forum workarounds), or
a new metric: `measure.py define RUN "support requests per week" --how "..." --better low --target 2`.
Own metrics add to the line. They cannot replace a shipped one. State what a proxy does and does not show.

## Where people say what they want

| place | how |
|---|---|
| Reddit | your web search or the user's signed-in browser, at low volume, within its terms. Scripts cannot read it |
| X | the same; or `collect RUN x-recent "..."` with the user's own paid key in `SCOUR_X_TOKEN` |
| GitHub, Hacker News, Stack Exchange, Steam reviews | adapters (`sources.md`) |
| forums, app and shop reviews, job posts, YouTube comments, local platforms | browser, search, `video` |

Useful phrasings: "I wish there was", "is there a tool that", "I'd pay for", "why is there no", in every
language the audience speaks.

## Acting on a result

A cheap test (a post, a waiting list, a mock page, a pre-order) says more than any reading. Propose it.
Post, publish, message, spend or sell only when the user says yes to that action.
