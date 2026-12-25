#!/usr/bin/env python3
"""make_mix_board.py - Cuts real recordings into takes and builds the sound mix board.

WHAT:      sound engineering on real recordings only: rumble cut, a light hiss cut where asked, separate hits
           found and trimmed, faded, brought to one loudness. Nothing is synthesised. Writes one HTML file with the
           takes inside it; --sheet also writes pictures of every take (wave and spectrogram) to check by eye.
           The page opens on the mix that is in the game (current_mix.json beside the config, written by
           apply_mix.py) and offers the owner's own files (own/own.json beside it).
TALKS TO:  the config you pass (recordings and cards, see assets/templates/recordings.py) and the page
           assets/templates/mix_board.html.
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
import subprocess
import sys
from pathlib import Path

sys.path.append(site.getusersitepackages())     # python -I leaves it out

import numpy as np
import soundfile as sf
from scipy.signal import istft, stft

RATE = 44100
RUMBLE = 35             # Hz: cut below this unless a source says otherwise; the page's equaliser starts at 31
LOUDNESS = -17.0        # dB: the loudest 30 ms of a hit
BED_LOUDNESS = -26.0    # dB: a looped bed, over its whole length
CEILING = -1.5          # dB: no sample above this
CHOICES = 4             # fewer recordings than this for a layer gets a warning
TAKES = 8               # most takes kept from one recording


def load(path, highpass):
    """Mono samples, with the rumble under `highpass` Hz taken off."""
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE),
               "-af", f"highpass=f={highpass}", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(command, capture_output=True, check=True).stdout, np.float32).copy()


def hush(samples):
    """A light cut of steady hiss, for old recordings with silence between their sounds: each frequency's
    quietest level is the noise, and what does not rise above it is turned down by 12 dB at most."""
    _, _, frames = stft(samples, RATE, nperseg=2048)
    size = np.abs(frames)
    noise = np.percentile(size, 15, axis=1, keepdims=True) * 1.6
    gain = np.clip(1 - (noise / np.maximum(size, 1e-9)) ** 2, 0.25, 1)
    for axis in (0, 1):     # smoothed over neighbours, or the gate chirps
        gain = (gain + np.roll(gain, 1, axis) + np.roll(gain, -1, axis)) / 3
    return istft(frames * gain, RATE, nperseg=2048)[1][:len(samples)].astype(np.float32)


def envelope(samples, window):
    """Loudness around every sample."""
    size = max(1, int(RATE * window))
    total = np.concatenate([[0.0], np.cumsum(np.pad(samples.astype(np.float64) ** 2, (size // 2, size - size // 2)))])
    return np.sqrt(np.maximum(total[size:size + len(samples)] - total[:len(samples)], 0) / size)


def hits(samples, longest, apart):
    """(start, end) of every separate sound: from just before it rises until it has died away."""
    level = envelope(samples, 0.008)
    floor, top = np.percentile(level, 10), np.percentile(level, 99.5)
    on, off = max(floor * 4, top * 0.12), max(floor * 2, top * 0.035)
    above = level >= on
    rises = np.flatnonzero(above & ~np.concatenate([[False], above[:-1]]))
    silence = int(RATE * 0.04)
    quiet = np.concatenate([[0], np.cumsum(level < off)])
    over = np.flatnonzero(quiet[silence:] - quiet[:-silence] == silence) + silence
    found, free = [], 0
    for rise in rises:
        if rise < free:
            continue
        before = np.flatnonzero(level[max(0, rise - int(RATE * 0.025)):rise] < off)
        start = max(0, rise - int(RATE * 0.025)) + (before[-1] if len(before) else 0)
        later = over[over > rise]
        end = min(later[0] if len(later) else len(samples), start + int(RATE * longest), len(samples))
        found.append((start, end))
        free = max(end, start + int(RATE * apart))
    return found


def looped(stretch):
    """A stretch that goes round without a seam: its end fades into its beginning."""
    fade = min(int(RATE * 0.8), len(stretch) // 3)
    loop = stretch[:-fade].copy()
    rise = np.sqrt(np.linspace(0, 1, fade))
    loop[:fade] = stretch[:fade] * rise + stretch[-fade:] * rise[::-1]
    gain = 10 ** (BED_LOUDNESS / 20) / max(np.sqrt(np.mean(loop ** 2)), 1e-6)
    return loop * min(gain, 10 ** (CEILING / 20) / max(np.abs(loop).max(), 1e-6))


def cut(samples, how):
    """The takes of one recording. `spans` are the stretches (seconds) to use: they keep spoken slates out."""
    spans = [samples[int(RATE * a):int(RATE * b)] for a, b in how.get("spans", [(0, len(samples) / RATE)])]
    mode, longest, count = how.get("mode", "hits"), how.get("long", 0.45), how.get("takes", TAKES)
    if mode == "bed":
        return [looped(spans[0])]
    fade_in, fade_out = how.get("fade", (0.002, 0.04))
    if mode == "whole":     # one take per stretch, from its first sound on
        takes = []
        for stretch in spans:
            loud = np.flatnonzero(np.abs(stretch) > np.abs(stretch).max() * 0.1)
            if len(loud):
                first = max(0, loud[0] - int(RATE * 0.01))
                takes.append(finish(stretch[first:min(len(stretch), first + int(RATE * longest))],
                                    fade_in, fade_out))
        return takes
    if mode == "slices":    # a sound that does not stop (pouring, sliding): equal pieces of its louder stretches
        size = int(RATE * longest)
        pieces = [stretch[at:at + size] for stretch in spans for at in range(0, len(stretch) - size + 1, size)]
        if not pieces:
            return []
        power = [np.sqrt(np.mean(piece ** 2)) for piece in pieces]
        pieces = [piece for piece, own in zip(pieces, power) if own >= np.median(power) * 0.6]
        # From its first grain on, or it would answer late.
        pieces = [piece[max(0, min(np.argmax(np.abs(piece) > np.abs(piece).max() * 0.12) - int(RATE * 0.01),
                                   len(piece) - int(RATE * 0.15))):] for piece in pieces]
        return [finish(piece, *how.get("fade", (0.012, 0.07))) for piece in spread(pieces, count)]
    found = [stretch[a:b] for stretch in spans
             for a, b in hits(stretch, longest, how.get("apart", 0.12)) if b - a > RATE * how.get("short", 0.07)]
    if not found:
        return []
    middle = np.median([np.abs(piece).max() for piece in found])
    return [finish(piece, fade_in, fade_out)
            for piece in spread([p for p in found if np.abs(p).max() >= middle * 0.45], count)]


def spread(pieces, count):
    """`count` of them, from all along the recording."""
    if len(pieces) <= count:
        return pieces
    return [pieces[int(i)] for i in np.linspace(0, len(pieces) - 1, count)]


def finish(take, fade_in=0.002, fade_out=0.04):
    """Soft edges, and every take as loud as the next."""
    take = take.copy()
    a, b = min(int(RATE * fade_in), len(take) // 3), min(int(RATE * fade_out), len(take) // 3)
    take[:a] *= np.linspace(0, 1, a)
    take[len(take) - b:] *= np.linspace(1, 0, b) ** 2
    gain = 10 ** (LOUDNESS / 20) / max(envelope(take, 0.03).max(), 1e-6)
    return take * min(gain, 10 ** (CEILING / 20) / max(np.abs(take).max(), 1e-6))


def ogg(take):
    held = io.BytesIO()
    with sf.SoundFile(held, "w", RATE, 1, format="OGG", subtype="VORBIS") as made:
        # In pieces: libsndfile's Vorbis writer can overflow its stack on a long take given at once.
        for at in range(0, len(take), 4096):
            made.write(take[at:at + 4096].astype(np.float32))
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
                for x, part in enumerate(np.array_split(np.abs(take), wide - 6)):
                    tall = int(part.max() * 14) if len(part) else 0
                    draw.line((x0 + x, top + 28 - tall, x0 + x, top + 28 + tall), fill=(60, 120, 70))
                size = np.abs(stft(take, RATE, nperseg=1024, noverlap=768)[2])
                bins = np.unique(np.geomspace(2, len(size) - 1, 46).astype(int))
                level = np.clip((20 * np.log10(size[bins][::-1] + 1e-9) + 90) / 70, 0, 1)
                picture.paste(Image.fromarray((level * 255).astype(np.uint8)).resize((wide - 6, 46)), (x0, top + 44))
                draw.text((x0, top + 2), f"{len(take) / RATE:.2f}s", fill=(100, 100, 100))
        picture.save(folder / f"sheet_{page // rows:02}.png")


def config_from(path):
    sys.dont_write_bytecode = True     # no __pycache__ beside the project's recordings.py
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


def takes_of(name, source, folder, loaded):
    """The takes of one choice. `loaded` keeps every file that was read, for the next choice from it."""
    _, _, files, how = source
    found = []
    for file in files:
        path = folder / file
        if not path.exists():
            raise SystemExit(f"PROBLEM: {name}: no file {path}")
        key = (path, how.get("highpass", RUMBLE), bool(how.get("clean")))
        if key not in loaded:
            samples = load(path, key[1])
            loaded[key] = hush(samples) if key[2] else samples
        if "own" in how:
            found += [finish(loaded[key][int(RATE * a):int(RATE * b)]) for a, b in how["own"]]
        else:
            found += cut(loaded[key], how)
    if not found:
        raise SystemExit(f"PROBLEM: {name}: no takes found in {files}")
    return found if "own" in how else spread(found, how.get("takes", TAKES))


def start_from_applied(groups, applied):
    """Puts the mix that is in the game on the cards, the owner's added layers included. Returns its stamp: a
    browser that kept another mix is shown this one and offered its own."""
    if not applied.exists():
        return ""
    raw = applied.read_bytes()
    sounds = {sound["id"]: sound for group in groups for sound in group["sounds"]}
    for key, own in json.loads(raw)["sounds"].items():
        card, part = key.split(".", 1)
        if card not in sounds:
            continue
        layers = sounds[card]["layers"]
        layer = next((one for one in layers if one["id"] == part), None)
        if layer is None:
            layer = {"id": part, "title": own.get("title", "Extra"), "role": own.get("role", "hit"), "options": [],
                     "extra": True}
            layers.append(layer)
        layer.update(choice="" if own["recording"] == "off" else own["recording"], volume=own["volume"],
                     eq=own["eq_db"], delay=own.get("delay_ms", 0))
    return hashlib.sha1(raw).hexdigest()[:12]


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
    sounds = [sound for group in config.LAYOUT for sound in group["sounds"]]
    layers = [(sound, layer) for sound in sounds for layer in sound["layers"]]
    used = {choice for _, layer in layers for choice in layer["options"]}
    missing = used - set(config.SOURCES)
    if missing:
        raise SystemExit(f"PROBLEM: the cards offer recordings that have no source: {sorted(missing)}")
    for sound, layer in layers:
        if len(layer["options"]) < CHOICES:
            print(f"WARNING: {sound['id']}.{layer['id']} offers {len(layer['options'])} recordings (wants {CHOICES})")
    rewards = getattr(config, "REWARDS", {})
    unknown = (set(rewards) | set(rewards.values())) - {sound["id"] for sound in sounds}
    if unknown:
        raise SystemExit(f"PROBLEM: REWARDS names sounds that do not exist: {sorted(unknown)}")

    folder = a.config.resolve().parent
    takes, options, loaded = {}, {}, {}
    # Every recording is in the page, used by a card or not: the owner can send any of them to any layer.
    for name, source in with_own_files(config, folder).items():
        takes[name] = takes_of(name, source, folder, loaded)
        options[name] = {"label": source[0], "source": source[1], "takes": [ogg(take) for take in takes[name]]}

    applied_file = a.applied or folder / "current_mix.json"
    stamp = start_from_applied(config.LAYOUT, applied_file)
    applied = json.loads(applied_file.read_bytes()) if applied_file.exists() else {}
    data = {"title": config.TITLE, "options": options, "groups": config.LAYOUT, "rewards": rewards,
            "speeds": getattr(config, "SPEEDS", [["Normal", 1]]),
            "timing": getattr(config, "TIMING", {"hold": 0.15, "tap": 0.07}), "stamp": stamp,
            "game": a.game or getattr(config, "GAME", None), "wide": getattr(config, "WIDE", False),
            "master": applied.get("max_volume", 80), "rise": applied.get("pitch_climbs_while_digging", False),
            "settings": applied.get("settings", {}),
            # Optional: a JSON file with the game's list of settings, so the board shows them without the game.
            "schema": json.loads((folder / config.SCHEMA).read_text(encoding="utf-8")) if hasattr(config, "SCHEMA") else []}
    held = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")     # or a label could end the script
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(a.template.read_text(encoding="utf-8").replace("/*DATA*/null", held), encoding="utf-8")
    if a.sheet:
        sheet(takes, a.sheet)
    for name, found in takes.items():
        print(f"{name:28} {len(found)} takes  {min(map(len, found)) / RATE:.2f}-{max(map(len, found)) / RATE:.2f} s")
    print(f"{a.out}: {a.out.stat().st_size / 1e6:.1f} MB, {len(options)} recordings")


if __name__ == "__main__":
    main()
