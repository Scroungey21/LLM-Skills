# Topic history and novelty (canonical, any channel)

Owner of this rule: this file. Channel files keep only their own numbers and pillars.
Tool: tools/topic/novelty_check.py. Ledger: <channel>/topic-history.json.

## Why
A channel that repeats its own ideas loses its audience. Every candidate topic is checked against the ledger
before any research money or time is spent on it. The same ledger also stops the same event being made twice
as a long video and a Short.

## What the ledger holds (topic-history.json)
Required fields per entry: slug, event_key, status, release_date. Useful fields: place, actors (list),
mechanism, era, source_urls (list), sensitivity, format, style_ids, note.
Top-level "exclusions": event_keys the channel will not make (another channel's topic, a known duplicate, a
topic a human has ruled out). Keys are lower-case, one line each.

event_key is the identity of a topic. Write it as a short stable phrase: "harbour-lamp-1961", "fbi-agent-kkk-infiltration".
Two titles about the same event share an event_key.

## Verdicts
| Verdict | Condition | Action |
|---|---|---|
| block | event_key already in ledger (any status) | do not proceed |
| block | event_key on exclusions | do not proceed |
| block | a source URL already used by an entry | do not proceed |
| block | same place AND an overlapping actor within same_place_actor_days (default 365) | do not proceed |
| warn | two of mechanism, era, place shared with an entry inside shared_attributes_days (default 90) | a human decides, and the reason is written into the candidate note |
| pass | none of the above | proceed to research |

Thresholds are overridable per channel in the channel file. A human override of a block is written into the
ledger entry with the reason. Nobody overrides silently.

## Procedure
1. Write candidate.json (event_key, place, actors, mechanism, era, source_urls, planned_date).
2. Run: python tools/topic/novelty_check.py --history topic-history.json --candidate candidate.json
3. On block: drop the candidate or change the angle with a new event_key that is truly different.
4. On warn: record the decision and the reason in the candidate note before research.
5. On pass: the candidate becomes an intake.md and enters the pipeline.

## Adjacent-mystery rule (from the everyday-systems channel, generalised)
Favour topics that form a system with earlier entries (a later episode points to an open question from an earlier one).
State the seed in the outro. Do this only when the material supports it: never as filler.

## Channel-specific values (kept in their channel files)
- Physics channel novelty (season/novelty.py): scenario_gap 6, same_scenario_max_shared 1, recent_window 4, recent_max_shared 1.
- Everyday-systems pillars and the 60-topic reservoir: subskills/everyday-systems-explainer/references/topic-selection.md.
- News channel topic-history.json (slots and release dates): subskills/news-explainer.
