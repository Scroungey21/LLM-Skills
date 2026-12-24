# recordings.py - What can be heard on the sound mix board, and which recording each choice comes from.
# WHAT:      SOURCES: name -> (label on the board, where it is from and its licence, files, how to cut them).
#            LAYOUT: the cards of the board: every material and event, its layers and the choices of each.
# TALKS TO:  scripts/make_mix_board.py reads it. File paths are relative to the folder this file is in.
# EDIT HERE: copy this file into the project, replace every example file with real recordings, then run
#            python make_mix_board.py recordings.py --out sound_mix_board.html --sheet sound_takes
#
# How to cut (the last argument of field):
#   mode="hits"   (default) every separate sound in the file is a take
#   mode="slices" equal pieces of a sound that does not stop (pouring, sliding)
#   mode="whole"  one take for each span        mode="bed"  one seamless loop (water, wind)
#   spans=[(2.0, 14.5)] seconds to use, so that spoken slates and beeps stay out     long=0.45 longest take
#   apart=0.12 least gap between two hits       clean=True takes hiss out (needs silence between sounds)
#   highpass=35 rumble cut in Hz                takes=8 most takes   fade=(in, out) seconds

TITLE = "My game"

SOURCES = {}


def field(name, label, about, file, **how):
    SOURCES[name] = (label, about, [file], how)


def layer(identity, title, role, volume, *options):
    """role: hit (every action), tail (now and then), break (when a piece comes free)."""
    return {"id": identity, "title": title, "role": role, "volume": volume, "options": list(options),
            "choice": options[0]}


def action(identity, title, **parts):
    """A repeated action on one material, for example digging soil. parts: layer id -> list of source names."""
    roles = {"body": ("Material", "hit", 80), "crumbs": ("Crumbs", "tail", 66), "break": ("Break", "break", 82)}
    return {"id": identity, "title": title, "kind": "action",
            "layers": [layer(part, *roles[part], *options) for part, options in parts.items()]}


def single(identity, title, every, options, kind="shot", volume=74):
    """A sound of its own, looped every `every` = [shortest, longest] seconds. kind="bed" for a seamless loop."""
    return {"id": identity, "title": title, "kind": kind, "every": every,
            "layers": [layer("sound", "Sound", "hit", volume, *options)]}


# Example rows. Give the owner at least four recordings for every layer.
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
]

# To start a layer from the owner's own tuning, add to its dict: "choice", "volume" (0 to 100) and "eq" (20 numbers
# in dB), copied from the text that "Copy my mix" gives.

REWARDS = {}                          # material id -> sound id heard when a piece of it comes free in the tour
SPEEDS = [["Normal", 1.0]]            # [name, factor on the time between actions]: the tools or speeds in the game
TIMING = {"hold": 0.15, "tap": 0.07}  # seconds between actions while held and while tapping, taken from the code
GAME = None    # web build shown beside the mixer, relative to the page, for example "build/soundlab/index.html"
WIDE = False   # True for a landscape game
