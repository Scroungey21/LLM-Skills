---
name: game-marketing
description: A step-by-step process for marketing a game - store page, then demo, then YouTubers and streamers, with events placed around them. Use it for ANY request about marketing, selling or releasing a game - store page or listing, capsule, banner or icon art, screenshots, store text, tags, AI declaration, demo, wishlists, pre-registration, Next Fest, themed fests and showcases, creators, streamers, outreach emails, keys, press, contact tracker, trailers, gameplay videos, devlogs, events calendar, release date, launch plan or money goal. Use it even when only one of these is named, and for a brand new game, so that the process never has to be explained.
---

# Game marketing

One process for every game. Do not ask the user to explain it.

## Start every time

1. Read [references/preferences.md](references/preferences.md): what the user already decided for all games. If it is
   empty, fill it during the first run.
2. Read the game's record, `<game>/_project/marketing/GAME.md` (or `<game>/marketing/GAME.md` if there is no `_project`
   folder). If it is missing, do the first run: [references/first-run.md](references/first-run.md).
3. Say which step the game is in, and work on the first unfinished step unless the user asks for another.
4. Rules, sizes and dates expire. Before you state one, open its page from
   [references/sources.md](references/sources.md) and give the link and the date you read it. If a page will not load,
   say so instead of relying on memory.

## Limits

Do not register, charge, publish, upload, send messages or change external accounts without the user's clear yes for
that exact action.

Draft everything. The user sends and publishes, or approves each action one by one. Never ask for a password or a code,
and never type one. Where you cannot open a site, write the text and let the user post it.

## The order

| Step | Work | It ends when | Read |
|---|---|---|---|
| 1. Store page | Images and text on each target platform | The user picked a concept, every checklist item passes on rules read today, and the page is live (or they chose to wait) | [store-page.md](references/store-page.md) |
| 2. Demo | A limited version, added to that page | The user approved the limits, the demo passes the platform's rules, and players can reach it from the page | [demo.md](references/demo.md) |
| 3. Creators | YouTubers and streamers | The list passed a second check, the tracker is filled, and the user sent or approved each message | [creators.md](references/creators.md) |

**Events move around step 3.** An event is close when its sign-up ends within 8 weeks: do it before the video push.
If it is farther, the video marketing comes first. See [events.md](references/events.md).

**After step 3**, compare interest with the target in `GAME.md` (set from the money goal). If it is reached, plan the
release. If not, and the deadline allows, wait for Steam Next Fest or the platform's nearest equivalent. Discuss the
rest with the user.

**When a platform lacks a step** (no demo, no wishlist, no coming-soon page), say so, offer the nearest thing and what it
requires, and let the user choose. Do not invent a step.

**Videos** can start at any point. For a standalone video request, use the known brief and [videos.md](references/videos.md) directly. Use `youtube-game-marketing` for a developer series, recording, YouTube edit or creator pitch. For a devlog, agree on the topic, real words, visual treatment and voice audition with the developer before editing. Prefer steady, real-time gameplay. Keep the campaign, contacts and permission to publish here.

## Words and pictures

- Store descriptions and all game text follow the `text-unslop` skill.
- No AI slop and no signs of AI in the game, its art or its text. That covers promo material: no AI voice-over and no
  generated promo art unless the user asks for it.
- Store art is clean and puts the game first. Show several concepts and let the user choose.
- Screenshots are real gameplay of finished features. A rendered or staged picture is named as one.
- Before release, ask what may be shown. A careful default is screenshots, a short trailer and a demo, with no long
  gameplay videos: a game can be copied, so show what sells it and keep the rest.

## Money

- Free tools and store fees only. Ask before anything that costs.
- Label every estimate, and say plainly when a money goal is not realistic.

## AI disclosure

The user chooses, for each game, what to declare, by kind of use (art, code, game text, translation, voice). A choice
for one game is not a choice for the next.

- Ask once per game, and record the answer and its date in the game's record.
- Platform rules bind whatever this file says. Before the user answers, open each target platform's form or rule and
  tell them once what it asks. If their choice leaves out something it names, say what could happen, then use their
  choice and do not raise it again.
- Declare only what they chose, on store pages, fest forms and creator messages. Let the page talk about what the game
  does well and why it is fun.
- Never write a false claim: not "no AI", and not "hand-made" for work that AI made. A direct question gets a true
  answer.
- **Messages to creators**, when the user gave no answer for them: mention the AI help if the game has little human
  design, otherwise leave it out.

## Records

Keep a game's files together in its marketing folder: `GAME.md` (answers), `PLAN.md` (steps, status, next actions),
`EVENTS.md`, `CREATORS.md`, `TRACKER.csv`, `videos/<name>.md`. Keep this skill free of any single game's details.

If you use helpers, follow the `model-routing` skill.
