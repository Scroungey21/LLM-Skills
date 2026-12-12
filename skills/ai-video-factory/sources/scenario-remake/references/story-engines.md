# Story engines: the formats behind faceless vertical shorts

Use this to name the engine of a reference fast. When a reference fits none, write its skeleton
in the same shape and give it a new letter. Each engine lists the films from Scenario's Content
Engine that use it (30 s each, made with the first version of this skill).

## What the formats share

1. **Frame 0 is the hook, as text over the opening picture.** Never a black title card. A
   "What if...?" question ("What if lightning struck one metre from you?"), a bare premise, a
   surprising claim about an everyday object ("Microwaves don't cook food from the inside."), a
   relatable task, or a countdown ("Don't scroll. It lands at zero.").
2. **One premise, one world.** One scene or one continuous camera move carries the video, with as
   few hard cuts as the story allows. Change is shown by the world changing (time-lapse, descent,
   acceleration), not by cutting away.
3. **One number climbs the whole time.** A HUD counter (depth, time, speed, temperature, a
   countdown) moves on every beat. It is the retention bar: people stay to see where it ends.
4. **One fact per beat.** One short sentence (4 to 12 words) every few seconds, carrying a real
   number, often with a source feel ("They connect about 50 m up.").
5. **Escalate, then turn.** A myth check, a scale jump (street, country, planet), or a white-out.
6. **End on a question or a loop.** The end card repeats the hook with one line people can answer
   from their own life ("How close have you been?", "Where would you hide?"), or the last line runs
   into the first so the video loops.
7. **A small honesty line.** "Hypothetical · figures are rough estimates", "Fiction", "Satire".
8. **Stylised 3D for simulations.** Low-poly worlds, toon characters, clean product cutaways. One
   restrained palette, one accent colour, soft light.
9. **Type does the talking.** A serif for title and captions, small letter-spaced caps for labels,
   big numerals for the counter, all inside the platform's text safe zone.

## The engines

### A. What-if simulation, music only
Content Engine films: 01 Freefall, 02 Lights Out, 05 Shrinking, 06 Zipper, 08 No Air, 10 Strike,
11 Magnet, 12 Rising Tide, 13 Mayday.

| Beat | Share of the film | What happens |
|---|---|---|
| Hook | first 2 to 3 s | "What if [impossible premise]?" over the calm opening world |
| Ground | next few seconds | Where and when; the counter at its normal value |
| Trigger | by 8 s at the latest | The change happens |
| Escalate | most of the film, one rung every 2.5 to 5 s | The counter jumps; one consequence plus one real number |
| Scale jump | late | City to country to planet, or the aftermath |
| Peak | | The extreme |
| End card | last 3 s | The question again, plus one line that asks for a comment |

Camera variants: one locked camera with time jumps (02 Lights Out), one continuous descent (01
Freefall), a locked camera that rises to space only for the scale line (10 Strike), a
second-person point of view under a countdown (13 Mayday).
HUD: label, big number and sub-line top-left; an optional second counter top-right; "+1 WEEK"
jump labels; a one-word status. Sound: one music track and a few sound effects, no voice. The text
carries the whole story, so sound-off viewers miss nothing.

### B. What-if with narration
Content Engine films: 03 No Sleep, 15 Invisible.
Engine A plus a voice that reads each caption. Two shapes: staged (stage dots such as STAGE 1/3,
timeline labels such as "Hour 17", "Day 2", a myth check, a recap, a loop), or a gift that turns
into a curse ("Walk anywhere. Nobody ever sees you coming." then "But here's the catch nobody
mentions. You'd be blind."), shot as a dark studio product film with the key word of each caption
in the accent colour.

### C. How it works, narrated
Content Engine films: 04 Microwave, 07 Tap ("Your bank card has no battery.").
Hook with a surprising claim about an everyday object. Then mechanism steps inside a clean cutaway
3D model, word-by-word captions with the key word boxed (`build.py`'s `words` caption style), a HUD
state that changes per step (07: ASLEEP, POWERED, SIGNED, SENT, BANK, APPROVED), a myth-busting
line, a "here's the weird part" beat, and a short practical sign-off ("So... stir halfway.").
Voice: quick, friendly, short sentences.

### D. Character skit
Content Engine film: 09 Password.
One relatable frustration, a toon character in front of a screen, three escalating attempts under
an attempt counter, a sidekick who solves it in two seconds, and a twist line. Dialogue voices,
centred captions. The screen content is never readable: what it says is drawn in code, or not at
all.

### E. Attention-hook ad
Content Engine film: 14 Scroll Stopper.
A macro shot under a countdown that keeps the viewer waiting (FRAMES TO IMPACT), then the turn:
"You just held your breath for a phone that doesn't exist." The film names the attention it just
held, puts the brand in that slot, pays off the countdown and ends on a call to action. It sells
attention itself, so any brand can take the slot.

### F. Ranking reveal, narrated
A Scenario ranking film made with this skill: "The animal that sleeps the most isn't the sloth."
A belief everyone holds about who is #1 is disproved by a line-up you can measure with your eyes
(stack height = the number), climbed rank by rank through characters the viewer knows; then a twist
changes what is measured and a giant wins by 10x or more.

| Beat | Share of a 60 s film | What happens |
|---|---|---|
| Knock-down | 0 to 4 s | The assumed #1 celebrates on its stack; a strike-through; its real rank in red |
| Hidden answer | 4 to 7 s | A whip along the row to #1 as a silhouette, its value circled (the open loop) |
| Ground | 7 to 11 s | Back to the dismissed favourite: its real value and the fair reason |
| Ladder | 11 to 30 s | Rung by rung: each a character with one prop, introduced by what it does to *you*, a bigger number each time |
| Reveal | 30 to 37 s | The silhouette resolves; a punchline prop; the label circled |
| Setup | 37 to 41 s | Something huge is foreshadowed; a source card states the measure's limit |
| Twist | 41 to 51 s | The second measure: a tower too tall for the frame, then a pull back; translate it into a human unit with a counter |
| Resolution | 51 to 55 s | The two winners side by side, one word under each (SLEEPS / HIBERNATES) |
| Choice + loop | 55 to 60 s | A binary question, a share line with a named target, and the last word runs into the hook |

Rules: one row in rank order (camera moving right = climbing); heights strictly proportional; the
ranked values span 3x or less so the row reads in one frame, and the 10x jump gets its own tower;
silhouette = unknown, colour + prop + label = known; every spoken number is a tag on its stack in
the same second; whips of 0.5 to 1.5 s between holds of 1.5 to 3 s; about 3 words per second. Build
the row in code or headless 3D, not with a video model: no video model keeps a dozen stacks
proportional through a whip.

### A variant: the butterfly chain
Content Engine film: 06 Zipper ("What if every driver merged at the last second?").
One tiny daily rule goes planet-wide. One coloured hero in a grey crowd, a throughput counter, then
a deadpan chain of consequences that scales from the street to the city, the country and the
planet. Then a real trial that proves the odd one right. Label the satire as satire; only the
reversal is presented as fact. Build the traffic or the queue deterministically (see the 06 Zipper
row in [logic-gate.md](logic-gate.md)).

## Upgrade checklist

The common weak spots of these formats. A remake should fix every one that applies:
1. **The trigger is late.** Make the change happen by 8 s, or turn the wait itself into the hook (a
   counter that runs while nothing happens).
2. **The counter dies.** Keep a number moving until the end card, and swap in a second counter when
   the first one finishes (10 Strike: countdown, then event clock, then flashes per second).
3. **No one to follow.** One hero in one strong colour, in every shot (a yellow raincoat on a grey
   hill).
4. **The middle repeats.** Every beat needs a new fact and a visible change.
5. **Type too small.** Keep to the phone sizes in [episode.md](episode.md).
6. **Captions drift off the picture or the counter.** Time each caption to its value and its shot:
   a caption never names a number the counter has not reached.
7. **No question at the end.** End on a question people can answer from their own life, or a hidden
   detail that sends them back ("Did you spot the champagne?").
8. **The ending is bolted on.** The closing fact grows out of the story. Keep the coda short.
9. **Numbers without a translation.** Turn every unit into something known ("five times hotter than
   the Sun's surface").
10. **Maths that doesn't check.** Recompute every on-screen figure.
11. **Morphs and teleports.** A change of place is a cut or a visible move.
12. **A video model asked for rule-following motion.** Traffic, queues, rankings and exact growth are
    built, not generated.
13. **Re-spawns.** An object that left comes back because a later keyframe still holds it.
14. **Shallow analysis.** A remake that copies the surface and not the concept plays empty. Fill
    [read-the-reference.md](read-the-reference.md) for every second first.

Items 11 to 14, with the films they happened in, are in [logic-gate.md](logic-gate.md).

## Rhythm to copy

- Length: start a remake at 30 s (the Content Engine films are 30 s each) and grow it once the
  format works for you.
- Beats: one every 2.5 to 6 s; a 30 s film runs 8 to 10 beats. Caption: 4 to 12 words. The counter
  changes every beat.
- Cuts: as few as the story allows. One world, one camera grammar.
