# Standards for a concept GUI and its build notes

Adapted from the `app-idea-to-build-prompt` skill in this repo. Use them whenever the deliverable is a concept GUI (a clickable mock-up of an app that does not exist yet, or a redesign proposal).

## The concept GUI
1. **It demonstrates the features, it does not hint at them.** Every panel, toggle and flow described so far is reachable and works with mock data. A mock-up that only looks right costs a full extra round ("make it interactive"). Build it interactive the first time.
2. **One set of tokens everywhere** (colours, radii, spacing, type, motion). Never restyle per screen.
3. **Verify before showing it.** Run `scripts/lint.py` (it checks that every id the script reads exists, every inline handler is defined, and inline scripts pass `node --check`). Click through every control in a real browser. A broken demo is worse than a static one, because the viewer cannot tell your intent from a bug.
4. **It is the literal implementation reference, not a mood board.** Say so in the build notes, so a deviation during the real build is flagged instead of treated as licence.
5. **The design direction is written down** (which direction, from the deck or from the user's reference, with its tokens). A new reference arriving later is a full re-skin of the tokens, not a patch to one component.

## Real facts only
- Use the real numbers, names and states the project has. If the data does not exist yet, show it as mock data and label it as mock in the notes ("13 of 13 files" is from `eeh-core check-files`; the save list is mock").

## The build notes that go with it
Keep them short and addressed to the builder. Properties that matter:
- **Numbered sections,** cross-referenced by number, so later edits point at earlier ones precisely.
- **Two uncertainty tags, used consistently:** one for "reasonable default, flag before deviating", one for "stop and ask, do not guess". A third tag is noise.
- **A phased plan,** each phase ending in something demoable; no attempt at everything in one pass.
- **Contracts as rules,** not vibes: names, formats, states and what each screen reads and writes.
- **Each phase reports** what was deferred and what open questions came up.

## Working habits that go with it
- **Discuss before building** when the idea is new: a short, combined round of pointed questions and proposals. Do not gate progress on it; "you decide" is a complete answer.
- **Fix the cause, not the symptom.** For a reported visual bug, find the actual defect, fix it, and say in one sentence what was wrong.
- **Fix exactly what was asked.** Mention adjacent improvements separately; do not fold them in.
- **Keep both artifacts in sync.** A change that touches the GUI and the notes updates both in the same pass, or says which one is now stale.
- **Own mistakes plainly.** If an earlier pass left an inconsistency, say what it was and that it is fixed.
- **Close with a concrete summary:** what changed (screens, sections, tokens), anything uncertain, anything now possibly out of sync. Not "done, let me know".
- **Watch for terminology drift and stale cross-references** after renumbering; sweep for them deliberately.
