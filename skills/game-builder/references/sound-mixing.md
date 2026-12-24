# The sound lab: the owner chooses and tunes by ear, while the game plays

Every game with sound gets one, from its first playable slice. It is the mix board and, beside it, the game itself.
`audio.md` still rules the sources and the licences. An agent cannot hear, so the choice belongs to the owner.

## Contents
1. What it does
2. Build it
3. The game beside the mixer
4. How each take is engineered
5. After the owner picks
6. The owner's own files

## 1. What it does
One HTML page with every take inside it, so the mixer opens from disk on a PC or a phone and loads nothing.
- One card for each material and event. Each layer of a sound (hit, crumbs, the piece that breaks) is chosen and shaped on its own.
- At least **4 different recordings** for each layer, up to 8 takes of each, so that repeats do not tire.
- For each layer: any recording (suggested ones first), a volume, "off", and a **20-band equaliser** from 31 Hz to 18 kHz, -12 to +12 dB.
- **Send to…**: copy a layer's sound to any other layer, or swap two.
- **Add a layer** to any card: heard with each swing, the crumbs or a break, with a delay of up to 500 ms.
- **Own files** (MP3, OGG, WAV, M4A, FLAC) join every list, cut into takes in the page.
- Loops that behave like the game, and a tour through the materials.
- **The game on the right** (`GAME` in the config): the real game, playing its own sounds. Every change on the board goes into it at once, with a "New game" button and test buttons, so a sound is judged exactly as players will hear it.
- "Save as file" keeps the whole mix, own files included. "Open a mix file" brings it back.

## 2. Build it
1. Copy `assets/templates/recordings.py` into the project and replace the example rows: each recording with its author, page and licence, then the cards and their choices. Add what the game plays now as one of the choices, so that the owner can compare.
2. Take `TIMING` and `SPEEDS` from the game code, not from a guess.
3. Build and open. It needs ffmpeg, `numpy`, `scipy` and `soundfile`, plus `pillow` for the pictures.

```
python scripts/make_mix_board.py recordings.py --out sound_mix_board.html --sheet sound_takes
python scripts/sound_lab.py sound_mix_board.html --game build/soundlab
```

4. Read the `WARNING:` lines (a layer with fewer than four choices), then the pictures in `sound_takes/`: a silent, cut-off, doubled or spoken take shows in its wave and spectrogram.
5. Press a loop, move a slider, play the game panel and save the mix once yourself before you hand it over. Check in the game's frame that a changed layer is the one that plays (section 3). Say that you have not heard it.
6. Give the owner a one-click launcher for step 3 (a `.bat` or `.command` file in the project).

## 3. The game beside the mixer
The game runs as a web build in a frame and **plays its own sounds**. The page renders each changed layer as
`apply_mix.py` would write it and sends it into the running game. Do not let the page play the game's sounds for it:
the owner would judge the browser's mix, not the game's, and could not hear an engine fault such as lossy import.
Add a build flag (Godot: an export preset with the custom feature `soundlab`; web games: `?soundlab` in the address).

Game to page, `parent.postMessage(message, location.origin)`, once at start:
`{soundlab: "table", rows, actions}`. `rows` is event name → row. `actions` are the test buttons, each
`{label, ask, ...}`.

Page to game, a JSON string (check the origin):

| Message | The game does |
|---|---|
| `{ask: "layers", mix, layers: [{takes: [base64], db, loops, delay}]}` | swaps in this layer's takes (16-bit mono 44.1 kHz) and level, its added layers after it |
| `{ask: "climb", on}` | pitch rises along a run, or not |
| `{ask: "play", event}` | fires the event through its own sound path (a bed: the page repeats the call) |
| `{ask: "new"}` | starts the game over |
| one of `actions` | the shortcut: give money, lay a material under the player, open a level |

A row says how that event plays. Keep these rules in the game's sound player:

| Key | Meaning |
|---|---|
| `mix` | the layer it plays: the card's name for its `sound` layer, else `card_layer` (`soil_body`) |
| `gap` | least milliseconds between two, unless the new one is stronger |
| `most` | most voices at once |
| `every: [a, b]` | only every a to b calls |
| `tail`, `tail_chance` | another event that follows |
| `delay: [a, b]` | seconds before it starts |
| `semitones`, `step`, `spread` | fixed pitch, rise for each `step`, random spread |
| `softer`, `by_strength` | random dB down; quieter when weaker |
| `bed: true` | a loop that lasts while the event keeps coming |

Godot: copy `assets/templates/sound_lab.gd`, fill `ACTIONS` and `press()`, add the node only in the lab build. The
sound player needs `ROWS`, `climbs` and this:

```gdscript
# The sound lab's mix in place of the built one, for every event that plays `mix`.
func replace(mix: StringName, layers: Array) -> void:
	for event: StringName in ROWS:
		if ROWS[event].get("mix") != mix:
			continue
		takes[event] = layers[0].takes
		ROWS[event].loud = layers[0].loud        # keep the table in a var, or a copy of it, so it can change
		ROWS[event].recorded = layers[0].recorded
		extras[event] = layers.slice(1)
		if ROWS[event].get("bed", false):
			make_bed(event)                      # free the old looped player and start one with takes[event]
```

Web games use the same messages from their sound module. Unity WebGL passes them through a `.jslib` plugin. Unreal
has no web build: hand over the mixer alone, and listen in the engine after each apply.

The frame's storage is the browser's: the lab build must not reach live services, ads or a real account.

Test it once in the frame: change a layer to a sound of a clearly different length, fire the event, and read the
length of the buffer the game plays (wrap `AudioBufferSourceNode.prototype.start` in the frame).

**Godot import:** WAV files import as Quite OK Audio by default, which adds hiss that a phone speaker makes plain.
Set `compress/mode=0` on every game sound, and `[importer_defaults] wav={"compress/mode": 0}` in `project.godot`.
## 4. How each take is engineered
Recordings only. The scripts never generate a sound.
| Step | Value |
|---|---|
| Format | mono, 44.1 kHz |
| Rumble | high-pass at 35 Hz, or `highpass=` for one source |
| Hiss | `clean=True`: at most 12 dB off what does not rise above the noise. Only for recordings with silence between sounds |
| Cut | each hit from just before it rises until it dies away. `spans` leave out spoken slates and tape beeps in old library files |
| Edges | 2 ms in, 40 ms out, or `fade=` |
| Level | the loudest 30 ms of a hit at -17 dB, a looped bed at -26 dB, no sample above -1.5 dB |

## 5. After the owner picks
1. The saved file is the specification. Bake it:

```
python scripts/apply_mix.py recordings.py my_sound_mix.json --out game/audio/mix
```

It writes the game's files with the board's chain in the same order (take, equaliser, layer volume, master), `mix_table.json` (each layer's files and levels, added layers in `extras`), `current_mix.json` (so the next board opens on this mix) and `own/`.

2. Load the table in the game. A layer's extras play with it, each in its own voice. Play each file at `loud - recorded` dB.
3. Rebuild the board, run the tests, check the peaks: the page has a limiter and the game may not.
4. **Never change a value the owner tuned** unless they ask. A new recording starts flat.
5. Log the choice in `DECISIONS.md`, add the `CREDITS.md` rows, and ask the owner to listen once on the target device's own speaker.

## 6. The owner's own files
The owner may add anything they hold. Before release, every one that the game uses needs a source and a licence in `CREDITS.md`; the board has a field for it. Say so once, plainly, when a file has none.
