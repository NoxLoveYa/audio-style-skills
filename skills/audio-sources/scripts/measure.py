"""Numbers for an agent that cannot hear: loudness, peak, silence, onsets, brightness."""
import math
import os
import re
import subprocess
import sys
import tempfile
from array import array
from operator import mul

import ffmpeg
import spectrum
from errors import AudioError

SILENCE_DBFS = -60.0
_WINDOWS_PER_SECOND = 100
_SPECTRA = 300


def _db(amplitude):
    return 20 * math.log10(amplitude) if amplitude > 0 else -math.inf


def _number(value, digits=1):
    return None if value is None or not math.isfinite(value) else round(value, digits)


def _loudness(program, path, duration):
    # A momentary reading needs 400 ms: a shorter sound is followed by silence up to that length.
    pad = "apad=whole_dur=0.4," if duration < 0.4 else ""
    command = [program, "-hide_banner", "-nostats", "-nostdin", *ffmpeg.INPUT_GUARD, "-i", path, "-map", "0:a:0",
               "-af", f"{pad}ebur128=peak=true:framelog=info", "-f", "null", "-"]
    done = subprocess.run(command, capture_output=True, timeout=ffmpeg.TIMEOUT)
    log = done.stderr.decode("utf-8", "replace")
    frames, _, summary = log.partition("Summary:")
    if done.returncode or not summary:
        raise AudioError(f"FFmpeg could not measure it: {log.strip().splitlines()[-1][:200]}")

    def value(pattern):
        match = re.search(pattern, summary, re.S)
        return float(match.group(1)) if match else None

    momentary = [float(found) for found in re.findall(r"\bM:\s*(-?[\d.]+)", frames)]
    return (value(r"Integrated loudness:\s*I:\s*(-?[\d.]+|-?inf)"),
            max(momentary, default=None),
            value(r"True peak:\s*Peak:\s*(-?[\d.]+|-?inf)"))


def _samples(program, path, channels, rate, duration):
    """Per 10 ms window: peak and mean square. And mono blocks spread over the file for the spectrum."""
    window = max(rate // _WINDOWS_PER_SECOND, 1)
    stride = max(int(duration * rate) // _SPECTRA, spectrum.SIZE)
    command = [program, "-v", "error", "-nostdin", *ffmpeg.INPUT_GUARD, "-i", path, "-map", "0:a:0",
               "-ac", str(channels), "-ar", str(rate), "-f", "f32le", "-"]
    peaks: list[float] = []
    squares: list[float] = []
    blocks: list[list[float]] = []
    frames, next_block = 0, 0
    block: list[float] | None = None
    with tempfile.TemporaryFile() as log:
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=log) as process:
            assert process.stdout is not None
            try:
                while data := process.stdout.read(window * channels * 4):
                    chunk = array("f")
                    chunk.frombytes(data[:len(data) - len(data) % 4])
                    if sys.byteorder == "big":
                        chunk.byteswap()
                    if not chunk:
                        continue
                    peak, square = max(map(abs, chunk)), sum(map(mul, chunk, chunk)) / len(chunk)
                    if not math.isfinite(square):
                        peak, square = 0.0, 0.0
                    peaks.append(peak)
                    squares.append(square)
                    count = len(chunk) // channels
                    # Start a spectrum block at the next audible window after each stride.
                    if block is None and frames >= next_block and peak > 10 ** (SILENCE_DBFS / 20):
                        block, next_block = [], frames + stride
                    if block is not None:
                        block.extend(chunk if channels == 1 else
                                     [sum(chunk[i:i + channels]) / channels for i in range(0, len(chunk), channels)])
                        if len(block) >= spectrum.SIZE:
                            blocks.append(block)
                            block = None
                    frames += count
            except BaseException:
                process.kill()
                raise
        if process.returncode:
            log.seek(0)
            raise AudioError(f"FFmpeg could not decode it: {log.read().decode('utf-8', 'replace').strip()[-200:]}")
    if block:
        blocks.append(block)
    return window, frames, peaks, squares, blocks


def _onsets(squares, step):
    """Rough starts of events: a jump of 9 dB over the last 50 ms, at least 80 ms apart."""
    levels = [_db(math.sqrt(value)) for value in squares]
    loudest = max(levels, default=-math.inf)
    threshold = max(-50.0, loudest - 30)
    onsets: list[float] = []
    for index, level in enumerate(levels):
        before = min(levels[max(index - 5, 0):index], default=-math.inf)
        if level > threshold and level - max(before, -120) >= 9:
            if not onsets or index * step - onsets[-1] >= 0.08:
                onsets.append(round(index * step, 2))
    return onsets


def measure(path, tools):
    program, ffprobe = tools
    absolute = os.path.abspath(path)
    info = ffmpeg.probe(ffprobe, absolute) or {}
    stream = next((item for item in info.get("streams", []) if item.get("codec_type") == "audio"), None)
    if not stream:
        raise AudioError("no audio found in it.")
    channels, rate = int(stream.get("channels") or 1), int(stream.get("sample_rate") or 48000)
    try:
        estimate = float((info.get("format") or {}).get("duration", 0))
    except (TypeError, ValueError):
        estimate = 0.0
    window, frames, peaks, squares, blocks = _samples(program, absolute, channels, rate, estimate)
    if not frames:
        raise AudioError("it holds no samples.")
    duration, step = frames / rate, window / rate
    integrated, momentary, true_peak = _loudness(program, absolute, duration)

    limit = 10 ** (SILENCE_DBFS / 20)
    audible = [index for index, peak in enumerate(peaks) if peak > limit]
    notes = []
    if audible:
        start = audible[0] * step
        end = max(duration - (audible[-1] + 1) * step, 0.0)
        span = squares[audible[0]:audible[-1] + 1]
        rms = _db(math.sqrt(sum(span) / len(span)))
    else:
        start, end, rms = duration, duration, -math.inf
        notes.append("silent: nothing above -60 dBFS")
    if duration < 0.4:
        integrated = None
        notes.append("integrated loudness is not defined under 0.4 s: compare momentary max or RMS")
    elif integrated is not None and integrated <= -69.9:
        integrated = None
        if audible:
            notes.append("too quiet or too brief for an integrated loudness: compare momentary max or RMS")

    weighted = [spectrum.centroid(block, rate) for block in blocks]
    energy = sum(weight for _, weight in weighted)
    brightness = sum(value * weight for value, weight in weighted if value) / energy if energy else None
    onsets = _onsets(squares, step)
    return {
        "file": str(path),
        "duration": round(duration, 3),
        "channels": channels,
        "sample_rate": rate,
        "codec": stream.get("codec_name"),
        "integrated_lufs": _number(integrated),
        "momentary_max_lufs": _number(momentary) if momentary is not None and momentary > -119 else None,
        "true_peak_dbtp": _number(true_peak),
        "rms_dbfs": _number(rms),
        "silence_start": round(start, 2),
        "silence_end": round(end, 2),
        "onsets": onsets,
        "brightness_hz": None if brightness is None else round(brightness),
        "notes": notes,
    }


def line(data):
    """One result on one line."""
    def show(value, unit):
        return "n/a" if value is None else f"{value:g} {unit}"

    if data["integrated_lufs"] is None:
        loudness = (f"I n/a, momentary max {show(data['momentary_max_lufs'], 'LUFS')}, "
                    f"RMS {show(data['rms_dbfs'], 'dBFS')}")
    else:
        loudness = f"I {data['integrated_lufs']:g} LUFS"
    onsets = " ".join(f"{value:g}" for value in data["onsets"][:8]) + (" ..." if len(data["onsets"]) > 8 else "")
    parts = [data["file"], f"{data['duration']:g} s", f"{data['channels']} ch {data['sample_rate']} Hz",
             loudness, f"peak {show(data['true_peak_dbtp'], 'dBTP')}",
             f"silence {data['silence_start']:g}+{data['silence_end']:g} s",
             f"brightness {show(data['brightness_hz'], 'Hz')}",
             f"onsets {len(data['onsets'])}" + (f" at {onsets}" if onsets else "")]
    return "  ".join(parts + data["notes"])
