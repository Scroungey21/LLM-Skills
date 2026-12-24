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
- **The game on the right** (`GAME` in the config): every event it plays is heard through the mixer, so a slider is judged while playing.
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
5. Press a loop, move a slider, play the game panel and save the mix once yourself before you hand it over. Say that you have not heard it.
6. Give the owner a one-click launcher for step 3 (a `.bat` or `.command` file in the project).

## 3. The game beside the mixer
The game runs as a web build in a frame and **tells** the page which sound it wants instead of playing it. Add a build flag for this (Godot: an export preset with the custom feature `soundlab`; web games: `?soundlab` in the address).

Messages, sent with `parent.postMessage(message, location.origin)`:
- once, at start: `{soundlab: "table", rows}`: event name → row
- for every sound: `{soundlab: "event", event, step, strength}`: `step` rises along a run, `strength` is 0 to 1

A row says how that event plays. The game's own player must follow the same rules:

| Key | Meaning |
|---|---|
| `mix` | the layer it plays: the card's name for its `sound` layer, else `card_layer` (`soil_body`) |
| `gap` | least milliseconds between two, unless the new one is stronger |
| `most` | most voices at once |
| `every: [a, b]` | only every a to b calls |
| `tail`, `tail_chance` | another event that follows |
| `delay: [a, b]` | seconds before it starts |
| `semitones`, `step`, `spread` | fixed pitch, rise for each `step`, random spread |
| `climbs: true` | the board's "pitch climbs" box decides the rise |
| `softer`, `by_strength` | random dB down; quieter when weaker |
| `bed: true` | a loop that lasts while the event keeps coming |

Godot bridge, inside the sound player:

```gdscript
var _is_in_lab := OS.has_feature("soundlab")

func _ready() -> void:
	if _is_in_lab:
		_tell_board({soundlab = "table", rows = ROWS})

func _on_sound(event: StringName, step: int, strength: float) -> void:
	if _is_in_lab and ROWS[event].has("mix"):
		_tell_board({soundlab = "event", event = event, step = step, strength = strength})
		return
	# ...the game's own playing

func _tell_board(message: Dictionary) -> void:
	JavaScriptBridge.eval("parent.postMessage(%s, location.origin)" % JSON.stringify(message))
```

Web games send the same two messages from their sound function. Unity WebGL sends them through a `.jslib` plugin. Unreal has no web build: hand over the mixer alone, and listen in the engine after each apply.

The frame's storage is the browser's: the lab build must not reach live services, ads or a real account.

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
