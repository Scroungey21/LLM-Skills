#!/usr/bin/env python3
"""apply_mix.py - Builds the game's sound files from a saved sound mix.

WHAT:      for every layer of the board (the cards of recordings.py, and the layers the owner added): the chosen
           recording is cut into the same takes as on the board, the takes the owner dropped are left out, and each
           gets the layer's cut, pitch, fades and 20-band equaliser. mix_table.json beside the files gives each
           layer's files and levels, and names the layers the owner has not picked. The owner's own files are kept in
           own/ beside the config, and what was applied in current_mix.json, so that the next board opens on it.
           Nothing is synthesised.
TALKS TO:  make_mix_board.py and mix_audio.py (the same cutting and shaping), mix_board.html (the same volumes), the
           game's sound player (assets/templates/sound_player.gd, unity/SoundPlayer.cs, unreal/import_sounds.py).
EDIT HERE: nothing for a new mix.

usage: apply_mix.py CONFIG.py [MIX.json] --out DIR [--unity | --minecraft MODID]
       MIX.json is what the board's "Save as file" gives; without it, the mix applied last.
       --out is the folder for the sound files (Godot and web games), a folder under Assets/Resources with --unity,
       or the mod's resources folder with --minecraft. Files this script wrote before are removed.

mix_table.json: {"layers": {name: {files, loud, recorded, delay?, loop?, at?}}, "extras": {layer: [added layers]},
            "cards": {id: {kind, layers, pitch?, gain?, duck?}}, "climbs": bool, "unpicked": [card.layer],
            "settings": {key: value} of the whole game's sound (sound_space.gd)}
    loud     the level the layer is heard at, dB; play its file at  loud - recorded  dB of gain
    recorded the level the written takes are at
    delay    seconds the layer waits before it sounds
    at       [from, to] of a loop that follows a value from 0 to 1 (engine, wind): where this layer is heard
    A layer called "sound" has its card's name; every other layer is card_layer, for example soil_body.
    Minecraft and Unity have no playback gain above 1: there the level (Unity: what is above 0 dB) is written into
    the files.
needs: what make_mix_board.py needs.
"""
import argparse
import base64
import json
import re
from pathlib import Path

import numpy as np

import mix_audio
from mix_audio import CEILING, decibels
from make_mix_board import applied_mix, config_from, kind_of, takes_of, with_own_files

LOOPS = ("bed", "moving", "music")     # card kinds whose layers go round and round
# The fields of a layer's state in a saved mix, and what each is when it is not written.
STATE = {"more": [], "skip": [], "pitch": 0, "start_ms": 0, "end_ms": 0, "fade_in_ms": 0, "fade_out_ms": 0,
         "delay_ms": 0, "picked": False}


def keep_own_files(mix, folder):
    """A saved mix carries the sound files the owner added: they are written to own/ and listed in own.json."""
    own = folder / "own"
    listed = json.loads((own / "own.json").read_text(encoding="utf-8")) if (own / "own.json").exists() else {}
    for key, entry in mix.get("files", {}).items():
        name = re.sub(r"[^A-Za-z0-9._ -]", "_", Path(entry["name"]).name).lstrip(".") or "sound"
        # Two different names can look alike once cleaned: the later one gets a number, never the other's place.
        taken = {other["file"].lower() for owner, other in listed.items() if owner != key}
        number = 2
        while name.lower() in taken:
            name = f"{number}_{name}"
            number += 1
        own.mkdir(exist_ok=True)
        (own / name).write_bytes(base64.b64decode(entry["data"]))
        listed[key] = {"file": name, "label": entry["name"], "takes": entry["takes"],
                       "source": "your own file" + (f": {entry['source']}" if entry.get("source") else "")}
    if listed:
        (own / "own.json").write_text(json.dumps(listed, indent=1), encoding="utf-8", newline="\n")


def chosen(layout, given):
    """(card, layer id, role, layer of the config or None for an added one, state) for every layer."""
    cards = {card["id"]: card for group in layout for card in group["sounds"]}
    for card in cards.values():
        for layer in card["layers"]:
            state = {"recording": layer.get("choice", ""), "volume": layer["volume"],
                     "eq_db": layer.get("eq", [0] * len(mix_audio.FREQS)), **STATE,
                     **given.get(f"{card['id']}.{layer['id']}", {})}
            yield card, layer["id"], layer["role"], layer, state
    for key, own in given.items():      # the layers added on the board
        card, part = key.split(".", 1)
        if card in cards and part not in [layer["id"] for layer in cards[card]["layers"]]:
            state = {"recording": "off", "volume": 74, "eq_db": [0] * len(mix_audio.FREQS), "role": "hit",
                     "title": "Extra", **STATE, **own}
            yield cards[card], part, state["role"], None, state


def takes_for(state, sources, folder, loaded, key):
    """The takes a layer plays: those of its recording and of the ones added to it, without the dropped ones."""
    names = [state["recording"], *state["more"]]
    takes = []
    for name in names:
        if name not in sources:
            print(f"WARNING: {key}: no recording called {name!r}, left out")
            continue
        found = takes_of(name, sources[name], folder, loaded)
        takes += [(name, take) for index, take in enumerate(found) if f"{name}:{index}" not in state["skip"]]
    return takes


def baked(card, state, takes):
    """(takes as they are written, dB they were lowered by to stay under the ceiling)"""
    loops = card["kind"] in LOOPS
    made = [mix_audio.equalised(mix_audio.shaped(take, state), state["eq_db"], loops) for _, take in takes]
    if loops and takes and card["kind"] != "music":
        # A loop from the owner's own file has a seam: it is faded into itself.
        made = [mix_audio.looped(take) if name.startswith("file:") else take for take, (name, _) in zip(made, takes)]
    if not made:
        return [], 0.0
    # Boosted bands can pass full scale: the whole layer is written lower, and played that much higher.
    fit = min(0.0, CEILING - decibels(max(np.abs(take).max() for take in made)))
    return [take * 10 ** (fit / 20) for take in made], fit


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("mix", type=Path, nargs="?")
    ap.add_argument("--out", type=Path, required=True)
    engine = ap.add_mutually_exclusive_group()
    engine.add_argument("--unity", action="store_true", help="write the table as Unity's JsonUtility reads it")
    engine.add_argument("--minecraft", metavar="MODID", help="write OGG files and sounds.json for this mod")
    a = ap.parse_args()

    config = config_from(a.config)
    folder = a.config.resolve().parent
    current = folder / "current_mix.json"
    source = a.mix or current
    mix = applied_mix(source)      # a mix from before the K-weighted level keeps its measure
    if a.mix and not mix.get("sounds"):
        raise SystemExit(f"PROBLEM: {a.mix}: this is not a mix from the board")
    if not mix:
        mix_audio.old_levels = False
    master = mix.get("max_volume", 80)
    keep_own_files(mix, folder)
    sources = with_own_files(config, folder)
    home = a.out / "assets" / a.minecraft if a.minecraft else a.out
    sounds = home / "sounds" if a.minecraft else home
    sounds.mkdir(parents=True, exist_ok=True)
    table = home / "mix_table.json"
    old, old_names = set(), set()
    if table.exists():
        before = json.loads(table.read_text(encoding="utf-8"))["layers"]
        rows = before.items() if isinstance(before, dict) else [(row["name"], row) for row in before]
        for name, row in rows:
            old_names.add(name)
            old |= set(row.get("written", row["files"]))

    layers, extras, cards, kept, record, unpicked, loaded = {}, {}, {}, set(), {}, [], {}
    for card, part, role, layer, state in chosen(config.LAYOUT, mix.get("sounds", {})):
        key = f"{card['id']}.{part}"
        name = card["id"] if part == "sound" else f"{card['id']}_{part}"
        if state["recording"] != "off" and state["recording"] and state["recording"] not in sources:
            print(f"WARNING: {key}: no recording called {state['recording']!r}, left silent")
            state["recording"] = "off"
        record[key] = {**{field: value for field, value in state.items() if STATE.get(field, None) != value},
                       "recording": state["recording"] or "off", "db": (state["volume"] - 80) * 0.5}
        silent = state["recording"] in ("", "off") or state["volume"] <= 0
        if layer is None and silent:       # an added layer that is off is not in the game at all
            continue
        if not state["picked"]:
            unpicked.append(key)
        takes = [] if silent else takes_for(state, sources, folder, loaded, key)
        made, fit = baked(card, state, takes)
        kind = "bed" if card["kind"] in ("bed", "moving") else kind_of(sources[takes[0][0]][3]) if takes else "hit"
        gain = (state["volume"] - 80) * 0.5 + (master - 80) * 0.5 - fit
        # Minecraft and Unity cannot play a file louder than it is written (no gain above 1), so there the level goes
        # into the files: all of it for Minecraft, what is above 0 dB for Unity.
        into_files = gain if a.minecraft else max(gain, 0.0) if a.unity else 0.0
        if made and into_files:
            made = [take * 10 ** (into_files / 20) for take in made]
            gain -= into_files
            over = max(0.0, decibels(max(np.abs(take).max() for take in made)) - CEILING)
            if over:
                print(f"WARNING: {key}: {over:.1f} dB over full scale at this volume, written that much lower")
                made = [take * 10 ** (-over / 20) for take in made]
        files = []
        for index, take in enumerate(made):
            ending = "ogg" if a.minecraft or card["kind"] in LOOPS or take.ndim > 1 else "wav"
            files.append(f"{name}_{index}.{ending}")
            mix_audio.written(take, sounds / files[-1])
        kept.update(files)
        recorded = float(np.mean([mix_audio.loudness(take, kind) for take in made])) if made else 0.0
        layers[name] = {"files": files, "loud": round(recorded + gain, 1) if made else -80.0,
                        "recorded": round(recorded, 1)}
        if state["delay_ms"]:
            layers[name]["delay"] = state["delay_ms"] / 1000
        if card["kind"] in LOOPS:
            layers[name]["loop"] = True
        if layer and layer.get("at"):
            layers[name]["at"] = layer["at"]
        of_card = cards.setdefault(card["id"], {"kind": card["kind"], "layers": [],
                                                **{field: card[field] for field in ("pitch", "gain", "duck") if field in card},
                                                **mix.get("cards", {}).get(card["id"], {})})
        if layer is None:
            # An added layer rides on the card's layer of the same role (a material), or on the card.
            base = card["id"]
            if card["kind"] == "action":
                first = next((one for one in card["layers"] if one["role"] == role and not one.get("extra")), None)
                base = f"{card['id']}_{first['id']}" if first else base
            extras.setdefault(base, []).append(name)
        else:
            of_card["layers"].append(name)

    for name in old - kept:     # only files this script wrote before
        (sounds / name).unlink(missing_ok=True)
        (sounds / f"{name}.import").unlink(missing_ok=True)
    made_table = {"climbs": bool(mix.get("pitch_climbs_while_digging", False)), "extras": extras, "cards": cards,
                  "unpicked": unpicked, "settings": mix.get("settings", {}), "layers": layers}
    if a.minecraft:
        minecraft_sounds(home, a.minecraft, layers, cards, old_names)
    if a.unity:     # Unity's reader takes lists, not dictionaries, and names files without their ending
        made_table["layers"] = [{"name": name, **row, "files": [file.rsplit(".", 1)[0] for file in row["files"]],
                                 "written": row["files"]} for name, row in layers.items()]
        made_table["extras"] = [{"base": base, "names": names} for base, names in extras.items()]
        made_table["cards"] = [{"name": name, **card} for name, card in cards.items()]
    table.write_text(json.dumps(made_table, indent=1), encoding="utf-8", newline="\n")

    lines = ",\n".join(f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in record.items())
    head = {"max_volume": master, "pitch_climbs_while_digging": made_table["climbs"],
            "levels": "old" if mix_audio.old_levels else "K", "settings": mix.get("settings", {}),
            "cards": mix.get("cards", {})}
    current.write_text("{\n" + "".join(f' "{field}": {json.dumps(value)},\n' for field, value in head.items())
                       + f' "sounds": {{\n{lines}\n }}\n}}\n', encoding="utf-8", newline="\n")
    size = sum((sounds / name).stat().st_size for name in kept)
    print(f"{len(layers)} layers, {len(kept)} files, {size / 1e6:.1f} MB in {sounds}")
    if unpicked:
        print(f"NOT PICKED by the owner, the first choice stands in: {', '.join(unpicked)}")


def minecraft_sounds(home, modid, layers, cards, old_names):
    """sounds.json of the mod: one event per layer. Events the mod has of its own stay."""
    path = home / "sounds.json"
    events = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for name in old_names - set(layers):
        events.pop(name, None)
    streamed = {name for card in cards.values() if card["kind"] == "music" for name in card["layers"]}
    for name, row in layers.items():
        if not row["files"]:
            events.pop(name, None)
            continue
        events[name] = {"subtitle": f"subtitles.{modid}.{name}",
                        "sounds": [{"name": f"{modid}:{file.rsplit('.', 1)[0]}",
                                    **({"stream": True} if name in streamed else {})} for file in row["files"]]}
    path.write_text(json.dumps(events, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
