#!/usr/bin/env python3
"""Create a Godot project skeleton that follows the mass-game-builder standard (same rules as game-builder).

usage: scaffold.py --name "Haunted Mall" --type party-coop --net online --path ./haunted-mall [--godot 4.7]

types: party-coop platformer shooter racing puzzle strategy survival narrative arcade
net:   none (single player) | local (same screen/couch) | lan | online (ENet host + room code)
"""
import argparse, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "templates"

# folder -> one-line description (used to write ARCHITECTURE.md)
DESC = {
    "_project": "Design docs: vision, style bible, decisions, credits, toolchain, evidence screenshots.",
    "shared": "Palette, the one shared shader, and the shared autoloads (state.gd, events.gd).",
    "audio/music": "Music tracks.", "audio/sfx": "Sound effects.",
    "ui/main_menu": "Title screen.", "ui/hud": "In-game overlay (score, timer, prompts).",
    "ui/game_over": "Defeat screen.", "ui/victory": "Win screen.", "ui/settings": "Volume, controls, quality.",
    "ui/room": "Lobby: player list, room code, Start button.",
    "network": "net.gd: ALL multiplayer code (host, join, room codes, kick).",
    "addons": "Pinned third-party code (e.g. GUT). Never edit by hand.",
    "tests": "Automated tests and the multiplayer smoke test.",
    "levels/level1": "The first level: a saved scene (or Blender model) plus its script. Walls, floors and props are authored, never built by script.",
    "levels/world1/level1": "First level of world 1.", "levels/arena1": "The first arena.",
    "tracks/track1": "First race track: scene, script, checkpoints.",
    "maps/map1": "First map: terrain, spawn points, resources.",
    "characters/players": "Player scene, script and models.", "characters/player": "Player scene, script and models.",
    "characters/enemies": "Enemy scenes, scripts and models.", "characters/npcs": "Non-player characters.",
    "objects": "Props shared by several levels (each: scene + script + models).",
    "objects/pickups": "Collectibles.", "objects/hazards": "Things that hurt.",
    "weapons": "Weapons and projectiles.", "vehicles": "Vehicle scenes and vehicles.gd.",
    "units": "Unit types (data + scene).", "buildings": "Building types (data + scene).",
    "puzzles": "One data file per puzzle/level; rules live in board/.", "board": "Pure puzzle rules, no visuals.",
    "items": "Item definitions.", "crafting": "Recipes.", "world": "The world generator script and the authored chunk scenes it places (it never builds geometry in code).",
    "data": "Tables of numbers (costs, waves, recipes) as .tres/.json.",
    "story": "Dialogue and branching script data.", "scenes": "Story scenes (backgrounds + characters).",
    "saves": "Save-file code (not the save data itself).",
}
BASE = ["_project/evidence", "shared", "audio/music", "audio/sfx", "ui/main_menu", "ui/hud",
        "ui/game_over", "ui/victory", "ui/settings", "addons", "tests"]
TYPES = {
    "party-coop": ["levels/level1", "characters/players", "characters/enemies", "objects"],
    "platformer": ["levels/world1/level1", "characters/player", "characters/enemies", "objects/pickups", "objects/hazards"],
    "shooter":    ["levels/arena1", "characters/player", "characters/enemies", "weapons", "objects"],
    "racing":     ["tracks/track1", "vehicles", "objects"],
    "puzzle":     ["puzzles", "board", "objects"],
    "strategy":   ["maps/map1", "units", "buildings", "data"],
    "survival":   ["world", "characters/player", "characters/enemies", "items", "crafting", "data", "saves"],
    "narrative":  ["story", "scenes", "characters/npcs"],
    "arcade":     ["levels/level1", "characters/player", "characters/enemies", "objects"],
}

def fill(text, ctx):
    for k, v in ctx.items():
        text = text.replace("{{%s}}" % k, v)
    return text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--type", required=True, choices=sorted(TYPES))
    ap.add_argument("--net", default="none", choices=["none", "local", "lan", "online"])
    ap.add_argument("--path", required=True)
    ap.add_argument("--godot", default="4.7")
    a = ap.parse_args()

    root = pathlib.Path(a.path)
    if root.exists() and any(root.iterdir()):
        sys.exit(f"refusing to scaffold into non-empty folder: {root}")
    ctx = {"NAME": a.name, "TYPE": a.type, "NET": a.net, "GODOT": a.godot}
    networked = a.net in ("lan", "online")

    folders = BASE + TYPES[a.type] + (["network", "ui/room"] if networked else [])
    for f in folders:
        (root / f).mkdir(parents=True, exist_ok=True)

    # docs
    for doc in ["GAME_VISION.md", "STYLE_BIBLE.md", "DECISIONS.md", "CREDITS.md", "TOOLCHAIN.md"]:
        (root / "_project" / doc).write_text(fill((HERE / doc).read_text(), ctx))
    shutil.copy(HERE / "gitignore.txt", root / ".gitignore")

    # shared scripts + main menu
    shutil.copy(HERE / "events.gd", root / "shared" / "events.gd")
    shutil.copy(HERE / "state.gd", root / "shared" / "state.gd")
    shutil.copy(HERE / "toon.gdshader", root / "shared" / "toon.gdshader")
    shutil.copy(HERE / "main_menu.gd", root / "ui/main_menu/main_menu.gd")
    (root / "ui/main_menu/main_menu.tscn").write_text(
        '[gd_scene load_steps=2 format=3]\n\n'
        '[ext_resource type="Script" path="res://ui/main_menu/main_menu.gd" id="1"]\n\n'
        '[node name="MainMenu" type="Control"]\nlayout_mode = 3\nanchors_preset = 15\n'
        'anchor_right = 1.0\nanchor_bottom = 1.0\nscript = ExtResource("1")\n')

    autoloads = ['Events="*res://shared/events.gd"', 'State="*res://shared/state.gd"']
    if networked:
        shutil.copy(HERE / "net_enet.gd", root / "network" / "net.gd")
        shutil.copy(HERE / "net_smoke.gd", root / "tests" / "net_smoke.gd")
        autoloads.append('Net="*res://network/net.gd"')

    (root / "project.godot").write_text(
        "config_version=5\n\n[application]\n\n"
        f'config/name="{a.name}"\nrun/main_scene="res://ui/main_menu/main_menu.tscn"\n'
        f'config/features=PackedStringArray("{a.godot}")\n\n[autoload]\n\n' + "\n".join(autoloads) + "\n")

    # ARCHITECTURE.md written from what was actually created
    lines = [f"# Architecture - {a.name}", "", "Folder = category. Each folder holds its own scene, script and models.", "",
             "## Folders", ""]
    for f in sorted(set(folders) | {"shared"}):
        if f in DESC:
            lines.append(f"- `{f}/` - {DESC[f]}")
    lines += ["", "## Shared seams (the only abstraction allowed)", "",
              "- `shared/events.gd` (Events): signal bus.", "- `shared/state.gd` (State): phase and score."]
    if networked:
        lines.append("- `network/net.gd` (Net): all multiplayer.")
    lines += ["", "## Rules this project follows", "",
              "- Environments (levels, rooms, fixed places) are authored scenes, prefabs and Blender models, never built by script. Procedural levels place authored pieces. An exception needs a row in _project/DECISIONS.md, named in the file header.",
              "- Code is minimal-code: built-in first, extend what exists, one file until it hurts, a function only when reused or too long to read straight down, plain names, header WHAT / TALKS TO / EDIT HERE on every script."]
    lines += ["", "## Where do I find...", "", "| I want to change... | Open |", "|---|---|",
              "| the title screen | ui/main_menu/main_menu.gd |", "| game phase / score | shared/state.gd |",
              "| the look of everything | shared/ (shader + palette) |"]
    if networked:
        lines.append("| joining / room codes | network/net.gd |")
    lines += ["| <<add a row per new script>> | |", "", "## How do I add a new...", "", "<<FILL a 5-line recipe per repeatable content type>>", ""]
    (root / "ARCHITECTURE.md").write_text("\n".join(lines))

    (root / "README.md").write_text(
        f"# {a.name}\n\n<<FILL one-line pitch>>\n\n## Run\nOpen this folder in Godot {a.godot} and press F5.\n\n"
        "## How to play\n<<FILL>>\n\n## Where things are\nSee ARCHITECTURE.md. Design docs are in _project/.\n")
    print(f"Created {a.type} project '{a.name}' (net={a.net}) at {root}")
    print("Next: fill _project/GAME_VISION.md, then run scripts/check_project.py and scripts/gate_boot.sh")

main()
