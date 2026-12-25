"""Spectral centroid of a block of samples, with the standard library only."""
import cmath
import math

SIZE = 2048
_WINDOW = [0.5 - 0.5 * math.cos(2 * math.pi * i / SIZE) for i in range(SIZE)]
_TWIDDLES = [cmath.exp(-2j * math.pi * i / SIZE) for i in range(SIZE // 2)]
_ORDER = [int(format(i, "011b")[::-1], 2) for i in range(SIZE)]


def _fft(samples):
    values = [complex(samples[i]) for i in _ORDER]
    half = 1
    while half < SIZE:
        step = SIZE // (2 * half)
        for start in range(0, SIZE, 2 * half):
            for offset in range(half):
                low = start + offset
                turned = values[low + half] * _TWIDDLES[offset * step]
                values[low + half] = values[low] - turned
                values[low] += turned
        half *= 2
    return values


def centroid(samples, rate):
    """(frequency in Hz, energy) of one block; shorter blocks are padded. (None, 0) for silence."""
    block = list(samples[:SIZE])
    block += [0.0] * (SIZE - len(block))
    energy = sum(value * value for value in block)
    if not energy > 1e-9:
        return None, 0.0
    # A block that holds a whole short sound must not have its ends faded away.
    if len(samples) >= SIZE:
        block = [value * weight for value, weight in zip(block, _WINDOW, strict=True)]
    magnitudes = [abs(value) for value in _fft(block)[1:SIZE // 2]]
    total = sum(magnitudes)
    if not total:
        return None, 0.0
    return sum(i * magnitude for i, magnitude in enumerate(magnitudes, 1)) * rate / SIZE / total, energy
