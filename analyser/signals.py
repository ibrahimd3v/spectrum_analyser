"""Makes test signals with known frequencies, for tests/ and examples/."""

import numpy as np
from scipy.io import wavfile

SAMPLE_RATE = 44100


def makeTone(frequency, duration, harmonics=(1,), sampleRate=SAMPLE_RATE):
    """Add up sines at 1, 2, 3... times the frequency.

    harmonics holds the amplitude of each one, e.g. (1, 0.5).
    """
    t = np.arange(round(duration * sampleRate)) / sampleRate
    signal = np.zeros(len(t))
    for i in range(len(harmonics)):
        signal += harmonics[i] * np.sin(2 * np.pi * (i + 1) * frequency * t)
    return signal


def makeSquare(frequency, duration):
    return np.sign(makeTone(frequency, duration))


def makeMelody(frequencies, harmonics=(1,)):
    """Play 0.4 s notes in a row, with 0.15 s of silence after each."""
    fade = np.linspace(0, 1, 441)          # 10 ms, stops the notes clicking
    silence = np.zeros(round(0.15 * SAMPLE_RATE))
    parts = []
    for frequency in frequencies:
        note = makeTone(frequency, 0.4, harmonics)
        note[:441] *= fade
        note[-441:] *= fade[::-1]
        parts.append(note)
        parts.append(silence)
    return np.concatenate(parts)


def writeWav(path, samples):
    """Write a 16-bit WAV file at half volume."""
    biggest = np.max(np.abs(samples))
    if biggest > 0:                        # a silent signal can't be scaled
        samples = 0.5 * samples / biggest
    wavfile.write(path, SAMPLE_RATE, np.int16(samples * 32767))
