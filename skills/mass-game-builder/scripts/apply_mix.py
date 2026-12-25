#!/usr/bin/env python3
"""apply_mix.py - Builds the game's sound files from a saved sound mix.

WHAT:      for every layer of the board (the cards of recordings.py, and the layers the owner added): the chosen
           recording is cut into the same takes as on the board, run through the layer's 20-band equaliser and
           written as WAV (a bed as OGG). mix_table.json beside them gives each layer's files and levels. Sound files
           the owner added on the board are kept in own/ beside the config, and what was applied in
           current_mix.json, so that the next board opens on it. Nothing is synthesised.
TALKS TO:  make_mix_board.py (the cutting), mix_board.html (the same equaliser and volumes), the game's sound table.
EDIT HERE: nothing for a new mix.

usage: apply_mix.py CONFIG.py [MIX.json] --out DIR
       MIX.json is what the board's "Save as file" gives; without it, the mix applied last.

mix_table.json: {"layers": {name: {files, loud, recorded, delay?}}, "extras": {layer: [added layers]}, "climbs": bool,
            "settings": {key: value} of the whole game's sound (sound_space.gd)}
    loud     the level the layer is heard at, dB; play its file at  loud - recorded  dB of gain
    recorded the level the written takes are at
    delay    seconds an added layer waits after the sound it rides on
    A layer called "sound" has its card's name; every other layer is card_layer, for example soil_body.
needs: what make_mix_board.py needs.
"""
import argparse
import base64
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import sosfilt

from make_mix_board import CEILING, RATE, config_from, envelope, looped, takes_of, with_own_files

FREQS = [31, 44, 62, 87, 120, 170, 240, 330, 460, 630, 880, 1200, 1700, 2400, 3400, 4700, 6600, 9200, 13000, 18000]
Q = 2.9
RING = 0.08         # seconds added to a take so that the equaliser can ring out


def decibels(value):
    return 20 * np.log10(max(float(value), 1e-9))


def peaking(eq):
    """The board's equaliser: one bell filter per band (Audio EQ Cookbook, as Web Audio's "peaking")."""
    sections = []
    for frequency, gain in zip(FREQS, eq or []):
        if gain:
            a = 10 ** (gain / 40)
            w = 2 * np.pi * frequency / RATE
            alpha = np.sin(w) / (2 * Q)
            top = 1 + alpha / a
            sections.append([(1 + alpha * a) / top, -2 * np.cos(w) / top, (1 - alpha * a) / top,
                             1, -2 * np.cos(w) / top, (1 - alpha / a) / top])
    return np.array(sections)


def equalised(take, sections, loops):
    if not len(sections):
        return take.astype(np.float64)
    if loops:       # filtered twice round, so that the end meets the beginning
        return sosfilt(sections, np.concatenate([take, take]))[len(take):]
    made = sosfilt(sections, np.concatenate([take, np.zeros(int(RATE * RING))]))
    fade = int(RATE * 0.02)
    made[-fade:] *= np.linspace(1, 0, fade)
    return made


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
    """(card, layer id, role, recording or None, volume, equaliser, extra fields) for every layer."""
    cards = {sound["id"]: sound for group in layout for sound in group["sounds"]}
    for card, sound in cards.items():
        for layer in sound["layers"]:
            own = given.get(f"{card}.{layer['id']}", {})
            choice = own.get("recording", layer.get("choice", ""))
            yield (sound, layer["id"], layer["role"], choice, own.get("volume", layer["volume"]),
                   own.get("eq_db", layer.get("eq", [0] * len(FREQS))), {})
    for key, own in given.items():      # the layers added on the board
        card, part = key.split(".", 1)
        if card in cards and part not in [layer["id"] for layer in cards[card]["layers"]]:
            extra = {"role": own.get("role", "hit"), "title": own.get("title", "Extra"),
                     "delay_ms": own.get("delay_ms", 0)}
            yield (cards[card], part, extra["role"], own.get("recording", "off"), own.get("volume", 74),
                   own.get("eq_db", [0] * len(FREQS)), extra)


def written(take, path):
    if path.suffix == ".ogg":
        with sf.SoundFile(path, "w", RATE, 1, format="OGG", subtype="VORBIS") as made:
            # In pieces: libsndfile's Vorbis writer can overflow its stack on a long take given at once.
            for at in range(0, len(take), 4096):
                made.write(take[at:at + 4096].astype(np.float32))
    else:
        sf.write(path, take, RATE, subtype="PCM_16")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("mix", type=Path, nargs="?")
    ap.add_argument("--out", type=Path, required=True, help="folder for the game's sound files; old ones are removed")
    a = ap.parse_args()

    config = config_from(a.config)
    folder = a.config.resolve().parent
    current = folder / "current_mix.json"
    source = a.mix or current
    mix = json.loads(source.read_text(encoding="utf-8-sig")) if source.exists() else {}
    if a.mix and not mix.get("sounds"):
        raise SystemExit(f"PROBLEM: {a.mix}: this is not a mix from the board")
    master = mix.get("max_volume", 80)
    keep_own_files(mix, folder)
    sources = with_own_files(config, folder)
    a.out.mkdir(parents=True, exist_ok=True)
    table = a.out / "mix_table.json"
    old = {name for row in json.loads(table.read_text(encoding="utf-8"))["layers"].values()
           for name in row["files"]} if table.exists() else set()

    layers, extras, kept, record, loaded = {}, {}, set(), {}, {}
    for sound, part, role, choice, volume, eq, extra in chosen(config.LAYOUT, mix.get("sounds", {})):
        key = f"{sound['id']}.{part}"
        name = sound["id"] if part == "sound" else f"{sound['id']}_{part}"
        if choice and choice != "off" and choice not in sources:
            print(f"WARNING: {key}: no recording called {choice!r}, left silent")
            choice = "off"
        record[key] = {"recording": choice or "off", "volume": volume, "db": (volume - 80) * 0.5, "eq_db": eq, **extra}
        if not choice or choice == "off" or volume <= 0:
            if not extra:       # an added layer that is off is not in the game at all
                layers[name] = {"files": [], "loud": -80.0, "recorded": 0.0}
            continue
        loops = sound["kind"] == "bed"
        takes = takes_of(choice, sources[choice], folder, loaded)
        if loops and "own" in sources[choice][3]:
            takes = [looped(takes[0])]
        sections = peaking(eq)
        takes = [equalised(take, sections, loops) for take in takes]
        # Boosted bands can pass full scale: the whole layer is written lower, and played that much higher.
        fit = min(0.0, CEILING - decibels(max(np.abs(take).max() for take in takes)))
        takes = [take * 10 ** (fit / 20) for take in takes]
        files = []
        for index, take in enumerate(takes):
            files.append(f"{name}_{index}.{'ogg' if loops else 'wav'}")
            written(take, a.out / files[-1])
        kept.update(files)
        # A bed is levelled over its whole length, a hit by its loudest 30 ms, as on the board.
        recorded = float(np.mean([decibels(np.sqrt(np.mean(take ** 2)) if loops else envelope(take, 0.03).max())
                                  for take in takes]))
        loud = recorded - fit + (volume - 80) * 0.5 + (master - 80) * 0.5
        layers[name] = {"files": files, "loud": round(loud, 1), "recorded": round(recorded, 1)}
        if extra:
            if extra["delay_ms"]:
                layers[name]["delay"] = extra["delay_ms"] / 1000
            # An added layer of a material rides on the card's first layer with the same role.
            base = sound["id"]
            if sound["kind"] == "action":
                first = next((one for one in sound["layers"] if one["role"] == role and not one.get("extra")), None)
                base = f"{sound['id']}_{first['id']}" if first else base
            extras.setdefault(base, []).append(name)

    for name in old - kept:     # only files this script wrote before
        (a.out / name).unlink(missing_ok=True)
        (a.out / f"{name}.import").unlink(missing_ok=True)
    table.write_text(json.dumps({"climbs": bool(mix.get("pitch_climbs_while_digging", False)), "extras": extras,
                                 "settings": mix.get("settings", {}), "layers": layers}, indent=1), encoding="utf-8", newline="\n")
    lines = ",\n".join(f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in record.items())
    current.write_text(f'{{\n "max_volume": {master}, "pitch_climbs_while_digging": '
                       f'{json.dumps(bool(mix.get("pitch_climbs_while_digging", False)))},\n'
                       f' "settings": {json.dumps(mix.get("settings", {}))},\n'
                       f' "sounds": {{\n{lines}\n }}\n}}\n', encoding="utf-8", newline="\n")
    size = sum((a.out / name).stat().st_size for name in kept)
    print(f"{len(layers)} layers, {len(kept)} files, {size / 1e6:.1f} MB in {a.out}")


if __name__ == "__main__":
    main()
