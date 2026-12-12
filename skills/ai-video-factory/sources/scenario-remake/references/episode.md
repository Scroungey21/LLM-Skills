# The episode file (build.py)

`scripts/build.py` reads one JSON file per video: the timeline, the text layer, and the clip and
audio paths (relative to the file). It draws every title, counter, caption and card in code, lays
them over the clips, mixes the sound and writes the MP4 plus a contact sheet.

```
python3 scripts/build.py <work>/episode.json --plan                 resolved timeline, renders nothing
python3 scripts/build.py <work>/episode.json --stills 1,8,20        text layer as PNGs at those seconds
python3 scripts/build.py <work>/episode.json --stills 1,8 --show-zone   the same, with the safe zone drawn
python3 scripts/build.py <work>/episode.json --preview              full-length text animatic over grey
python3 scripts/build.py <work>/episode.json                        the real build
  --out PATH   --scale 0.5 (stills)   --zone reels|none   --force (replace existing outputs)
```

Nothing is overwritten without `--force`. A full build stops on a missing clip or sound;
`--preview` skips missing sounds. Needs Python 3.9 or later, Pillow, ffmpeg and ffprobe.

## A short example

From film 10 Strike (the full file is [strike.episode.json](../examples/strike.episode.json)):

```json
{
  "size": [1080, 1920], "fps": 30,
  "look": {"accent": "#B9A6FF", "hud_role": "mono", "caption_style": "serif", "halo": 0.55},
  "footer": "Hypothetical · figures from NWS and NASA · timings illustrative",
  "clips": ["clips/s1.mp4", "clips/s2.mp4", "clips/s3.mp4", "clips/s4.mp4"],
  "music": "audio/music.mp3",
  "sfx": [{"file": "audio/sfx_strike.mp3", "at": 11.4, "gain_db": -2}],
  "beats": [
    {"start": 0, "dur": 2.5, "title": "*What if*\nlightning struck one metre from you?", "jump": {"big": "5"}},
    {"start": 2.5, "dur": 2.5, "caption": "Your hair stands up. The charge is *building*.",
     "hud": {"label": "Countdown", "to": 4, "fmt": "{v:.0f}", "curve": "step"}, "jump": {"big": "4"}},
    {"start": 11.5, "dur": 3.5, "caption": "The bolt. *About 28,000 °C*. Five times hotter than the Sun's surface.",
     "hud": {"label": "Event clock", "from": 1e-05, "to": 3e-05, "fmt": "T+{v:.5f} s", "curve": "exp", "tag": "slow motion"},
     "hud2": {"label": "Air temp", "from": 18, "to": 28000, "fmt": "{v:,.0f} °C", "over": 0.6},
     "flash": 0.35}
  ],
  "end": {"dur": 3, "title": "What if lightning struck one metre from you?", "sub": ["How close have you been?"]}
}
```

## Timeline

- **Beat length:** `dur`, or `start`/`end`, or none when the beat has `vo` (then it is the line's
  length plus a little air: `vo_offset`, default 0.15 s before, `vo_pad`, default 0.35 s after).
  `--plan` prints the resolved timeline: use it to size the shots.
- **Beats never overlap.** Each beat ends exactly where the next one starts; `build.py` warns when
  an explicit timing runs more than 0.001 s into the next beat, and clamps it.
- **`end`:** the closing black card (`kicker`, `title`, `sub`). The first `sub` line is the comment
  question, drawn large in the accent serif italic: write it as the question you want answered.
- **`footer`:** one small honesty line ("Hypothetical · figures are rough estimates"), hidden on
  the end card; `footer_until` hides it earlier.

## Text on a beat

- `title`: the hook, large serif. A `\n` forces a line break; `*word*` marks the accent word.
- `caption`: one sentence, `*word*` in the accent colour. `look.caption_style`: `serif`
  (what-if), `serif_italic`, `chip` (white on a dark pill), `words` (word by word with the key word
  on an accent box, for narrated explainers). A beat can override it with its own `caption_style`.
  `caption_delay` (default 0.15 s) delays it after the beat starts.
- `hud` (top-left) and `hud2` (top-right): `label`, `to`, `fmt`, and optionally `from` (defaults
  to the previous beat's `to` for the same slot), `curve` (`inout` default, `linear`, `in`, `out`,
  `exp` for doubling, `expout`, `step` to jump straight to the value), `over` (animate in the first
  n seconds only), `tag` (a small dim word after the label, like "slow motion"), `sub` (a line
  under the number), `rows` (a list of `{"label", "to", "fmt", "curve"}` drawn as a table under the
  number; each row's `from` defaults to the previous value for the same label), `status` (one small
  caps line under the rows), and `role`/`size` to override the look.
- `fmt` is a Python format on `v`, plus these tokens: `{mmss}` (countdowns), `{clock}`
  (HH:MM:SS), `{dhm}` (v in minutes as days, hours, minutes), `{num}` (sensible decimals), `{big}`
  (12.5 billion), `{len}` (m, cm, mm, µm, nm), `{mass}` (kg down to ag).
- `stage` ([i, n]), `chip` (a status label), `jump` (a big centred label for 1.6 s:
  `{"big": "+800 m", "small": "in one minute", "dur": 1.6}`).
- `card`: a centred fact card (`label`, `value`, `sub`, optional `y`), fading in `card_delay`
  (default 0.3 s) after the beat starts.
- A card or caption that is identical on consecutive beats stays up instead of blinking. A counter
  that continues into the next beat keeps counting without fading.
- `flash` (seconds): a white flash that fades after the beat starts; `flash_pre` ramps the white
  up before the cut.

## Timed overlays

`overlays` is a list of elements with their own `t0` and `t1` in seconds, outside the beat grid:
- text: `text`, `x`, `y` (fractions of the frame), `align`, `valign`, `role` (`serif`, `sans`,
  `mono`), `size`, `color`, `upper`, `tracking`, `max_w`, `box` (an outline: `color`, `width`,
  `pad`), and `count` (a counter: `{n}` in the text is replaced by a value that runs from `from`
  to `to` over `over` seconds, with `fmt` and `curve` as in `hud`);
- shapes: `fill` (a full-frame colour), `grad` ([y0, y1, a0, a1], a vertical ramp), `smudge`
  ([x, y, rx, ry, a], a soft dark cloud behind text), `rect` ([x0, y0, x1, y1]), `line`;
- `stamp`: a rotated label box (`label`, `text`, `color`, `fill`; `rotate` on the overlay);
- timing and look: `fade`, `fin`, `fout`, `alpha`, `pop` (scale in from, say, 1.15), `under`
  (drawn under the beat text).

Two text overlays in the same place must not overlap in time: end one where the next starts, with
`fade` 0 between them. `build.py` warns when they do. Never cross-fade two strings.

## Clips and sound

- `clips`: played in order and scaled to fill the frame. Each is a path, or
  `{"file", "in", "out", "speed", "reverse"}`. A still (PNG or JPG) takes `dur`: point `clips` at
  the keyframes for a still animatic. If the footage is shorter than the timeline, the last frame
  holds (with a warning).
- `blur_cuts`: a list of seconds where the background blurs briefly across a cut (`blur_window`,
  `blur_sigma`).
- `music`: one bed for the whole video, faded over the last 1.5 s, ducked under the voice.
  `music_gain_db` (default -3 dB with voice, 0 without).
- `vo` on a beat (one line per beat), or `voice_track` for one continuous take from 0 s.
  `vo_gain_db`.
- `sfx`: a list of `{"file", "at", "gain_db"}` (default -6 dB).
- The mix is normalised to -14 LUFS.

## Look

`look` keys and their defaults are at the top of `build.py`. Sizes are pixels on a 1920-tall
frame and positions are fractions of the frame; both scale with the real size.

- The default positions keep each element inside the Reels text safe zone: HUD at `hud_y` 0.175,
  title at 0.17, captions at 0.56, card at 0.32, footer at 0.635 (left-aligned under the caption
  band, rising when it wraps so its last line stays in the zone; `footer_align` takes `left`,
  `center` or `right`). Move them and `build.py` names any
  element that leaves the zone. `--zone none` turns the check off for other platforms.
- `halo` (0 to 1): a soft dark smudge behind captions and a dark panel behind the HUD and card. Use
  0.5 to 0.6 whenever the footage is bright (sky, snow, glowing crystals). Stills render over grey,
  so judge readability on the real build.
- Phone sizes: keep captions at 44 px or more, HUD rows and card sub-lines at 28 px or more, and
  labels at 26 px or more. The defaults already do; never go below them.
- `fonts`: your own font files per role (`serif`, `serif_italic`, `serif_bold`, `mono`, `sans`).
  Otherwise `build.py` looks for system fonts on macOS, Linux and Windows.
