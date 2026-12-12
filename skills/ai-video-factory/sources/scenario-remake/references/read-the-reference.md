# Read the reference until you could rebuild it blind

Write nothing for the new idea until `<work>/analysis.md` exists and **every second of the
reference has a row in its table**. A remake copies the reference's concept, its storytelling and
its style; you can only copy what you measured.

The analysis is for your own reading. Describe the reference in your own words, and never copy its
frames, footage, creator name, handle or exact caption lines into the remake or into a generation
prompt.

## Inputs (all from `scripts/breakdown.sh`, local, no credits used)

- `sheets/sheet_*.jpg`: one frame per second, 32 per sheet. Read all of them, in order.
- `full/*.png`: full-resolution frames every 5 s and at each cut. Read type, colour and detail here, never from thumbnails.
- `measure.txt`: camera motion every 0.5 s, palette, caption box position, pace, sound levels.
- `transcript.json` / `.txt`: word timings. Whisper mishears names and numbers, so check them against the frames. On music-only videos it invents words: trust the frames.
- Pull extra full-res frames with `ffmpeg -ss <t> -i ref/ref.mp4 -frames:v 1 <file>.png` wherever something changes faster than a second (a reveal, a strike-through, a flash).

## The eight parts

**1. The concept in one sentence, then the topic-neutral skeleton.**
The sentence says what the video *does* to the viewer, not what it is about ("a belief everyone
holds is disproved by a line-up you can measure with your eyes, then a twist changes what is being
measured"). The skeleton is the numbered beat list with the topic stripped out. It is what
transfers.

**2. Why it entertains.** A table: mechanism | where (seconds) | effect. Name at least:
- the opening hook and how fast it lands;
- every open loop, with plant time and payoff time;
- the escalation ladder (what gets bigger each rung);
- the personal hooks ("your", "you");
- the twist and how it is made fair (a setup, a source card);
- the scale shock or emotional peak;
- the participation ending (question, choice, share target, loop).

**3. Per-second table.** Columns: t | voice/caption (exact words, for your notes only) | picture |
camera (from `measure.txt`: whip, pan, tilt or hold, with px/s) | graphics (what appears, where,
how it animates) | sound (whoosh, pop, riffle, music changes). Merge seconds only when nothing
changes. Mark every hard cut and every identity change.

**4. The logic rules it never breaks.** The reference's world rules, written as rules: what a size
or a colour means, what stays where, what the camera's direction means, which change is caused by
what, what unknown versus known looks like. These become the remake's rules and feed the gate in
[logic-gate.md](logic-gate.md).

**5. Style spec, measured.** Canvas and fps; palette in hex (sky, ground, text box, accent,
annotation); set and render look; character style (outline, shading, size in frame, props); every
type role (serif, sans or mono, weight, colour, box, position in px on a 1920-tall frame, how it
animates, line length); annotations; camera grammar in numbers (moves per minute, whip speed and
length, hold length, cuts); pace (words per second, a new fact every n s); sound (voice level, bed
level under the voice, which sound effect goes on which event).

**6. Keep and swap.** What stays (all of the style and the skeleton), what changes (topic, facts,
characters, props, the resolution words), and the **rules a new topic must satisfy** to fit this
engine. Two examples:
- Ranking reveal: an assumed #1 that is really far down; 6 to 15 entries spanning 3x or less; one
  prop per entry; a second measure where something wins by 10x or more.
- What-if simulation: one impossible premise that changes a calm world by 8 s; a quantity that can
  climb on screen for the whole film; real numbers for each rung; one place or one camera move
  that can show the change; an ending question people can answer from their own life.

**7. Production read.** For each beat: is it a measurement, a diagram, a ranking, an exact
quantity, a rule-following crowd, text, or a character moving between places? Then it is built
deterministically (code, headless 3D, `build.py`). Is it one subject's organic motion in one
place? Then it can be generated. See the tool table in
[logic-gate.md](logic-gate.md#tool-per-beat).

**8. Three weakest seconds of the reference** and how the remake fixes each (see the upgrade
checklist in [story-engines.md](story-engines.md#upgrade-checklist)).

## Template

```
Reference:      <file>, <duration>, <fps>, <size>
Concept:        <one sentence: what it does to the viewer>
Skeleton:       1. ... 2. ... (topic-neutral)
Engine:         A to F from story-engines.md, or new
Entertainment:  mechanism | where | effect   (one row each)
Per second:     t | voice/caption | picture | camera | graphics | sound
Logic rules:    1. ... 2. ...
Style spec:     canvas | palette | set | characters | type roles | annotations | camera numbers | pace | sound
Keep / swap:    keep: ... swap: ...
Topic must:     <the constraints a new idea has to meet>
Production:     beat | build or generate | why
Weakest:        three seconds and their fixes
```

## What the remake side looks like: film 10 Strike

The remake is written against the analysis, in `concept.md`. For Scenario's Content Engine film 10
Strike (engine A, 30 s, music only) the remake side read:

- **Idea:** "What if lightning struck one metre from you?"
- **One world, one hero:** a low-poly hilltop under a storm, a lone tree, one person in a yellow
  raincoat with a black umbrella (the only saturated colour), alive because the bolt hits the tree
  beside them. Locked camera except one rise to space for the scale line.
- **Counters that never die:** COUNTDOWN 5 to 1, then EVENT CLOCK (slow motion) with AIR TEMP
  climbing from 18 to about 28,000 °C, then FLASHES ON EARTH (live, 44 per second).
- **Facts, each checked before the plan was shown:** about 28,000 °C (50,000 °F), five times the Sun's surface;
  leader and streamers connect about 50 m up; current spreads through the ground; 44 flashes per
  second worldwide (US National Weather Service and NASA).
- **Weak spots of the format fixed on purpose:** a counter running the whole film, a human in frame
  the whole time, an ending question ("How close have you been?"), a full 9:16 layout.
- **Production read:** four generated shots chained through five keyframes (organic motion in one
  place: wind, rain, the strike, steam, the rise to space); each number, label and caption drawn
  by `build.py`.

The episode file it was cut from is [strike.episode.json](../examples/strike.episode.json).
