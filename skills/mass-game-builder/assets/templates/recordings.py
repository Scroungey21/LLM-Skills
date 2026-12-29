# recordings.py - What can be heard on the sound mix board, and which recording each choice comes from.
# WHAT:      SOURCES: name -> (label on the board, where it is from and its licence, files, how to cut them).
#            LAYOUT: the cards of the board: every sound of the game, its layers and the choices of each.
# TALKS TO:  scripts/make_mix_board.py reads it. File paths are relative to the folder this file is in.
# EDIT HERE: copy this file into the project, replace every example file with real recordings, then run
#            python make_mix_board.py recordings.py --out sound_mix_board.html --sheet sound_takes
#
# How to cut (the last argument of field):
#   mode="hits"   (default) every separate sound in the file is a take
#   mode="slices" equal pieces of a sound that does not stop (pouring, sliding)
#   mode="whole"  one take for each span        mode="bed"    one seamless loop (water, wind, an engine)
#   mode="track"  music: the whole file, stereo  mode="line"  a spoken line: the whole span, levelled as speech
#   spans=[(2.0, 14.5)] seconds to use, so that spoken slates and beeps stay out     long=0.45 longest take
#   apart=0.12 least gap between two hits       clean=True takes hiss out (needs silence between sounds)
#   highpass=35 rumble cut in Hz                takes=8 most takes   fade=(in, out) seconds
#
# Which card for which sound (give each only the ones the game has):
#   action  a repeated action on one material: digging, mining, chopping. Loops as a player does it.
#   single  one sound on its own, now and then: a button, a pickup, a bird.
#   shot    several layers heard together: a crash (metal + glass), a gun (bang + tail).
#   moving  loops that follow a value from 0 to 1: an engine with revs, wind or tyres with speed.
#   music   a track that goes round, turned down while a voice speaks.
#   voice   spoken lines, one layer each.

TITLE = "My game"

SOURCES = {}


def field(name, label, about, file, **how):
    SOURCES[name] = (label, about, [file] if isinstance(file, str) else list(file), how)


def coded(name, label, about, file, **how):
    """A sound made with HQ coded SFX (the render's files): the board marks it HQ coded, not recording."""
    field(name, label, about, file, coded=True, **how)


def layer(identity, title, role, volume, *options):
    """role: hit (every action), tail (now and then), break (when a piece comes free). The first option is what the
    game plays until the owner picks: the board shows it as not picked."""
    return {"id": identity, "title": title, "role": role, "volume": volume, "options": list(options),
            "choice": options[0] if options else ""}


def layers_of(parts, volume=74):
    """parts: layer id -> list of source names, each a layer of the card."""
    return [layer(part, part.replace("_", " ").capitalize(), "hit", volume, *options) for part, options in parts.items()]


def action(identity, title, **parts):
    """A repeated action on one material. parts: layer id -> list of source names; body, crumbs and break are the
    usual three, any other id is heard with each action."""
    roles = {"body": ("Material", "hit", 80), "crumbs": ("Crumbs", "tail", 66), "break": ("Break", "break", 82)}
    return {"id": identity, "title": title, "kind": "action",
            "layers": [layer(part, *roles.get(part, (part.capitalize(), "hit", 74)), *options)
                       for part, options in parts.items()]}


def single(identity, title, every, options, kind="shot", volume=74):
    """A sound of its own, looped every `every` = [shortest, longest] seconds. kind="bed" for a seamless loop."""
    return {"id": identity, "title": title, "kind": kind, "every": every,
            "layers": [layer("sound", "Sound", "hit", volume, *options)]}


def shot(identity, title, every, **parts):
    """Several layers heard together."""
    return {"id": identity, "title": title, "kind": "shot", "every": every, "layers": layers_of(parts)}


def moving(identity, title, at=None, pitch=(-4, 7), gain=(-10, 0), **parts):
    """Loops that follow a value from 0 (at rest) to 1 (full): pitch in semitones and volume in dB run between the
    two numbers, and at = {layer id: (from, to)} says where along the way each layer is heard."""
    layers = layers_of(parts, 72)
    for one in layers:
        one["at"] = list((at or {}).get(one["id"], (0, 1)))
    return {"id": identity, "title": title, "kind": "moving", "pitch": list(pitch), "gain": list(gain), "layers": layers}


def music(identity, title, options, volume=68, duck=8):
    """A track that goes round. duck = dB it is turned down while a voice line plays."""
    return {"id": identity, "title": title, "kind": "music", "duck": duck,
            "layers": [layer("sound", "Track", "hit", volume, *options)]}


def voice(identity, title, volume=80, **lines):
    """Spoken lines: line id -> list of source names (mode="line"), the takes of one recording being its retakes."""
    return {"id": identity, "title": title, "kind": "voice", "layers": layers_of(lines, volume)}


# Example rows. Give the owner at least four recordings for every layer, each with at least three takes.
for number in range(1, 5):
    field(f"tool_{number}", f"Tool hit {number}", "author, title, page, CC0", f"sound_src/tool_{number}.wav",
          long=0.3, clean=True)
    field(f"soil_{number}", f"Soil {number}", "author, title, page, CC0", f"sound_src/soil_{number}.wav", long=0.4)
    field(f"crumbs_{number}", f"Crumbs {number}", "author, title, page, CC0", f"sound_src/crumbs_{number}.wav",
          mode="slices", long=0.3)
    field(f"water_{number}", f"Water {number}", "author, title, page, CC0", f"sound_src/water_{number}.wav",
          mode="bed", highpass=40)

LAYOUT = [
    {"title": "The tool: tuned once, heard with every material", "sounds": [
        {"id": "tool", "title": "Tool", "kind": "tool",
         "layers": [layer("sound", "Tool", "hit", 80, "tool_1", "tool_2", "tool_3", "tool_4")]},
    ]},
    {"title": "Materials", "sounds": [
        action("soil", "Soil", body=["soil_1", "soil_2", "soil_3", "soil_4"],
               crumbs=["crumbs_1", "crumbs_2", "crumbs_3", "crumbs_4"]),
    ]},
    {"title": "The world", "sounds": [
        single("water", "Running water", [1, 1], ["water_1", "water_2", "water_3", "water_4"], kind="bed", volume=66),
    ]},
    # A driving game would have instead, for example:
    #   moving("engine", "Engine", at={"idle": (0, 0.45), "high": (0.35, 1)}, idle=["idle_1", ...], high=["high_1", ...])
    #   music("theme", "Theme", ["theme_1", "theme_2", "theme_3", "theme_4"])
    #   voice("guide", "The guide", start=["start_line"], crash=["crash_line"])
]

# To start a layer from the owner's own tuning, save their mix from the board and bake it with apply_mix.py: the
# next board opens on it (current_mix.json).

REWARDS = {}                          # material id -> sound id heard when a piece of it comes free in the tour
SPEEDS = [["Normal", 1.0]]            # [name, factor on the time between actions]: the tools or speeds in the game
TIMING = {"hold": 0.15, "tap": 0.07}  # seconds between actions while held and while tapping, taken from the code
GAME = None    # web build shown beside the mixer, relative to the page, for example "build/soundlab/index.html"
WIDE = False   # True for a landscape game
