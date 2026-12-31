#!/usr/bin/env python3
"""Take apart a song or a video tutorial for an agent that cannot hear. Local files only; needs numpy and FFmpeg."""
import argparse
import itertools
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

# Keeps a playlist disguised as media from reaching the network.
INPUT_GUARD = ["-protocol_whitelist", "file,pipe"]
RATE = 48000
PITCH_RATE = 24000
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
BANDS = [20, 60, 120, 500, 2000, 6000, 20000]
BAND_NAMES = ["20-60", "60-120", "120-500", "500-2k", "2k-6k", "6k-20k"]
MAJOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
MINOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]


class Problem(Exception):
    pass


def run(command, data=None):
    feed = {"stdin": subprocess.DEVNULL} if data is None else {"input": data}
    done = subprocess.run(command, capture_output=True, timeout=600, check=False, **feed)
    if done.returncode:
        lines = done.stderr.decode("utf-8", "replace").strip().splitlines()
        # At -v error the first line names the cause; the last only says that nothing was written.
        raise Problem(f"{command[0]} failed: {lines[0][:200] if lines else done.returncode}")
    return done


def probe(path):
    """(duration in seconds, audio stream or None, True when there is moving video)."""
    out = run(["ffprobe", "-v", "error", *INPUT_GUARD, "-show_entries",
               "stream=codec_type,channels:stream_disposition=attached_pic:format=duration", "-of", "json", path]).stdout
    data = json.loads(out.decode("utf-8", "replace") or "{}")
    streams = data.get("streams", [])
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    video = any(s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic") for s in streams)
    try:
        return float(data["format"]["duration"]), audio, video
    except (KeyError, ValueError):
        return 0.0, audio, video


def source(path, start=0.0, end=None):
    length = [] if end is None else ["-t", f"{end - start:.6f}"]
    return ["-ss", f"{start:.6f}", *length, *INPUT_GUARD, "-i", path]


def time_range(args):
    """(from, to, whole duration); `to` is None when nothing says where the file ends."""
    duration, _, _ = probe(args.path)
    start = args.start or 0.0
    end = args.end if args.end is not None else duration or None
    if end is not None and duration:
        end = min(end, duration)
    if start < 0 or (end is not None and end <= start):
        raise Problem(f"empty time range: --from {start:g} --to {end:g} (the file lasts {duration:.2f} s)")
    return start, end, duration


def load(path, start=0.0, end=None, rate=RATE):
    """Samples as (n, channels), at most two channels."""
    audio = probe(path)[1]
    if not audio:
        raise Problem(f"no audio in {path}")
    channels = min(int(audio.get("channels") or 1), 2)
    out = run(["ffmpeg", "-v", "error", "-nostdin", *source(path, start, end), "-map", "0:a:0",
               "-ac", str(channels), "-ar", str(rate), "-f", "f32le", "-"]).stdout
    if not out:
        raise Problem("no audio in that time range")
    return np.nan_to_num(np.frombuffer(out, dtype="<f4")).reshape(-1, channels)


def spectra(x, size, hop, window):
    """Magnitude spectra, a block at a time so that a long song fits in memory."""
    x = np.pad(x, (0, max(size - len(x), hop)))
    rows = np.lib.stride_tricks.sliding_window_view(x, size)[::hop]
    for i in range(0, len(rows), 1000):
        yield np.abs(np.fft.rfft(rows[i:i + 1000] * window))


def spectral_peaks(mag, floor_db):
    """(bin with fraction, magnitude) of the local maxima of one spectrum, above the floor."""
    middle = mag[1:-1]
    k = np.flatnonzero((middle > mag[:-2]) & (middle >= mag[2:]) & (middle > mag.max() * 10 ** (floor_db / 20))) + 1
    a, b, c = (np.log(mag[k + d] + 1e-12) for d in (-1, 0, 1))
    bend = a - 2 * b + c
    return k + np.where(bend < 0, 0.5 * (a - c) / np.where(bend < 0, bend, 1), 0), mag[k]


def midi_of(hz):
    return 69 + 12 * np.log2(hz / 440)


def hz_of(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def name(midi, cents=False):
    near = int(np.rint(midi))
    text = f"{NOTES[near % 12]}{near // 12 - 1}"
    return f"{text} {round((midi - near) * 100):+d}c" if cents else text


def db(value):
    return round(20 * math.log10(value), 1) if value > 1e-9 else None


def show(value, spec=".1f"):
    return "silent" if value is None else format(value, spec)


# measure

def loudness(path, start, end):
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", *source(path, start, end), "-map", "0:a:0",
               "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"]).stderr.decode("utf-8", "replace")
    summary = log.partition("Summary:")[2]

    def value(pattern):
        match = re.search(pattern, summary)
        return float(match.group(1)) if match else None

    integrated = value(r"\bI:\s*(-?[\d.]+) LUFS")
    return integrated if integrated is not None and integrated > -69.9 else None, value(r"Peak:\s*(-?[\d.]+) dBFS")


def onset_strength(x):
    """How much the log spectrum rises in each of eight bands, RATE / 256 times a second."""
    flux, last = [], None
    for mag in spectra(np.pad(x, (512, 512)), 1024, 256, np.hanning(1024)):
        level = np.log1p(10 * mag)
        rise = np.maximum(np.diff(level, axis=0, prepend=level[:1] if last is None else last), 0)
        flux.append(np.add.reduceat(rise, [0, 3, 6, 12, 24, 48, 96, 192], axis=1))
        last = level[-1:]
    bands = []
    for env in np.concatenate(flux).T:
        env = np.maximum(env - np.convolve(env, np.ones(95) / 95, "same")[:len(env)], 0)
        bands.append(np.convolve(env, [0.25, 0.5, 0.25], "same"))
    return bands, RATE / 256


def tempo(x):
    """Autocorrelation of the onsets, scored at 1, 2, 4 and 8 beats, then sharpened on as many beats as fit."""
    if len(x) < 3 * RATE:
        return None
    bands, fps = onset_strength(x)
    n = len(bands[0])
    # Each band counts the same, so a loud snare does not hide the kick. A band without real onsets stays out.
    curves = [np.fft.irfft(np.abs(np.fft.rfft(env - env.mean(), 2 * n)) ** 2)[:n] / np.arange(n, 0, -1)
              for env in bands if np.percentile(env, 99) > 2]
    if not curves:
        return None
    ac = np.mean([curve / curve[0] for curve in curves], axis=0)
    bpm = np.arange(60, 200.05, 0.1)
    beats = np.outer(60 * fps / bpm, [1, 2, 4, 8])
    values = np.where(beats < 0.7 * n, np.interp(beats, np.arange(n), ac), np.nan)
    score = np.nanmean(values, axis=1)
    weighted = score * np.exp(-0.5 * (np.log2(bpm / 125) / 0.9) ** 2)
    best = int(np.argmax(weighted))
    if score[best] <= 0.05:
        return None
    tops = [i for i in range(1, len(bpm) - 1) if weighted[i - 1] <= weighted[i] > weighted[i + 1]]
    others = [i for i in tops if all(abs(bpm[i] / (bpm[best] * m) - 1) > 0.04 for m in (0.5, 1, 2))]
    second = max(others, key=lambda i: weighted[i], default=None)
    period = 60 * fps / bpm[best]
    for count in (1, 2, 4, 8, 16, 32):
        lag, reach = count * period, max(3, int(0.08 * period))
        if lag + reach >= 0.7 * n:
            break
        low = int(lag) - reach
        i = low + int(np.argmax(ac[low:int(lag) + reach + 1]))
        bend = ac[i - 1] - 2 * ac[i] + ac[i + 1]
        if bend >= 0 or abs(i - lag) >= reach:
            break
        period = (i + 0.5 * (ac[i - 1] - ac[i + 1]) / bend) / count
    found = 60 * fps / period
    return {"bpm": round(found, 2), "half": round(found / 2, 2), "double": round(found * 2, 2),
            "runner_up": None if second is None else round(float(bpm[second]), 1),
            "beat_s": round(60 / found, 4), "sixteenth_s": round(15 / found, 4),
            "sure": "clear" if score[best] > 0.3 else "a guess"}


def key(x):
    """Chroma of the peaks of 50-2000 Hz against the Krumhansl profiles, plus the notes the bass holds: relatives and
    fifth neighbours share nearly all their notes, so the profile alone cannot settle which of them it is."""
    size = 16384
    pitches, weights, lows = [], [], []
    for block in spectra(x, size, 4096, np.hanning(size)):
        for mag in block:
            k, height = spectral_peaks(mag[:200 * size // RATE], -40)
            keep = (k >= 25 * size / RATE) & (k < 130 * size / RATE)
            lows.append(max(zip(height[keep], k[keep] * RATE / size), default=(0, 0)))
            if mag.max() < 1:
                continue
            k, height = spectral_peaks(mag, -30)
            hz = k * RATE / size
            keep = (hz >= 50) & (hz <= 2000)
            pitches.append(midi_of(hz[keep]))
            weights.append(height[keep])
    if not pitches or not sum(w.sum() for w in weights):
        return None
    pitch, weight = np.concatenate(pitches), np.concatenate(weights)
    tuning = float(np.angle(np.sum(weight * np.exp(2j * np.pi * pitch))) / (2 * np.pi))
    chroma = np.bincount(np.round(pitch - tuning).astype(int) % 12, weight, minlength=12)
    chroma /= chroma.max()

    # A bass note counts when it is within 26 dB of the loudest one and stays for three steps (about 0.25 s).
    floor = max(0.05 * max(height for height, _ in lows), 0.00025 * size)
    held, first, total = np.zeros(12), None, 0
    for note, steps in itertools.groupby(round(float(midi_of(hz)) - tuning) if height > floor else None
                                         for height, hz in lows):
        steps = len(list(steps))
        if note is not None and steps >= 3:
            first = note % 12 if first is None else first
            held[note % 12] += steps
            total += steps
    held /= max(total, 1)

    keys = []
    for mode, profile, shift in (("major", MAJOR, 0), ("minor", MINOR, 3)):
        for root in range(12):
            fit = float(np.corrcoef(chroma, np.roll(profile, root))[0, 1])
            keys.append((fit + 0.3 * held[root] + 0.1 * (root == first), fit, (root + shift) % 12, root,
                         f"{NOTES[root]} {mode}"))
    keys.sort(reverse=True)
    score, fit, signature, root, _ = keys[0]
    # Related: at most one note of the scale differs (the relative, the keys a fifth away and their relatives).
    close = [k for k in keys[1:] if k[0] > score - (0.15 if (k[2] - signature) % 12 in (0, 5, 7) else 0.08)]
    plain = max(keys, key=lambda k: k[1])
    why = (f"{' and '.join(k[4] for k in close[:2])} cannot be ruled out" if close else
           f"the notes alone say {plain[4]}, the bass moves it" if fit < plain[1] else
           "the notes fit no key well" if fit < 0.6 else
           "no steady bass note to confirm it" if not total else
           "the bass is mostly on another note" if held[root] < held.max() else "")
    sets = sorted(((float(chroma[(start + np.array([0, 2, 4, 5, 7, 9, 11])) % 12].sum() / chroma.sum()), start)
                   for start in range(12)), reverse=True)
    return {"best": [{"key": k[4], "score": round(float(k[0]), 2), "correlation": round(k[1], 2)} for k in keys[:3]],
            "sure": "a guess" if why else "fairly clear", "why": why,
            "scales": [{"notes": " ".join(NOTES[(start + i) % 12] for i in (0, 2, 4, 5, 7, 9, 11)),
                        "share": round(share, 2)} for share, start in sets[:2]],
            "bass": {NOTES[i]: round(float(held[i]), 2) for i in np.argsort(-held, kind="stable") if held[i]},
            "first_bass": None if first is None else NOTES[first],
            "tuning_cents": round(tuning * 100),
            "chroma": {note: round(float(v), 2) for note, v in zip(NOTES, chroma)}}


def band_shares(part):
    size = min(4096, len(part))
    window = np.hanning(size)
    power = 0
    for channel in part.T:
        for mag in spectra(channel, size, max(size // 2, 1), window):
            power = power + (mag ** 2).sum(axis=0)
    hz = np.fft.rfftfreq(size, 1 / RATE)
    sums = [float(power[(hz >= low) & (hz < high)].sum()) for low, high in itertools.pairwise(BANDS)]
    total = sum(sums)
    return [round(100 * s / total) if total > 1e-9 else 0 for s in sums]


def strongest_bass(mono):
    """The strongest spectral peak of 20-130 Hz, or None when nothing there is above -60 dBFS."""
    window = np.hanning(len(mono))
    size = 1 << (len(mono) * 4).bit_length()
    mag = np.abs(np.fft.rfft(mono * window, size))[:int(200 * size / RATE)]
    k, height = spectral_peaks(mag, -40)
    hz = k * RATE / size
    keep = (hz >= 20) & (hz < 130) & (2 * height / window.sum() > 0.001)
    if not keep.any():
        return None
    found = float(hz[keep][np.argmax(height[keep])])
    return {"hz": round(found, 1), "note": name(midi_of(found))}


def cmd_measure(args):
    start, end, _ = time_range(args)
    if args.step < 0.05:
        raise Problem("--step must be at least 0.05 s")
    x = load(args.path, start, end)
    mono = x.mean(axis=1)
    lufs, peak = loudness(args.path, start, end)
    rows, size = [], int(args.step * RATE)
    for first in range(0, len(x), size):
        part = x[first:first + size]
        if len(part) < 0.05 * RATE:
            break
        width = 0.0
        if x.shape[1] == 2:
            mid, side = (np.sqrt(np.mean((part[:, 0] + s * part[:, 1]) ** 2)) / 2 for s in (1, -1))
            width = round(min(float(side / max(mid, 1e-9)), 99.0), 2)
        rows.append({"time": round(start + first / RATE, 2), "rms_db": db(float(np.sqrt(np.mean(part ** 2)))),
                     "width": width, "bands_percent": band_shares(part), "bass": strongest_bass(part.mean(axis=1))})
    data = {"file": args.file, "from": round(start, 2), "to": round(start + len(x) / RATE, 2), "channels": x.shape[1],
            "lufs": lufs, "true_peak_dbtp": peak, "tempo": tempo(mono), "key": key(mono), "rows": rows}

    lines = [f"{args.file}  {data['from']:.2f}-{data['to']:.2f} s  {'mono' if x.shape[1] == 1 else 'stereo'}",
             (f"loudness {'n/a (too short or quiet)' if lufs is None else f'{lufs:.1f} LUFS'} integrated, "
              f"true peak {'n/a' if peak is None else f'{peak:.1f} dBTP'}")]
    t = data["tempo"]
    lines.append("tempo n/a (under 3 s or no steady onsets)" if not t else
                 f"tempo {t['bpm']:.1f} BPM ({t['sure']}): beat {t['beat_s']:.3f} s, sixteenth {t['sixteenth_s']:.3f} s; "
                 f"half {t['half']:.1f} or double {t['double']:.1f} are possible; runner-up {show(t['runner_up'])}")
    k = data["key"]
    if not k:
        lines.append("key n/a (no tones found)")
    else:
        best = " | ".join(f"{b['key']} {b['score']:.2f} (notes alone {b['correlation']:.2f})" for b in k["best"])
        sure = f"{k['sure']}: {k['why']}" if k["why"] else k["sure"]
        lines.append(f"key ({sure}): {best}  tuning {k['tuning_cents']:+d} cents")
        lines.append("scale notes that fit best: " + "; next: ".join(
            f"{s['notes']} ({100 * s['share']:.0f} % of the tone energy)" for s in k["scales"]))
        held = ", ".join(f"{note} {100 * share:.0f} %" for note, share in k["bass"].items())
        lines.append(f"bass notes held under 130 Hz: {held} (share of their time); first heard {k['first_bass']}"
                     if held else "bass notes held under 130 Hz: none")
        lines.append("chroma " + " ".join(f"{note}:{v:.2f}" for note, v in k["chroma"].items()))
    lines.append(f"{'time':>8} {'rms dB':>7} {'width':>5} " + " ".join(f"{b:>7}" for b in BAND_NAMES)
                 + "  strongest under 130 Hz   (bands: % of energy)")
    for row in rows:
        bass = row["bass"]
        lines.append(f"{row['time']:8.2f} {show(row['rms_db']):>7} {row['width']:5.2f} "
                     + " ".join(f"{p:7d}" for p in row["bands_percent"])
                     + (f"  {bass['hz']:.1f} Hz {bass['note']}" if bass else "  --"))
    emit(args, data, lines)


# hits

def onsets(x, low, high):
    """(seconds, peak dB) of each sharp rise of the level inside the band."""
    pad = RATE // 2
    size = 1 << (len(x) + 2 * pad).bit_length()
    fade = min(len(x), RATE // 100)
    x = np.concatenate([x[:len(x) - fade], x[len(x) - fade:] * np.linspace(1, 0, fade)])  # a cut end is no hit
    spectrum = np.fft.rfft(np.pad(x, (pad, pad)), size)
    hz = np.fft.rfftfreq(size, 1 / RATE)
    soft_low, soft_high = max(8, 0.2 * low), max(8, 0.2 * high)
    ramp = np.clip(np.minimum((hz - low + soft_low) / soft_low, (high + soft_high - hz) / soft_high), 0, 1)
    spectrum *= np.sin(ramp * np.pi / 2) ** 2
    # The analytic envelope has no ripple at the wave's own period, however low the band.
    env = np.hypot(np.fft.irfft(spectrum, size), np.fft.irfft(-1j * spectrum, size))[pad:pad + len(x)]
    env = np.convolve(env, np.ones(240) / 240, "same")[::48]
    if not len(env) or env.max() < 3e-4:
        return []
    gate = env.max() * 10 ** (-30 / 20)
    level = 20 * np.log10(np.maximum(env, gate / 2))
    before = np.pad(level, (30, 0), constant_values=20 * math.log10(gate / 2))
    rise = level - np.lib.stride_tricks.sliding_window_view(before, 31).min(axis=1)
    found = []
    for i in np.flatnonzero((env > gate) & (rise >= 6)):
        if found and i < found[-1][2]:
            continue
        first = max(i - 30, 0)
        dip = first + int(np.argmin(env[first:i + 1]))
        floor = env[dip] if i > 30 else 0.0
        top = env[i:i + 50].max()
        start = dip + int(np.argmax(env[dip:i + 50] >= floor + 0.5 * (top - floor)))
        found.append((start / 1000, db(float(top)), start + 60))
    return [(seconds, peak) for seconds, peak, _ in found]


def cmd_hits(args):
    start, end, _ = time_range(args)
    match = re.fullmatch(r"(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)", args.band)
    low, high = (float(v) for v in match.groups()) if match else (0, 0)
    if not 0 < low < high <= RATE / 2:
        raise Problem("--band takes LO:HI in Hz, for example 40:100")
    if args.bpm is not None and args.bpm <= 0:
        raise Problem("--bpm must be above 0")
    # Read past both ends, so that the cuts themselves are not taken for hits.
    early = max(start - 0.3, 0)
    found = onsets(load(args.path, early, None if end is None else end + 0.3).mean(axis=1), low, high)
    found = [(early + t, peak) for t, peak in found
             if early + t >= start - 0.01 and (end is None or early + t < end)]
    hits = [{"time": round(t, 3), "peak_db": peak} for t, peak in found]
    if args.bpm:
        for hit, (t, _) in zip(hits, found):
            hit["sixteenths"] = round((t - found[0][0]) * args.bpm / 15, 2)
    lines = [(f"{len(hits)} hits in {low:g}-{high:g} Hz (sharp rises only, one under a loud held note can be missed; "
              "times about 5 ms either way, more in a narrow bass band)"),
             f"{'time':>8} {'peak dB':>7}" + (f" {'sixteenths from first':>22}" if args.bpm else "")]
    lines += [f"{h['time']:8.3f} {h['peak_db']:7.1f}" + (f" {h['sixteenths']:22.2f}" if args.bpm else "") for h in hits]
    emit(args, {"band": [low, high], "bpm": args.bpm, "hits": hits}, lines)


# pitch

def track(x, rate, low, high):
    """YIN every 10 ms: MIDI pitch of one voice, NaN where unvoiced; octave blips are pulled back."""
    hop, longest, shortest = rate // 100, int(rate / low) + 1, max(int(rate / high), 2)
    width = max(longest, rate // 40)
    size = width + longest + 2
    count = len(x) // hop
    rows = np.lib.stride_tricks.sliding_window_view(np.pad(x.astype(np.float64), (width // 2, size)), size)[::hop][:count]
    nfft = 1 << (size + width).bit_length()
    curves, loud = [np.empty((0, longest + 2))], []
    for i in range(0, count, 500):
        part = rows[i:i + 500]
        cross = np.fft.irfft(np.conj(np.fft.rfft(part[:, :width], nfft)) * np.fft.rfft(part, nfft), nfft)
        energy = np.pad(np.cumsum(part ** 2, axis=1), ((0, 0), (1, 0)))
        energy = energy[:, width:width + longest + 2] - energy[:, :longest + 2]
        diff = np.maximum(energy[:, :1] + energy - 2 * cross[:, :longest + 2], 0)
        mean = np.cumsum(diff[:, 1:], axis=1) / np.arange(1, longest + 2)
        curves.append(np.pad(diff[:, 1:] / np.maximum(mean, 1e-12), ((0, 0), (1, 0)), constant_values=1))
        loud.append(np.sqrt(energy[:, 0] / width))
    curves = np.concatenate(curves)
    loud = np.concatenate(loud or [np.zeros(0)])
    gate = max(10 ** (-55 / 20), loud.max(initial=0) * 10 ** (-35 / 20))

    def refine(curve, lag):
        a, b, c = curve[lag - 1:lag + 2]
        bend = a - 2 * b + c
        return midi_of(rate / (lag + (0.5 * (a - c) / bend if bend > 0 else 0)))

    midi, weak = np.full((2, count), np.nan)
    for i, curve in enumerate(curves):
        under = np.flatnonzero(curve[shortest:longest] < 0.15)
        if not under.size:  # noise lifts every dip: still the shortest period near the best, not a multiple of it
            part = curve[shortest:longest + 1]
            under = np.flatnonzero(part <= part.min() + 0.05)
        lag = shortest + int(under[0])
        while lag < longest and curve[lag + 1] < curve[lag]:
            lag += 1
        if curve[lag] < 0.45 and loud[i] > gate:
            weak[i] = refine(curve, lag)
            if curve[lag] < 0.25:
                midi[i] = weak[i]
    # A steady stretch of 30 ms grows over weaker dips that carry its pitch on; noise alone starts few of them.
    grown = np.zeros(count, bool)
    for i in range(count - 2):
        if np.ptp(midi[i:i + 3]) < 1:
            grown[i:i + 3] = True
    for step in (1, -1):
        for i in range(count)[::step][1:]:
            if not grown[i] and grown[i - step] and abs(weak[i] - midi[i - step]) < 1:
                midi[i], grown[i] = weak[i], True
    fixed = midi.copy()
    for i in np.flatnonzero(np.isfinite(midi)):
        around = midi[max(i - 5, 0):i + 6]
        middle = np.median(around[np.isfinite(around)])
        if min(abs(abs(midi[i] - middle) - octave) for octave in (12, 19, 24)) < 0.8:
            lag = rate / hz_of(middle)
            first, last = max(int(lag * 0.94), shortest), min(int(lag * 1.06) + 1, longest)
            if first < last:
                near = first + int(np.argmin(curves[i][first:last + 1]))
                if curves[i][near] < 0.45:
                    fixed[i] = refine(curves[i], near)
    return fixed


def held_notes(midi):
    """(first frame, last frame, pitch) of each stretch of 80 ms or more that stays on one note."""
    smooth = midi.copy()
    for i in np.flatnonzero(np.isfinite(midi)):
        around = midi[max(i - 5, 0):i + 6]
        smooth[i] = np.median(around[np.isfinite(around)])
    notes, i = [], 0
    while i < len(midi):
        j, low, high = i, math.inf, -math.inf
        while j < len(midi) and math.isfinite(smooth[j]) and max(high, smooth[j]) - min(low, smooth[j]) <= 0.8:
            low, high, j = min(low, smooth[j]), max(high, smooth[j]), j + 1
        if j - i >= 8 and abs(np.polyfit(np.arange(j - i) / 100, smooth[i:j], 1)[0]) <= 2.5:
            notes.append((i, j - 1, float(np.median(midi[i:j][np.isfinite(midi[i:j])]))))
            i = j
        else:
            i += 1
    return notes


def moves(midi, offset):
    """Changes of a semitone or more between held notes with no silence between them."""
    found, notes = [], held_notes(midi)
    for (a0, a1, a), (b0, b1, b) in itertools.pairwise(notes):
        if abs(b - a) < 0.9 or np.count_nonzero(~np.isfinite(midi[a1:b0 + 1])) > 3:
            continue
        frames = np.arange((a0 + a1) // 2, (b0 + b1) // 2 + 1)
        frames = frames[np.isfinite(midi[frames])]
        done = (midi[frames] - a) / (b - a)
        late = np.flatnonzero(done >= 0.9)
        late = late[late > 0]
        early = np.flatnonzero(done[:late[0]] <= 0.1) if late.size else late
        if not early.size:
            continue
        i, j = early[-1], late[0]
        t10 = np.interp(0.1, done[i:i + 2], frames[i:i + 2])
        t90 = np.interp(0.9, done[j - 1:j + 1], frames[j - 1:j + 1])
        # 10 to 90 % of the way, stretched to the whole way: the ends blur into the held notes.
        found.append({"time": round(offset + float(t10) / 100, 2), "from": name(a), "to": name(b),
                      "semitones": round(b - a, 1), "ms": round(float(t90 - t10) / 0.8 * 10)})
    return found


def pitch_of(path, start, end, low, high):
    """The track of the range, read a little past both ends so that its first and last frames are not lost."""
    early = max(start - 0.1, 0)
    x = load(path, early, None if end is None else end + 0.1, PITCH_RATE).mean(axis=1)
    midi = track(x, PITCH_RATE, low, high)[round((start - early) * 100):]
    return midi if end is None else midi[:math.ceil((end - start) * 100 - 1e-6)]


def cmd_pitch(args):
    start, end, _ = time_range(args)
    if not 20 <= args.low < args.high <= 4000:
        raise Problem("--low and --high must satisfy 20 <= low < high <= 4000 Hz")
    midi = pitch_of(args.path, start, end, args.low, args.high)
    voiced = midi[np.isfinite(midi)]
    data = {"frames": [{"time": round(start + i / 100, 2), "midi": round(float(m), 2) if math.isfinite(m) else None}
                       for i, m in enumerate(midi)],
            "median": None, "range_10_90": None, "slides": moves(midi, start)}
    lines = [f"{start + i / 100:8.2f}  " + (f"{name(m, True):<9} {hz_of(m):7.1f} Hz" if math.isfinite(m) else "--")
             for i, m in enumerate(midi)]
    if voiced.size:
        low, middle, high = np.percentile(voiced, [10, 50, 90])
        data["median"] = {"hz": round(float(hz_of(middle)), 1), "note": name(middle)}
        data["range_10_90"] = {"hz": [round(float(hz_of(v)), 1) for v in (low, high)], "notes": [name(low), name(high)]}
        lines.append(f"median {hz_of(middle):.1f} Hz ({name(middle, True)}), 10-90 % range "
                     f"{hz_of(low):.1f}-{hz_of(high):.1f} Hz ({name(low)} to {name(high)}), "
                     f"{voiced.size} of {len(midi)} frames voiced")
    else:
        lines.append("no voiced frames: no clear single pitch in that range")
    lines.append(f"moves of a semitone or more between held notes: {len(data['slides'])}"
                 " (ms are estimates, under 30 ms is a clean jump; a crushed voice can show small false steps)")
    lines += [f"  {s['time']:.2f} s  {s['from']} -> {s['to']}  {s['semitones']:+.1f} st  about {s['ms']} ms"
              for s in data["slides"]]
    emit(args, data, lines)


# crush

def mirrored(x, centre, f0):
    """Pairs of peaks that are no harmonics of f0 and lie n*f0 either side of an axis: (axis, n)."""
    size = 4096 if f0 < 250 else 2048
    first = max(centre - size // 2, 0)
    part = x[first:first + size]
    k, height = spectral_peaks(np.abs(np.fft.rfft(part * np.blackman(len(part)), size)), -50)
    if not height.size:
        return np.empty(0), np.empty(0, int)
    hz = k * RATE / size
    harmonic = np.round(hz / f0)
    on = (harmonic >= 1) & (harmonic <= 8) & (np.abs(hz - harmonic * f0) < 0.1 * f0)
    if on.any():
        f0 = float(np.average(hz[on] / harmonic[on], weights=height[on]))
    harmonic = np.round(hz / f0)
    # A held sample keeps amplitude x frequency the same for a partial and its copies. A chance pair rarely does.
    level = height * hz
    base = np.array([level[(harmonic == n) & (np.abs(hz - n * f0) < 0.2 * f0)].max(initial=0) for n in range(7)])
    foreign = np.flatnonzero(np.abs(hz - harmonic * f0) > np.minimum(0.2 * f0, np.maximum(20, 0.005 * hz)))
    i, j = (foreign[side] for side in np.triu_indices(len(foreign), 1))
    axis, half = (hz[i] + hz[j]) / 2, (hz[j] - hz[i]) / 2
    n = np.clip(np.round(half / f0).astype(int), 0, 7)
    keep = (n >= 1) & (n <= 6) & (np.abs(half - n * f0) <= 12 + 0.003 * half) & (axis >= 3000) & (axis <= 16000)
    i, j, axis, n = i[keep], j[keep], axis[keep], n[keep]
    keep = np.ones(len(n), bool)
    for side in (i, j):
        keep &= (level[side] < 2 * base[n]) & (level[side] > base[n] / 1.7)
    return axis[keep], n[keep]


def crush(x, midi):
    """Each voiced frame votes for the axes that three or more orders of pairs agree on."""
    grid = np.arange(3000, 16001, 5.0)
    frames = []
    for i in np.flatnonzero(np.isfinite(midi))[::2]:
        f0 = float(hz_of(midi[i]))
        axis, order = mirrored(x, int(i) * RATE // 100, f0)
        marks = np.zeros((6, len(grid)), bool)
        for a, n in zip(axis, order):
            marks[n - 1, np.searchsorted(grid, a - 15):np.searchsorted(grid, a + 15)] = True
        count = marks.sum(axis=0)
        frames.append((f0, axis, np.where(count >= 3, count, 0)))
    result = {"axis_hz": None, "agree": 0, "showing": 0, "next": 0, "voiced": len(frames),
              "verdict": "no sign", "why": ""}
    if len(frames) < 3:
        return {**result, "verdict": "not certain", "why": "under 3 voiced frames to vote"}
    shows = np.array([orders > 0 for _, _, orders in frames])
    votes, showing = shows.sum(axis=0), int(shows.any(axis=1).sum())
    if votes.max() < 3:
        return result
    # The winner shows the most orders of pairs over all frames, not only the most frames.
    weight = np.sum([orders for _, _, orders in frames], axis=0)
    peak = int(np.argmax(weight))
    # 2R and 3R mirror too: a clear axis at a half or a third of the best one is R itself.
    for part in (3, 2):
        near = np.flatnonzero(np.abs(grid - grid[peak] / part) <= 20)
        if near.size and weight[near].max() >= 0.6 * weight.max():
            peak = int(near[np.argmax(weight[near])])
            break
    agreeing = [(f0, axis) for f0, axis, orders in frames if orders[peak]]
    # Chance spreads its pairs over many axes. A crusher gives one that is far ahead, at whatever the pitch.
    other = (np.abs(grid - grid[peak]) > 60) & (np.abs(grid - 2 * grid[peak]) > 60)
    rival = int(votes[other].max())
    clear = len(agreeing) >= max(6, showing / 3, 2 * rival)
    if not agreeing or not clear and votes.max() < 0.2 * len(frames):
        return result
    close = np.concatenate([axis[np.abs(axis - grid[peak]) <= 20] for _, axis in agreeing])
    pitches = [f0 for f0, _ in agreeing]
    low, high = np.percentile(pitches, [10, 90])
    result.update(axis_hz=round(float(np.median(close))), agree=len(agreeing), showing=showing, next=rival,
                  pitch_hz=[round(float(low)), round(float(high))])
    if high / low < 1.06:
        return {**result, "verdict": "not certain",
                "why": "the pitch hardly moves, so other axes (R + a multiple of the pitch) fit too"}
    if not clear:
        return {**result, "verdict": "not certain",
                "why": "it takes 6 frames that agree, a third of those with pairs and twice the next axis"}
    return {**result, "verdict": f"crushed at about {result['axis_hz']} Hz"}


def cmd_crush(args):
    start, end, _ = time_range(args)
    midi = pitch_of(args.path, start, end, 60, 1000)
    result = crush(load(args.path, start, end).mean(axis=1), midi)
    lines = []
    if result["axis_hz"]:
        lines.append(f"mirror axis {result['axis_hz']} Hz: {result['agree']} of {result['showing']} frames that show "
                     f"pairs agree, {result['next']} on the next axis (pitch {result['pitch_hz'][0]}-"
                     f"{result['pitch_hz'][1]} Hz, {result['voiced']} voiced frames looked at)")
    else:
        lines.append(f"no common mirror axis in {result['voiced']} voiced frames")
    lines.append(f"verdict: {result['verdict']}" + (f" ({result['why']})" if result["why"] else ""))
    emit(args, result, lines)


# pictures

def claim(args, outputs):
    """Before anything is written: no output may be the input, and none is replaced without --force."""
    for out in outputs:
        if out.exists():
            if os.path.samefile(out, args.path):
                raise Problem(f"{out} is the input file")
            if not args.force:
                raise Problem(f"{out} exists: pass --force to overwrite it")
        out.parent.mkdir(parents=True, exist_ok=True)


def write(args, command, out, data=None):
    run(["ffmpeg", "-v", "error", "-nostdin", "-y" if args.force else "-n", *command, "-frames:v", "1",
         "-update", "1", os.path.abspath(out)], data)


def grab(path, seconds, out, filters):
    run(["ffmpeg", "-v", "error", "-nostdin", "-y", *source(path, seconds), "-map", "0:V:0",
         *(["-vf", ",".join(filters)] if filters else []), "-frames:v", "1", "-update", "1", str(out)])
    return Path(out).is_file()


def video_length(args):
    duration, _, video = probe(args.path)
    if not video:
        raise Problem(f"no video in {args.file}")
    return duration


def cmd_sheet(args):
    video_length(args)
    start, end, _ = time_range(args)
    if end is None or not 1 <= args.count <= 200:
        raise Problem("--count takes 1 to 200" if end is not None else "the length is unknown: pass --to")
    out = Path(args.out)
    claim(args, [out])
    step = (end - start) / args.count
    times = [start + (i + 0.5) * step for i in range(args.count)]
    columns = min(8, args.count)
    with tempfile.TemporaryDirectory() as folder:
        for i, seconds in enumerate(times):
            cell = Path(folder, f"{i:04d}.png")
            # The video can end before the file does.
            if not grab(args.path, seconds, cell, ["scale=320:-2"]):
                times[i] = max(seconds - 1, 0)
                if not grab(args.path, times[i], cell, ["scale=320:-2"]):
                    raise Problem(f"no frame at {seconds:.2f} s: pass a smaller --to")
        write(args, ["-framerate", "1", *INPUT_GUARD, "-i", os.path.join(folder, "%04d.png"),
                     "-vf", f"tile={columns}x{math.ceil(args.count / columns)}", "-q:v", "3"], out)
    print(f"{out}: {args.count} frames, {columns} columns, {step:.2f} s apart. Times row by row:")
    for row in range(0, args.count, columns):
        print(f"row {row // columns + 1}: " + "  ".join(f"{t:.2f}" for t in times[row:row + columns]))


def cmd_frame(args):
    duration = video_length(args)
    filters, tag = [], ""
    if args.crop:
        if not re.fullmatch(r"\d+:\d+:\d+:\d+", args.crop):
            raise Problem("--crop takes W:H:X:Y in pixels")
        filters.append(f"crop={args.crop}")
        tag = "-crop-" + args.crop.replace(":", "-")
    if not 0 < args.scale <= 8:
        raise Problem("--scale takes a number above 0, at most 8")
    if args.scale != 1:
        filters.append(f"scale=iw*{args.scale}:ih*{args.scale}:flags=lanczos")
        tag += f"-x{args.scale:g}"
    if any(t < 0 or (duration and t >= duration) for t in args.times):
        raise Problem(f"a time is outside the file (0 to {duration:.2f} s)")
    outputs = {Path(args.out, f"{Path(args.path).stem}-{t:.3f}s{tag}.png"): t for t in args.times}
    claim(args, outputs)
    with tempfile.TemporaryDirectory() as folder:
        for out, seconds in outputs.items():
            made = Path(folder, "frame.png")
            if not grab(args.path, seconds, made, filters):
                raise Problem(f"no frame at {seconds:g} s")
            shutil.move(made, out)
            print(f"{out}  ({seconds:.3f} s)")


def bass_pixels(x):
    """20-300 Hz of samples at 2000 Hz as an RGB image with its axes. showspectrumpic draws this range with a window
    of most of a second that ends at its column, so notes come out late; here each window is centred on its column."""
    size, seconds = 500, len(x) / 2000
    window = np.hanning(size)
    centres = ((np.arange(1600) + 0.5) * len(x) / 1600).astype(int)
    bins = np.round(np.linspace(300, 20, 800) * 8192 / 2000).astype(int)
    padded = np.pad(x, size // 2)
    mag = np.concatenate([np.abs(np.fft.rfft(padded[part[:, None] + np.arange(size)] * window, 8192))[:, bins]
                          for part in np.array_split(centres, 8)])
    level = 20 * np.log10(mag.T * 2 / window.sum() + 1e-9)
    image = np.zeros((840, 1680, 3), np.uint8)
    colours = ((0, 0, 0), (0, 0, 90), (120, 0, 120), (225, 0, 0), (255, 200, 0), (255, 255, 255))
    for channel, values in enumerate(zip(*colours)):
        image[8:808, 56:1656, channel] = np.interp(level, [-80, -60, -45, -30, -15, 0], values)

    def label(text, left, top):
        for i, char in enumerate(text):  # 3x5 glyphs, doubled
            bits = (0x7B6F, 0x2C97, 0x73E7, 0x73CF, 0x5BC9, 0x79CF, 0x79EF, 0x7249, 0x7BEF, 0x7BCF,
                    0x0002)["0123456789.".index(char)]
            glyph = np.array([bits >> (14 - bit) & 1 for bit in range(15)], np.uint8).reshape(5, 3) * 255
            image[top:top + 10, left + 8 * i:left + 8 * i + 6] = glyph.repeat(2, 0).repeat(2, 1)[:, :, None]

    for hz in range(20, 301, 20):
        row = 8 + round((300 - hz) / 280 * 799)
        image[row, 48:56] = 255
        label(str(hz), 20, min(row - 4, 800))
    step = next((s for s in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 30, 60) if seconds / s <= 20), 300)
    for i in range(int(seconds / step * 5 + 1e-6) + 1):
        column = 56 + int(i * step / 5 / seconds * 1600)
        image[808:816 if i % 5 == 0 else 812, column] = 255
        if i % 5 == 0:
            text = f"{round(i * step / 5, 1):g}"
            label(text, column - 4 * len(text), 820)
    return image


def cmd_picture(args):
    start, end, _ = time_range(args)
    if not probe(args.path)[1]:
        raise Problem(f"no audio in {args.file}")
    tag = "" if args.start is None and args.end is None else f"-{start:g}-{end or 0:g}"
    stem = Path(args.path).stem + tag
    full, bass = Path(args.out, f"{stem}-full.png"), Path(args.out, f"{stem}-bass.png")
    claim(args, [full, bass])
    until = "the end" if end is None else f"{end:.2f} s"
    span = f"{start:.2f} s to {until} of the file (0 on its time axis is {start:.2f} s)"
    write(args, [*source(args.path, start, end), "-filter_complex",
                 "[0:a:0]aresample=48000,showspectrumpic=s=1600x800:legend=1"], full)
    print(f"{full}: 0-24000 Hz; {span}")
    image = bass_pixels(load(args.path, start, end, 2000).mean(axis=1))
    write(args, ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1680x840", *INPUT_GUARD, "-i", "pipe:0"], bass,
          image.tobytes())
    print(f"{bass}: 20-300 Hz, for bass notes, black -80 to white 0 dBFS, plot at x 56-1655 and y 8 (300 Hz) to 807 "
          f"(20 Hz); {span}")


def emit(args, data, lines):
    print(json.dumps(data, ensure_ascii=False) if args.json else "\n".join(lines))


def parser():
    top = argparse.ArgumentParser(prog="dissect.py", description=__doc__)
    commands = top.add_subparsers(dest="command", required=True)

    def command(handler, text, ranged=True, writes=False):
        sub = commands.add_parser(handler.__name__[4:], help=text)
        sub.set_defaults(handler=handler, start=None, end=None)
        sub.add_argument("file")
        if ranged:
            sub.add_argument("--from", dest="start", type=float, help="seconds")
            sub.add_argument("--to", dest="end", type=float, help="seconds")
        if writes:
            sub.add_argument("--out", required=True)
            sub.add_argument("--force", action="store_true", help="overwrite existing output files")
        else:
            sub.add_argument("--json", action="store_true")
        return sub

    command(cmd_sheet, "contact sheet of a video", writes=True).add_argument("--count", type=int, default=40)
    frame = command(cmd_frame, "full-size frames, to read knobs and notes", ranged=False, writes=True)
    frame.add_argument("times", type=float, nargs="+", metavar="TIME")
    frame.add_argument("--crop", help="W:H:X:Y")
    frame.add_argument("--scale", type=float, default=1)
    command(cmd_measure, "loudness, tempo, key and a row per step").add_argument("--step", type=float, default=1.0)
    hits = command(cmd_hits, "onset times in a frequency band")
    hits.add_argument("--band", required=True, help="LO:HI in Hz")
    hits.add_argument("--bpm", type=float)
    pitch = command(cmd_pitch, "pitch and slides of one voice or line")
    pitch.add_argument("--low", type=float, default=60)
    pitch.add_argument("--high", type=float, default=1000)
    command(cmd_crush, "was the sample rate reduced without a filter?")
    command(cmd_picture, "two spectrograms: everything, and the bass", writes=True)
    return top


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = parser().parse_args(argv)
    try:
        for tool in ("ffmpeg", "ffprobe"):
            if not shutil.which(tool):
                raise Problem(f"{tool} is missing: install FFmpeg and put it on PATH")
        if np is None and args.command in ("measure", "hits", "pitch", "crush", "picture"):
            raise Problem("numpy is missing: python -m pip install numpy")
        if not Path(args.file).is_file():
            raise Problem(f"no such file: {args.file}")
        args.path = os.path.abspath(args.file)
        args.handler(args)
    except (Problem, OSError, subprocess.TimeoutExpired) as problem:
        print(f"dissect: {problem}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
