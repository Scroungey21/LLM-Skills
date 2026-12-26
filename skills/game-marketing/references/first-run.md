# First run for a game

Ask only what the project files do not answer.

1. Read the project first: README, vision or design notes, roadmap, build settings, existing store folder, the user's
   notes, and any marketing files. Note each answer with the file it came from.
2. Check for a release already under way (a store page, a test track, a sign-up). Look; change nothing.
3. Ask the rest in the chat as one numbered list, each with choices and your recommendation, so the user can answer
   "all recommended" or "2b". Write them where the user can see them, not only in a pop-up.
4. Save the answers in `GAME.md`. Unanswered items stay marked **open**; do not fill them with guesses.
5. Write `PLAN.md` without waiting for the open items: the three steps with their status and next actions, the events
   that fall before the deadline, and what blocks each step (a test requirement, a review time, a payout problem).

## What to find or ask

| Item | Notes |
|---|---|
| Genre and what is special in it | One sentence a stranger understands |
| Platforms, and which comes first | Each has its own page, demo and events |
| Price and how it earns | Paid, free with ads, in-app purchases |
| Money goal and by when | Drives the interest target below |
| Deadline | Release date or the latest acceptable one |
| What may be shown before release | preferences.md, or the default in SKILL.md |
| Free time | For videos, posting, answering creators |
| Paid tools | Ask before any paid tool |
| Payout country | Check that each platform can pay a seller there |
| Developer name and public contact | preferences.md; take the contact from the game's files |
| AI disclosure to creators | SKILL.md, "AI disclosure" |

Demo limits are asked at step 2, not now.

## Interest target

"Enough interest" is set per game from the money goal. For a paid Steam game, a rough estimate:

`wishlists needed = money goal / (price x share kept x launch conversion)`

Start with share kept 0.5 and conversion 0.10 to 0.20. These come from blogs, not from Valve: check them, label the
result an estimate, and show the range. For an ad-funded mobile game there is no reliable public figure for money per
install: say so, and agree a proxy with the user (installs, pre-registrations, retention) instead of inventing one.

If the target looks out of reach for the date, say so plainly and show what would have to change.

## GAME.md

```markdown
# Marketing record: <game>
Updated <date>.

| Item | Answer | Where it came from |
|---|---|---|

## Current step
<1, 2 or 3>: <what is left>

## Interest target
<number, formula and inputs, labelled estimate>

## Open questions
```
