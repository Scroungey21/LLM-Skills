# Video-type selector

Compiled 2026-11-01. Use this first when a request arrives: map what the user wants to a subskill, check the
disqualifiers, and decide whether this is a new channel. Then read that subskill's `SKILL.md` and its current-state doc.

## Quick map

| The user wants... | Subskill | Format it produces | Voice | Core asset source |
|---|---|---|---|---|
| A **news or "what just happened" explainer** (cyber, AI/ML, general tech; recent, sourced, volatile facts) | [news-explainer](../subskills/news-explainer/SUBSKILL.md) | long-form 16:9 + vertical Short + thumbnail per topic | synthetic male house voice (dots.tts), tempo-stretched | evidence screenshots/source cards + mechanism animations |
| A **mechanism / "how does this ordinary thing work" explainer** (evergreen, one object, to-scale, source-backed) | [everyday-systems-explainer](../subskills/everyday-systems-explainer/SUBSKILL.md) | long (3-7 min) + summary Short + thumbnail pair | cloned synthetic voice (OmniVoice/VoxCPM2; dots fallback), native pacing | drawn-to-scale 2D (history) / Blender 3D (current), real references |
| **Satisfying physics-simulation Shorts** ("what happens when X meets Y", measured verdicts) | [physics-simulation-shorts](../subskills/physics-simulation-shorts/SUBSKILL.md) | 1080x1920 Shorts (+ occasional long-form compilation) | none; foley only | Blender/Taichi MPM simulation, Cycles, CC0 foley |
| **Found-clip Shorts** (real clips someone filmed, in a fake-post card, with a one-line additive caption) | [clip-card-shorts](../subskills/clip-card-shorts/SUBSKILL.md) | 1080x1920 Shorts, several per day | the clip's own audio (+ calm CC0 bed if silent) | discovered real clips, agent-reviewed |
| **10-hour ambient** videos (or later quizzes) | [ambient-long-form](../subskills/ambient-long-form/SUBSKILL.md) | 10 h 1920x1080 video with synthesised audio | none; synthesised ambience | Blender-baked plates / procedural frame function, CC0 scans |
| **Something new** (a style none of the above covers) | start from the closest subskill, then [new-channel-playbook.md](new-channel-playbook.md) | | | |

## Decision guide

Ask these in order. Stop at the first decisive answer.

1. **Is the video built from someone else's real footage?** Yes -> `clip-card-shorts`. Check the stock-footage ban
   ([agent-principles.md](agent-principles.md) §2) and the rights/credit policy first. No -> continue.
2. **Is the subject recent news with facts that expire?** Yes (new CVE, model release, product launch, advisory, price) ->
   `news-explainer`. The deciding trait is *volatile facts + primary sources + a publication cutoff*. Evergreen -> continue.
3. **Does a viewer learn from watching a mechanism work?** If the point is "how does this object/process physically work"
   and the answer can be drawn/modelled to scale from real references -> `everyday-systems-explainer`. Do not use it for
   opinions, news, or things you cannot source or model accurately.
4. **Is the pleasure the outcome of a computed physical event, with no narration?** (press, drop, blade, steamroller, funnel...
   with a measurable verdict) -> `physics-simulation-shorts`. Requires you to be able to simulate it for real
   — no diffusion, no faked verdicts.
5. **Is it long, passive, low-stimulus background video (sleep, focus, "someone's here")?** -> `ambient-long-form`.
   Differences that matter: 10 h render, dim grade with no static bright element, synthesised audio, startle margin.
6. **Nothing fits** -> new channel (below).

## Disqualifiers (do not route here even if it looks close)

- `news-explainer` is wrong for evergreen "how X works" (that's HES's promise) and for anything where you can't name primary sources.
- `everyday-systems-explainer` is wrong when the story is a person/opinion/news item; when no real reference exists to draw/model to scale;
  and 2D production is **stopped** since 2026-10-10 (3D only; the owner uploaded all earlier 2D as-is).
- `physics-simulation-shorts` is wrong if you want narrated explanation, branded series ("not a show"), or any generative element.
  It is also wrong when the "result" cannot be measured from the sim.
- `clip-card-shorts` is wrong for compilations/countdowns/slideshows/ads/static images, for stock footage (never), and for clips > 60 s.
- `ambient-long-form` is wrong for anything with narration or an energetic arc.

## Mixed requests

- "A news video plus a Short" is one NEWS topic (full + Short pair).
- "A mechanism explainer with a satisfying physics demo clip" -> HES owns the video; MT is a separate channel and its assets/code are
  not reused across (ownership split, [agent-principles.md](agent-principles.md) §9). Ask the user.
- "Make a quiz/long-form for the clip channel" -> AMB (ambient + quizzes for the @examplechannel YouTube channel); whether it may use
  ExampleChannel release slots is an open owner decision.
- If the channel is ambiguous, ask — defaulting to the channel your agent owns.

## When to start a new channel (via [new-channel-playbook.md](new-channel-playbook.md))

Start a new channel only when **all** hold:
- The audience promise, format or production method differs from every existing channel (e.g. a different upload cadence, different
  visual identity, different rights model) — a different *topic* alone is not enough; add it as a topic family to the closest channel.
- You can answer every decision in the playbook (voice, visuals, captions/motion, music/audio, editorial contract, repeat-check ledger,
  rights/provenance, release path, QA doc, GPU needs) and write the answers down in the new subskill.
- The owner agrees that it gets its own directory, ownership entry, release calendar, and a new subskill under `subskills/<type>/`.

Otherwise extend an existing subskill: add a scenario to MT's catalogue, a new topic to HES's slate, a new edit style to ExampleChannel, a new scene to AMB.

## Before you start any type

1. Read the subskill's current-state/handoff doc (resume point, what is done, what is open).
2. Run the environment preflight ([environment-setup.md](environment-setup.md)); check GPU/TTS service state.
3. Check the channel's ledger/memory for repeats ([workflow.md](workflow.md) stage 1).
4. Respect the channel's invariants and the shared gates ([qa-gates.md](qa-gates.md), [agent-principles.md](agent-principles.md)).
