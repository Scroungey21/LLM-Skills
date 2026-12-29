#!/usr/bin/env python3
"""make_mix_board.py - Cuts real recordings into takes and builds the sound mix board.

WHAT:      reads recordings.py, cuts every recording into takes (mix_audio.py), warns about weak ones, and writes one
           HTML file with the takes inside it; --sheet also writes pictures of every take (wave and spectrogram) to
           check by eye. The page opens on the mix that is in the game (current_mix.json beside the config, written
           by apply_mix.py) and offers the owner's own files (own/own.json beside it).
TALKS TO:  the config you pass (recordings and cards, see assets/templates/recordings.py), mix_audio.py, and the page
           assets/templates/mix_board.html with its two scripts.
EDIT HERE: the numbers below. Sounds, layers and choices go in your copy of recordings.py.

usage: make_mix_board.py CONFIG.py [--out sound_mix_board.html] [--sheet DIR] [--template mix_board.html]
       [--game build/soundlab/index.html] [--applied current_mix.json]
needs: ffmpeg on PATH; pip install numpy scipy soundfile (and pillow for --sheet)
"""
import argparse
import base64
import hashlib
import importlib.util
import io
import json
import site
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())     # python -I leaves it out
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True                  # no __pycache__ in the skill or beside the project's recordings.py

import numpy as np
from scipy.signal import stft

import mix_audio
from mix_audio import RATE, TAKES

CHOICES = 4             # fewer recordings than this for a layer gets a warning
VARIANTS = 3            # fewer takes than this for a repeated sound gets a warning (references/audio.md)
PAGE_SCRIPTS = ["mix_board_sound.js", "mix_board_page.js"]


def config_from(path):
    spec = importlib.util.spec_from_file_location("recordings", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def with_own_files(config, folder):
    """SOURCES plus the owner's own files (own/own.json), cut where the board cut them."""
    sources, listed = dict(config.SOURCES), folder / "own" / "own.json"
    if listed.exists():
        for key, entry in json.loads(listed.read_text(encoding="utf-8")).items():
            sources[key] = (entry["label"], entry["source"], [f"own/{entry['file']}"], {"own": entry["takes"]})
    return sources


def kind_of(how):
    """The kind of level a recording is brought to."""
    return {"bed": "bed", "track": "track", "line": "line"}.get(how.get("mode"), "hit")


def takes_of(name, source, folder, loaded):
    """The takes of one choice. `loaded` keeps every file that was read, for the next choice from it."""
    _, _, files, how = source
    found = []
    for file in files:
        path = folder / file
        if not path.exists():
            raise SystemExit(f"PROBLEM: {name}: no file {path}")
        channels = 2 if how.get("mode") == "track" else 1
        key = (path, how.get("highpass", mix_audio.RUMBLE), bool(how.get("clean")), channels)
        if key not in loaded:
            samples = mix_audio.load(path, key[1], channels)
            loaded[key] = mix_audio.hush(samples) if key[2] else samples
        if "own" in how:
            found += [mix_audio.finish(loaded[key][int(RATE * a):int(RATE * b)]) for a, b in how["own"]]
        else:
            found += mix_audio.cut(loaded[key], how)
    if not found:
        raise SystemExit(f"PROBLEM: {name}: no takes found in {files}")
    return found if "own" in how else mix_audio.spread(found, how.get("takes", TAKES))


def warnings_of(source, folder, loaded):
    """What is wrong with a recording that a number can show. An ear still has to judge the rest."""
    _, about, files, how = source
    found = []
    if any(mix_audio.clipped(folder / file) for file in files):
        found.append("clipped: the recording passes full scale and crackles")
    if not about.strip() or "<<" in about:
        found.append("no source or licence written down")
    if how.get("mode", "hits") == "hits" and "own" not in how:
        paths = [folder / file for file in files]
        for key, samples in loaded.items():
            if key[0] in paths:
                level = mix_audio.envelope(samples, 0.008)
                if np.percentile(level, 10) > np.percentile(level, 99.5) / 18:    # under 25 dB apart
                    found.append("noisy background between the hits")
                    break
    return found


def encoded(take):
    held = io.BytesIO()
    mix_audio.written(take, held)
    return base64.b64encode(held.getvalue()).decode("ascii")


def sheet(all_takes, folder):
    """One row per recording, each take as wave and spectrogram: silent, cut-off, doubled or spoken takes show."""
    from PIL import Image, ImageDraw
    wide, high, left, rows = 160, 92, 190, 14
    names = list(all_takes)
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("sheet_*.png"):
        old.unlink()
    for page in range(0, len(names), rows):
        picture = Image.new("RGB", (left + wide * TAKES, high * len(names[page:page + rows])), (245, 245, 245))
        draw = ImageDraw.Draw(picture)
        for row, name in enumerate(names[page:page + rows]):
            takes, top = all_takes[name], row * high
            draw.text((4, top + 40), f"{name} ({len(takes)})", fill=(30, 30, 30))
            draw.line((0, top, left + wide * TAKES, top), fill=(200, 60, 60))
            for column, take in enumerate(takes[:TAKES]):
                x0 = left + column * wide
                take = take if take.ndim == 1 else take.mean(axis=1)
                for x, part in enumerate(np.array_split(np.abs(take), wide - 6)):
                    tall = int(part.max() * 14) if len(part) else 0
                    draw.line((x0 + x, top + 28 - tall, x0 + x, top + 28 + tall), fill=(60, 120, 70))
                size = np.abs(stft(take, RATE, nperseg=1024, noverlap=768)[2])
                bins = np.unique(np.geomspace(2, len(size) - 1, 46).astype(int))
                level = np.clip((20 * np.log10(size[bins][::-1] + 1e-9) + 90) / 70, 0, 1)
                picture.paste(Image.fromarray((level * 255).astype(np.uint8)).resize((wide - 6, 46)), (x0, top + 44))
                draw.text((x0, top + 2), f"{len(take) / RATE:.2f}s", fill=(100, 100, 100))
        picture.save(folder / f"sheet_{page // rows:02}.png")


def applied_mix(path):
    """The mix that is in the game, {} without one. One tuned before the K-weighted level keeps the old measure."""
    mix_audio.old_levels = False
    if not path.exists():
        return {}
    mix = json.loads(path.read_text(encoding="utf-8-sig"))
    mix_audio.old_levels = mix.get("levels") != "K"
    if mix_audio.old_levels:
        print("NOTE: the mix in the game is older than the K-weighted level measure, so it keeps the old measure "
              "and the owner's volumes stay as they were.")
    return mix


def start_from_applied(groups, mix):
    """Puts the mix that is in the game on the cards, the owner's added layers included."""
    cards = {card["id"]: card for group in groups for card in group["sounds"]}
    for key, state in mix.get("sounds", {}).items():
        card, part = key.split(".", 1)
        if card not in cards:
            continue
        layers = cards[card]["layers"]
        layer = next((one for one in layers if one["id"] == part), None)
        if layer is None:
            layer = {"id": part, "title": state.get("title", "Extra"), "role": state.get("role", "hit"),
                     "volume": state.get("volume", 74), "options": [], "choice": "", "extra": True}
            layers.append(layer)
        layer["applied"] = state


def checked(config):
    """Stops on a config that cannot work, and warns where the owner gets too little to choose from."""
    cards = [card for group in config.LAYOUT for card in group["sounds"]]
    layers = [(card, layer) for card in cards for layer in card["layers"]]
    missing = {choice for _, layer in layers for choice in layer["options"]} - set(config.SOURCES)
    if missing:
        raise SystemExit(f"PROBLEM: the cards offer recordings that have no source: {sorted(missing)}")
    rewards = getattr(config, "REWARDS", {})
    unknown = (set(rewards) | set(rewards.values())) - {card["id"] for card in cards}
    if unknown:
        raise SystemExit(f"PROBLEM: REWARDS names sounds that do not exist: {sorted(unknown)}")
    for card, layer in layers:
        if card["kind"] != "voice" and len(layer["options"]) < CHOICES:
            print(f"WARNING: {card['id']}.{layer['id']} offers {len(layer['options'])} recordings (wants {CHOICES})")
    return layers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("--out", type=Path, default=Path("sound_mix_board.html"))
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--template", type=Path,
                    default=Path(__file__).resolve().parent.parent / "assets" / "templates" / "mix_board.html")
    ap.add_argument("--game", help="web build of the game, relative to the page (else the config's GAME)")
    ap.add_argument("--applied", type=Path, help="the mix in the game (else current_mix.json beside the config)")
    a = ap.parse_args()

    config = config_from(a.config)
    layers = checked(config)
    folder = a.config.resolve().parent
    applied_file = a.applied or folder / "current_mix.json"
    applied = applied_mix(applied_file)        # before any take is cut: it decides the level measure

    takes, options, loaded = {}, {}, {}
    # Every recording is in the page, used by a card or not: the owner can send any of them to any layer.
    for name, source in with_own_files(config, folder).items():
        takes[name] = takes_of(name, source, folder, loaded)
        options[name] = {"label": source[0], "source": source[1],
                         "side": "own" if "own" in source[3] else "coded" if source[3].get("coded") else "recording",
                         "kind": kind_of(source[3]),
                         "takes": [encoded(take) for take in takes[name]],
                         "warnings": warnings_of(source, folder, loaded)}
    for card, layer in layers:
        first = layer["options"][0] if layer["options"] else None
        if first and card["kind"] in ("action", "tool", "shot") and len(takes[first]) < VARIANTS:
            print(f"WARNING: {card['id']}.{layer['id']}: its first choice has {len(takes[first])} take(s) "
                  f"(wants {VARIANTS}, or repeats are heard)")

    start_from_applied(config.LAYOUT, applied)
    data = {"title": config.TITLE, "options": options, "groups": config.LAYOUT,
            "rewards": getattr(config, "REWARDS", {}),
            "speeds": getattr(config, "SPEEDS", [["Normal", 1]]),
            "timing": getattr(config, "TIMING", {"hold": 0.15, "tap": 0.07}),
            "stamp": hashlib.sha1(applied_file.read_bytes()).hexdigest()[:12] if applied else "",
            "levels": "old" if mix_audio.old_levels else "K",
            "game": a.game or getattr(config, "GAME", None), "wide": getattr(config, "WIDE", False),
            "master": applied.get("max_volume", 80), "rise": applied.get("pitch_climbs_while_digging", False),
            "settings": applied.get("settings", {}), "cards": applied.get("cards", {}),
            # Optional: a JSON file with the game's list of settings, so the board shows them without the game.
            "schema": json.loads((folder / config.SCHEMA).read_text(encoding="utf-8")) if hasattr(config, "SCHEMA") else []}
    held = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")     # or a label could end the script
    script = "\n".join((a.template.parent / name).read_text(encoding="utf-8") for name in PAGE_SCRIPTS)
    page = a.template.read_text(encoding="utf-8").replace("/*SCRIPT*/", script).replace("/*DATA*/null", held)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page, encoding="utf-8")
    if a.sheet:
        sheet(takes, a.sheet)
    for name, found in takes.items():
        noted = "  WARNING: " + "; ".join(options[name]["warnings"]) if options[name]["warnings"] else ""
        print(f"{name:28} {len(found)} takes  {min(map(len, found)) / RATE:.2f}-{max(map(len, found)) / RATE:.2f} s{noted}")
    print(f"{a.out}: {a.out.stat().st_size / 1e6:.1f} MB, {len(options)} recordings")


if __name__ == "__main__":
    main()
