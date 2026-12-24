# The sound mix board: the owner chooses and tunes by ear

Read this when the user wants to choose, compare or tune sounds, or calls them artificial, flat or wrong after a swap.
`audio.md` still rules the sources and the licences. An agent cannot hear, so the choice belongs to the owner.

## Contents
1. When to build one
2. What the board does
3. Build it
4. How each take is engineered
5. After the owner picks

## 1. When to build one
- Build it after a second "still not right", or at once when the user asks to mix or pick sounds themselves. Swapping files blind costs both of you a round each time.
- Stock effect packs can sound artificial however they are layered. Look for field recordings of the real action (a shovel in soil, a chisel on rock, pottery breaking) and cut takes from them.

## 2. What the board does
The bundled page (`assets/templates/mix_board.html`) is one HTML file with every take inside it, so it opens from disk on a PC or a phone and loads nothing.
- One card for each material and event. Each layer of a sound (hit, crumbs, the piece that breaks) is chosen and shaped on its own.
- At least **4 different recordings** for each layer, up to 8 takes of each, so that repeats do not tire.
- For each layer: the recording (it plays when chosen), a volume, "off", and a **20-band equaliser** from 31 Hz to 18 kHz, -12 to +12 dB.
- Loops that behave like the game: held, tapped, with pauses, others working beside the player, and a tour through the materials.
- A sound that all materials share, such as the tool in the hand, has one card and is tuned once.
- Choices are saved in the browser and survive a rebuild of the board. "Copy my mix" and "Save as file" give them back as text.

## 3. Build it
1. Copy `assets/templates/recordings.py` into the project and replace the example rows: each recording with its author, page and licence, then the cards and their choices. Add what the game plays now as one of the choices, so that the owner can compare.
2. Take the loop timing (`TIMING`, `SPEEDS`) from the game code, not from a guess.
3. Run it. It needs ffmpeg, `numpy`, `scipy` and `soundfile`, plus `pillow` for the pictures.

```
python scripts/make_mix_board.py recordings.py --out sound_mix_board.html --sheet sound_takes
```

4. Read the `WARNING:` lines (a layer with fewer than four choices), then the pictures in `sound_takes/`: a silent, cut-off, doubled or spoken take shows in its wave and spectrogram.
5. Open the page, press a loop, move a slider and copy the mix once yourself before you hand it over. Say that you have not heard it.

## 4. How each take is engineered
Real recordings only. The script never generates a sound.
| Step | Value |
|---|---|
| Format | mono, 44.1 kHz |
| Rumble | high-pass at 35 Hz, or `highpass=` for one source |
| Hiss | `clean=True`: at most 12 dB off what does not rise above the noise. Only for recordings with silence between sounds |
| Cut | each hit from just before it rises until it dies away. `spans` leave out spoken slates and tape beeps in old library files |
| Edges | 2 ms in, 40 ms out, or `fade=` |
| Level | the loudest 30 ms of a hit at -17 dB, a looped bed at -26 dB, no sample above -1.5 dB |

## 5. After the owner picks
- The copied text is the specification. Put each chosen `choice`, `volume` and `eq` back into `recordings.py`, so that a rebuilt board or another browser starts from them.
- Bake the game files with the same chain in the same order: take, equaliser (20 peaking biquads in series, Audio EQ Cookbook, Q 2.9, at `eq_hz` with `eq_db`), layer volume, master volume. Then check the peaks: the page has a limiter and the game may not.
- Keep the layers as the board played them: separate players at run time, or a mix made before.
- Never change a value the owner tuned unless they ask. A new recording starts flat.
- Log the choice in `DECISIONS.md`, add the `CREDITS.md` rows, and ask the owner to listen once on the target device's own speaker.
