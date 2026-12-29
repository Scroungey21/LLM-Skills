# The sound lab: the owner chooses and tunes by ear, while the game plays

Every game with sound gets one, from its first playable slice. It is the mix board and, beside it, the game itself.
`audio.md` still rules the sources and the licences. An agent cannot hear, so the choice belongs to the owner.

**The rule of full control.** The mixer gives the developer full, separate control over every audio number and
switch of the game, including the ones that only this game has. Each sound, each system and each rule is tunable on
its own. A number that the code keeps to itself is a fault: give it a row (section 4).

## Contents
1. What it does
2. Build it
3. The game beside the mixer
4. The whole game's sound: surroundings, balance, effects
5. How each take is engineered
6. After the owner picks
7. The owner's own files

## 1. What it does
One HTML page with every take inside it, so the mixer opens from disk on a PC or a phone and loads nothing.

**Cards**, one for each material, event and loop:

| Card | For | Its own controls |
|---|---|---|
| `action` | a repeated action on one material: body, crumbs, break | loops as a player does it, and a tour |
| `shot`, `single` | layers heard together, or one sound now and then | |
| `tool` | what is heard with every material | |
| `bed` | a seamless ambience loop | |
| `moving` | engine revs, wind or tyres with speed | a speed slider to listen, pitch and volume at rest and at full |
| `music` | a track that goes round (stereo) | how far it goes down under a voice |
| `voice` | spoken lines, one layer each | |

**Each layer:**
- At least **4 different recordings**, up to 8 takes of each, so that repeats do not tire.
- Any recording (suggested ones first), a volume, "off", and a **20-band equaliser** from 31 Hz to 18 kHz, ±12 dB.
- **Takes**: hear each one alone, drop the bad ones, add the takes of another recording.
- **Shape**: pitch (±12 semitones), cut at the start and the end, fade in and out, delay.
- **Pick**: the first option only stands in until the owner presses it. The header counts what is left.
- **Send to…**: copy a layer's sound to any other layer, or swap two.

**Sides:** every choice is marked *recording*, *HQ coded* or your own file. **Unpicked layers** in the header puts all of them on CC0 only, HQ coded only, CC0 first or HQ coded first. It never changes a picked layer, says how many layers have nothing on the wanted side, and Undo takes it back. Give each layer candidates from both sides when the answer was a mix.

**The whole mix:** add a layer to any card, undo and redo, two versions (A and B) to compare, add own files (MP3,
OGG, WAV, M4A, FLAC), "Save as file" and "Open a mix file". A recording that clips, has no source and licence, has a
noisy background or gives too few takes says so on the card. The page has no limiter: it sounds as the files will,
and a meter shows the peak.

**The game on the right** (`GAME` in the config): the real game, playing its own sounds. Every change on the board
goes into it at once, with a "New game" button and test buttons, so a sound is judged exactly as players will hear
it. **The whole game** (section 4): every setting the game lists, in groups, with a search box.

## 2. Build it
1. Copy `assets/templates/recordings.py` into the project and replace the example rows: each recording with its author, page and licence, then the cards and their choices (the helpers `action`, `single`, `shot`, `moving`, `music`, `voice`). Add what the game plays now as one of the choices, so that the owner can compare.
2. Take `TIMING` and `SPEEDS` from the game code, not from a guess.
3. Build and open. It needs ffmpeg, `numpy`, `scipy` and `soundfile`, plus `pillow` for the pictures.

```
python scripts/make_mix_board.py recordings.py --out sound_mix_board.html --sheet sound_takes
python scripts/sound_lab.py sound_mix_board.html --game build/soundlab
```

`GAME` in the config is the build's page (`build/soundlab/index.html`); `--game` of `sound_lab.py` is its folder.

4. Fix every `WARNING:` line you can (fewer than four choices, fewer than three takes, clipping, no licence, noise), then check the pictures in `sound_takes/`: a silent, cut-off, doubled or spoken take shows in its wave and spectrogram.
5. Press a loop, move a slider, play the game panel and save the mix once yourself before you hand it over. Check in the game's frame that a changed layer is the one that plays (section 3), and that each group of settings changes what the game does. Say that you have not heard it.
6. Give the owner a one-click launcher for step 3 (a `.bat` or `.command` file in the project).

## 3. The game beside the mixer
The game runs as a web build in a frame and **plays its own sounds**. The page renders each changed layer as
`apply_mix.py` would write it and sends it into the running game. Do not let the page play the game's sounds for it:
the owner would judge the browser's mix, not the game's, and could not hear an engine fault such as lossy import.
The lab is a build of its own: it must not reach live services, ads or a real account.

**The player is written already.** Copy it, fill its rows, and call it from the game. Do not write your own from a
snippet.

| Engine | Copy | Lab build |
|---|---|---|
| Godot | `assets/templates/sound_player.gd`, `sound_space.gd`, `events.gd` (signal `sound`); `sound_lab.gd` for the lab | web export with the custom feature `soundlab`; where the game starts: `if OS.has_feature("soundlab"):` add `sound_lab.gd`, its `player` set. Needs the web export templates |
| Unity | `assets/templates/unity/`: `SoundPlayer.cs`, `SoundImport.cs` (into `Editor/`), and for the lab `SoundLab.cs` and `SoundLab.jslib` (into `Plugins/`) | WebGL with the scripting define `SOUNDLAB` and compression format Disabled. It adds itself. It lists no settings: rooms and reverb are Unity's own |
| Web game | the messages below, from its sound module | `?soundlab` in the address |
| Unreal | `assets/templates/unreal/import_sounds.py` (not yet run in an engine: say so) | no web build: hand over the mixer alone, listen in the engine after each apply |
| Minecraft | nothing: `apply_mix.py --minecraft MODID` writes the files and `sounds.json` | no web build. Add the subtitles it names to the language file |

**Rows** (`ROWS` in Godot, `Rows` in Unity) say how each event plays:

| Key | Meaning |
|---|---|
| `mix` or `card` | one layer (the card's name for its `sound` layer, else `card_layer`), or every layer of a card |
| `moving: true` | the card's loops follow `moving(card, 0..1)`; call it as the speed changes |
| `bed: true` | a loop that lasts while the event keeps coming |
| `gap` | least milliseconds between two, unless the new one is stronger |
| `most`, `always` | most voices at once; may take over a busy voice |
| `every: [a, b]` | only every a to b calls |
| `tail`, `tail_chance` | another event that follows |
| `delay: [a, b]` | seconds before it starts |
| `semitones`, `step`, `spread` | fixed pitch, rise for each `step`, random spread |
| `softer`, `by_strength` | random dB down; quieter when weaker |

A card of kind `music` goes round from its first `play` until `stop`, and a `voice` line turns it down by itself.

**The messages**, for a web game or another engine. Game to page, `parent.postMessage(message, location.origin)`,
once at start: `{soundlab: "table", rows, actions, schema}`. `rows` is event name → row. `actions` are the test
buttons, each `{label, ask, ...}`. `schema` is every setting (section 4):
`[{title, rows: [[key, label, least, most, step, default]]}]`. Later, when the kind of place changes:
`{soundlab: "here", type, family}`.

Page to game, a JSON string (check the origin):

| Message | The game does |
|---|---|
| `{ask: "layers", mix, layers: [{takes: [base64], db, loud, loops, channels, delay}]}` | swaps in this layer's takes (16-bit 44.1 kHz) and level, its added layers after it |
| `{ask: "level", mix, layers: [{db, loud, loops, channels, delay}]}` | the same takes, only louder, softer or later |
| `{ask: "card", mix, pitch, gain, duck}` | a moving card's pitch and volume at rest and full, or how far music goes down |
| `{ask: "speed", mix, value}` | moves a moving card, 0 to 1 |
| `{ask: "settings", values}` | takes all the changed settings at once |
| `{ask: "climb", on}` | pitch rises along a run, or not |
| `{ask: "play", event}` | fires the event through its own sound path (a bed: the page repeats the call) |
| `{ask: "new"}` | starts the game over |
| one of `actions` | the shortcut: give money, lay a material under the player, open a level |

Test it once in the frame: change a layer to a sound of a clearly different length, fire the event, and read the
length of the buffer the game plays (wrap `AudioBufferSourceNode.prototype.start` in the frame).

**Godot import:** WAV files import as Quite OK Audio by default, which adds hiss that a phone speaker makes plain.
Set `compress/mode=0` on every game sound, and `[importer_defaults] wav={"compress/mode": 0}` in `project.godot`.
Import once, then check that every file has its `.import`: the first pass on a fresh machine can do nothing.

## 4. The whole game's sound: surroundings, balance, effects
Copy `assets/templates/sound_space.gd` (Godot; other engines follow the same list). The board shows whatever
`schema()` lists, so a new setting needs no change to the page.

| Part | What the developer controls |
|---|---|
| Effects over everything | a 21-band equaliser, filters, distortion, chorus, phaser, delay, reverb, stereo, compressor, limiter, volume |
| Loudness balancer | turns loud sounds down towards the game's usual loudness; raising quiet ones starts at 0, so a tuned mix stays |
| Surroundings | the kind of place (open, tunnel, cave, cavern, room, water) sets reverb and echo; what the walls are made of and how deep it is change them |
| Walls and distance | rock between muffles and turns down; far sounds turn down |
| Each sound | how much it takes the surroundings, its level, the balancer, and every play rule of its row |
| This game only | `GAME_SETTINGS`: every other audio number the game has |

Each of the three systems has its own off switch. `sound_player.gd` is wired to it already; give it the place:

```gdscript
player.space.listener = func() -> Vector2: return hero.position
player.space.ray = _look          # (from, way, reach) -> {distance, family, sky}
player.play(&"rock_break", 0, 1.0, rock.position)   # with a spot, so that the walls can muffle it
```

- Give every sound that happens away from the listener its `spot`, or the walls cannot muffle it.
- `ray` works on a tile grid or with physics raycasts, in 2D or 3D. Return `sky` true when a ray leaves into the open.
- Godot web builds play sounds as samples by default, which skips every bus effect. Set
  `audio/general/default_playback_type.web=0` and check the frame rate on a weak device.
- `ROWS` and each row must be writable (`duplicate()` a const), because the settings write into them.
- Menu sounds take no surroundings (`SCREEN_SOUNDS`).
- **Test it without ears:** play one sound in a tunnel, a cave and a cavern, record the `Game` bus with an
  `AudioEffectCapture`, and compare the level over time. The tail must grow with the space, and stop with the
  switch off.

## 5. How each take is engineered
The scripts never generate a sound. Recordings, and code-made files where the owner chose code or a mix (`audio.md` section 1), are cut and levelled the same way.

| Step | Value |
|---|---|
| Format | mono, 44.1 kHz; music stays stereo |
| Rumble | high-pass at 35 Hz, or `highpass=` for one source |
| Hiss | `clean=True`: at most 12 dB off what does not rise above the noise. Only for recordings with silence between sounds |
| Cut | each hit from just before it rises until it dies away. `spans` leave out spoken slates and tape beeps in old library files |
| Edges | 2 ms in, 40 ms out, or `fade=` |
| Level | K-weighted: the loudest 100 ms of a hit at -19.5 dB, of a spoken line (400 ms) at -19, a whole loop at -26, a whole music track at -22. No sample above -1.5 dB |

A mix that was tuned before these levels keeps its old measure, so that it does not change under the owner.

## 6. After the owner picks
1. The saved file is the specification. Bake it:

```
python scripts/apply_mix.py recordings.py my_sound_mix.json --out game/audio/mix
python scripts/apply_mix.py recordings.py my_sound_mix.json --out Assets/Resources/Audio/Mix --unity
python scripts/apply_mix.py recordings.py my_sound_mix.json --out src/main/resources --minecraft modid
```

It writes the game's files with the board's chain in the same order (take, cut, pitch, fades, equaliser, layer volume, master), `mix_table.json` (each layer's files and levels, the cards, added layers in `extras`), `current_mix.json` (so the next board opens on this mix) and `own/`.

2. The player loads the table. Each file plays at `loud - recorded` dB.
3. It prints `NOT PICKED by the owner`: put that list in the handover. The sound is not finished while it has entries.
4. Rebuild the board, run the tests, and check the peaks on the game's master bus.
5. **Never change a value the owner tuned** unless they ask. A new recording starts flat.
6. Log the choice in `DECISIONS.md`, add the `CREDITS.md` rows, and ask the owner to listen once on the target device's own speaker.

## 7. The owner's own files
The owner may add anything they hold. Before release, every one that the game uses needs a source and a licence in `CREDITS.md`; the board has a field for it. Say so once, plainly, when a file has none. A browser that cannot store files keeps an added one only until the page closes, and says so: "Save as file" holds it.
