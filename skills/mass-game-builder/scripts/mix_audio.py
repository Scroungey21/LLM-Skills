#!/usr/bin/env python3
"""mix_audio.py - The signal work of the sound lab: cutting recordings into takes, levels, shaping, the equaliser.

WHAT:      rumble cut, a light hiss cut where asked, hits found and trimmed, every take brought to one loudness
           (K-weighted as in ITU-R BS.1770: the loudest 100 ms of a hit, as references/audio.md says), then pitch,
           trim, fade and the 20-band equaliser. Nothing is synthesised.
TALKS TO:  make_mix_board.py (builds the board) and apply_mix.py (builds the game's files). The page does the same
           shaping, equaliser and level measure in assets/templates/mix_board_sound.js: keep the two alike.
EDIT HERE: the numbers below.
needs: ffmpeg on PATH; pip install numpy scipy soundfile
"""
import io
import subprocess
from fractions import Fraction

import numpy as np
import soundfile as sf
from scipy.signal import istft, lfilter, resample_poly, sosfilt, stft

RATE = 44100
RUMBLE = 35             # Hz: cut below this unless a source says otherwise; the page's equaliser starts at 31
CEILING = -1.5          # dB: no sample above this
TAKES = 8               # most takes kept from one recording
RING = 0.08             # seconds added to a take so that the equaliser can ring out
# Kind of level -> (window in seconds, None for the whole take; target in dB). -19.5 here is as loud as hits
# were before the measure was K-weighted.
LEVELS = {"hit": (0.1, -19.5), "bed": (None, -26.0), "track": (None, -22.0), "line": (0.4, -19.0)}
# A mix the owner tuned before the level was K-weighted keeps this measure, or their volumes would move.
OLD_LEVELS = {"hit": (0.03, -17.0), "bed": (None, -26.0), "track": (None, -22.0), "line": (0.4, -19.0)}
FREQS = [31, 44, 62, 87, 120, 170, 240, 330, 460, 630, 880, 1200, 1700, 2400, 3400, 4700, 6600, 9200, 13000, 18000]
Q = 2.9
DEFAULT_LONG = {"line": 60.0, "track": 900.0}

old_levels = False      # set by the scripts from the mix that is in the game


def decibels(value):
    return 20 * np.log10(max(float(value), 1e-9))


def load(path, highpass, channels=1):
    """Samples at 44.1 kHz, with the rumble under `highpass` Hz taken off. Mono, or (samples, 2)."""
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(channels), "-ar", str(RATE),
               "-af", f"highpass=f={highpass}", "-f", "f32le", "-"]
    made = np.frombuffer(subprocess.run(command, capture_output=True, check=True).stdout, np.float32).copy()
    return made if channels == 1 else made.reshape(-1, channels)


def clipped(path):
    """True when the file holds a run of 4 or more samples at or above 0.98 full scale (references/audio.md)."""
    try:
        samples = sf.read(path, dtype="float32", always_2d=True)[0]
    except sf.LibsndfileError:     # a format only ffmpeg reads
        command = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-f", "f32le", "-"]
        made = subprocess.run(command, capture_output=True, check=True).stdout
        samples = np.frombuffer(made, np.float32).reshape(-1, 1)
    loud = np.abs(samples) >= 0.98
    return bool((loud[:-3] & loud[1:-2] & loud[2:-1] & loud[3:]).any())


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
    """Level around every sample."""
    size = max(1, int(RATE * window))
    total = np.concatenate([[0.0], np.cumsum(np.pad(samples.astype(np.float64) ** 2, (size // 2, size - size // 2)))])
    return np.sqrt(np.maximum(total[size:size + len(samples)] - total[:len(samples)], 0) / size)


def weighted(samples):
    """The K-weighting of ITU-R BS.1770: a high shelf, then a high-pass, at the rate of the samples."""
    k = np.tan(np.pi * 1681.974450955533 / RATE)
    q, high = 0.7071752369554196, 10 ** (3.999843853973347 / 20)
    band = high ** 0.4996667741545416
    shelf = [high + band * k / q + k * k, 2 * (k * k - high), high - band * k / q + k * k,
             1 + k / q + k * k, 2 * (k * k - 1), 1 - k / q + k * k]
    k = np.tan(np.pi * 38.13547087602444 / RATE)
    q = 0.5003270373238773
    top = 1 + k / q + k * k
    low = [1, -2, 1, 1, 2 * (k * k - 1) / top, (1 - k / q + k * k) / top]
    first = lfilter(np.array(shelf[:3]) / shelf[3], np.array(shelf[3:]) / shelf[3], samples, axis=0)
    return lfilter(low[:3], low[3:], first, axis=0)


def loudness(take, kind="hit"):
    """How loud a take is, in dB: the loudest window of its kind, the channels added."""
    window = (OLD_LEVELS if old_levels else LEVELS)[kind][0]
    signal = take if old_levels else weighted(take)
    power = np.atleast_2d(signal.T) ** 2
    power = power.sum(axis=0)
    size = len(power) if window is None else max(1, int(RATE * window))
    total = np.concatenate([[0.0], np.cumsum(power)])
    if size < len(power):
        most = (total[size:] - total[:-size]).max() / size
    else:   # shorter than the window: the silence around it counts, as the ear hears a click as quiet
        most = total[-1] / size
    return 10 * np.log10(max(most, 1e-12))


def levelled(take, kind):
    """The take at its kind's loudness, or lower where a peak would pass the ceiling."""
    target = (OLD_LEVELS if old_levels else LEVELS)[kind][1]
    gain = 10 ** ((target - loudness(take, kind)) / 20)
    return take * min(gain, 10 ** (CEILING / 20) / max(np.abs(take).max(), 1e-6))


def faded(take, fade_in, fade_out):
    """Soft edges (seconds)."""
    take = take.copy()
    a, b = min(int(RATE * fade_in), len(take) // 3), min(int(RATE * fade_out), len(take) // 3)
    shape = (-1, *[1] * (take.ndim - 1))
    take[:a] *= np.linspace(0, 1, a).reshape(shape)
    take[len(take) - b:] *= (np.linspace(1, 0, b) ** 2).reshape(shape)
    return take


def finish(take, fade_in=0.002, fade_out=0.04, kind="hit"):
    """Soft edges, and every take as loud as the next."""
    return levelled(faded(take, fade_in, fade_out), kind)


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


def sounding(take, share=0.02):
    """The take without the silence before and after it."""
    size = np.abs(take) if take.ndim == 1 else np.abs(take).max(axis=1)
    loud = np.flatnonzero(size > size.max() * share)
    if not len(loud):
        return take[:0]
    return take[max(0, loud[0] - int(RATE * 0.01)):loud[-1] + int(RATE * 0.05)]


def looped(stretch):
    """A stretch that goes round without a seam: its end fades into its beginning."""
    fade = min(int(RATE * 0.8), len(stretch) // 3)
    loop = stretch[:-fade].copy()
    rise = np.sqrt(np.linspace(0, 1, fade)).reshape(-1, *[1] * (stretch.ndim - 1))
    loop[:fade] = stretch[:fade] * rise + stretch[-fade:] * rise[::-1]
    return levelled(loop, "bed")


def spread(pieces, count):
    """`count` of them, from all along the recording."""
    if len(pieces) <= count:
        return pieces
    return [pieces[int(i)] for i in np.linspace(0, len(pieces) - 1, count)]


def cut(samples, how):
    """The takes of one recording. `spans` are the stretches (seconds) to use: they keep spoken slates out."""
    spans = [samples[int(RATE * a):int(RATE * b)] for a, b in how.get("spans", [(0, len(samples) / RATE)])]
    mode, count = how.get("mode", "hits"), how.get("takes", TAKES)
    longest = how.get("long", DEFAULT_LONG.get(mode, 0.45))
    if mode == "bed":
        return [looped(spans[0])]
    if mode in ("track", "line"):   # music, or a spoken line: one take for each span, nothing cut out of it
        fade_in, fade_out = how.get("fade", (0.005, 0.05))
        found = [sounding(stretch)[:int(RATE * longest)] for stretch in spans]
        return [finish(take, fade_in, fade_out, mode) for take in found if len(take)]
    fade_in, fade_out = how.get("fade", (0.002, 0.04))
    if mode == "whole":     # one take per stretch, from its first sound on
        takes = []
        for stretch in spans:
            loud = np.flatnonzero(np.abs(stretch) > np.abs(stretch).max() * 0.1)
            if len(loud):
                first = max(0, loud[0] - int(RATE * 0.01))
                takes.append(finish(stretch[first:min(len(stretch), first + int(RATE * longest))], fade_in, fade_out))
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


def shaped(take, state):
    """A layer's own cut, pitch and fades on one take, as mix_board_sound.js does them."""
    start, end = int(RATE * state.get("start_ms", 0) / 1000), int(RATE * state.get("end_ms", 0) / 1000)
    take = take[min(start, max(0, len(take) - 64)):]
    take = take[:max(64, len(take) - end)]
    pitch = state.get("pitch", 0)
    if pitch:
        ratio = Fraction(2 ** (-pitch / 12)).limit_denominator(400)
        take = resample_poly(take, ratio.numerator, ratio.denominator, axis=0)
    a = min(int(RATE * state.get("fade_in_ms", 0) / 1000), len(take))
    b = min(int(RATE * state.get("fade_out_ms", 0) / 1000), len(take))
    if a or b:
        take = take.copy()
        shape = (-1, *[1] * (take.ndim - 1))
        take[:a] *= np.linspace(0, 1, a).reshape(shape)
        take[len(take) - b:] *= np.linspace(1, 0, b).reshape(shape)
    return take.astype(np.float64)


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


def equalised(take, eq, loops):
    sections = peaking(eq)
    if not len(sections):
        return take.astype(np.float64)
    if loops:       # filtered twice round, so that the end meets the beginning
        return sosfilt(sections, np.concatenate([take, take]), axis=0)[len(take):]
    silence = np.zeros((int(RATE * RING), *take.shape[1:]))
    made = sosfilt(sections, np.concatenate([take, silence]), axis=0)
    fade = int(RATE * 0.02)
    made[-fade:] *= np.linspace(1, 0, fade).reshape(-1, *[1] * (take.ndim - 1))
    return made


def written(take, path):
    """A take as a file: OGG Vorbis or 16 bit WAV, by the path's ending. `path` may be a buffer: OGG then."""
    if isinstance(path, io.BytesIO) or path.suffix == ".ogg":
        channels = 1 if take.ndim == 1 else take.shape[1]
        with sf.SoundFile(path, "w", RATE, channels, format="OGG", subtype="VORBIS") as made:
            # In pieces: libsndfile's Vorbis writer can overflow its stack on a long take given at once.
            for at in range(0, len(take), 4096):
                made.write(take[at:at + 4096].astype(np.float32))
    else:
        sf.write(path, take, RATE, subtype="PCM_16")
