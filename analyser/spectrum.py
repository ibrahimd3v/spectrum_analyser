"""Step 2: find which frequencies are in the signal, using the FFT."""

import numpy as np

FRAME_SECONDS = 0.08
HOP_SECONDS = 0.02         # gap between the starts of neighbouring frames


def calculateSpectrum(samples, sampleRate):
    """Return (frequencies, amplitudes) for the whole signal."""
    # The Hann window fades both ends to zero to reduce spectral leakage
    window = np.hanning(len(samples))
    centred = samples - np.mean(samples)
    transform = np.fft.rfft(centred * window)

    # The 2 makes up for the negative frequencies that rfft leaves out, and
    # sum(window) undoes the volume lost to the window
    amplitudes = 2 * np.abs(transform) / np.sum(window)
    frequencies = np.fft.rfftfreq(len(samples), d=1 / sampleRate)
    return frequencies, amplitudes


def findStrongestFrequency(frequencies, amplitudes):
    """Frequency of the tallest peak. This is not always the musical pitch."""
    i = np.argmax(amplitudes)
    if i == 0 or i == len(amplitudes) - 1:
        return frequencies[i]

    # The real peak is usually between two bins, so estimate where
    left, middle, right = np.log(amplitudes[i - 1:i + 2] + 1e-20)
    binWidth = frequencies[1] - frequencies[0]
    return frequencies[i] + parabolaOffset(left, middle, right) * binWidth


def parabolaOffset(left, middle, right):
    """Fit a parabola to 3 points and return how far its top is from the middle."""
    return 0.5 * (left - right) / (left - 2 * middle + right)


def splitIntoFrames(samples, sampleRate):
    """Cut the signal into short overlapping frames. Returns (times, frames)."""
    size = round(FRAME_SECONDS * sampleRate)
    hop = round(HOP_SECONDS * sampleRate)
    if len(samples) < size:
        raise ValueError(f"the audio is shorter than {FRAME_SECONDS} seconds")

    times = []
    frames = []
    for start in range(0, len(samples) - size + 1, hop):
        frames.append(samples[start:start + size])
        times.append((start + size / 2) / sampleRate)      # centre of the frame
    return np.array(times), frames


def calculateSpectrogram(samples, sampleRate, maxFrequency=4000):
    """Spectrum of every frame. Returns (times, frequencies, amplitudes).

    amplitudes has one row per frame and one column per frequency.
    """
    times, frames = splitIntoFrames(samples, sampleRate)
    rows = []
    for frame in frames:
        frequencies, amplitudes = calculateSpectrum(frame, sampleRate)
        keep = frequencies <= maxFrequency
        rows.append(amplitudes[keep])
    return times, frequencies[keep], np.array(rows)
