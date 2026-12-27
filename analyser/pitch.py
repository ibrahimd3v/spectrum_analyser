"""Step 3: find the pitch of each frame using autocorrelation."""

import numpy as np
from scipy.signal import correlate, find_peaks, resample_poly

from .spectrum import parabolaOffset, splitIntoFrames

MIN_PITCH = 50             # Hz
MAX_PITCH = 2000           # Hz
SILENCE_RATIO = 0.01       # compared with the loudest frame
SILENCE_FLOOR = 0.001
MIN_MATCH = 0.8            # below this the frame has no clear pitch
PEAK_FRACTION = 0.9
MIN_SAMPLE_RATE = 80000    # Hz


def autocorrelate(frame):
    """Compare a frame with a delayed copy of itself, for every delay (lag).

    1 is a perfect match, so a sound with period P peaks at P, 2P, 3P...
    Each value is 2 * sum(a * b) / sum(a^2 + b^2), where a and b are the
    overlapping parts of the frame and its copy.
    """
    N = len(frame)
    lags = np.arange(N)
    products = correlate(frame, frame, method="fft")[N - 1:]

    # runningTotal[k] is the sum of the first k squares, which avoids a slow loop
    runningTotal = np.concatenate([[0], np.cumsum(frame**2)])
    energy = runningTotal[N - lags] + (runningTotal[N] - runningTotal[lags])

    return 2 * products / (energy + 1e-12)


def detectPitch(frame, sampleRate):
    """Return the pitch of one frame in Hz, or NaN if there isn't a clear one."""
    longestLag = int(sampleRate / MIN_PITCH)
    curve = autocorrelate(frame - np.mean(frame))[:longestLag + 2]

    # Everything matches itself at lag 0, so skip past that first hump
    start = 0
    while start < len(curve) and curve[start] >= 0:
        start += 1

    peaks, _ = find_peaks(curve[start:])
    peaks = peaks + start
    if len(peaks) == 0:
        return np.nan

    bestMatch = np.max(curve[peaks])
    if bestMatch < MIN_MATCH:
        return np.nan

    # Peaks at 1, 2, 3... periods are almost the same height. The first tall one
    # is the true period, taking a later one would give a note that is too low.
    tallPeaks = peaks[curve[peaks] >= PEAK_FRACTION * bestMatch]
    lag = tallPeaks[0]

    # Noise can cause a small spike just before the real top
    end = min(int(1.1 * lag) + 1, len(curve) - 1)
    lag = lag + np.argmax(curve[lag:end])

    period = lag + parabolaOffset(curve[lag - 1], curve[lag], curve[lag + 1])
    pitch = sampleRate / period
    if pitch < MIN_PITCH or pitch > MAX_PITCH:
        return np.nan
    return pitch


def trackPitch(samples, sampleRate):
    """Return (times, pitches), where NaN means no clear pitch."""
    # A high note's period is only a few samples long, so its peak can fall
    # between samples and be missed. Upsampling fixes this.
    if sampleRate < MIN_SAMPLE_RATE:
        factor = int(np.ceil(MIN_SAMPLE_RATE / sampleRate))
        samples = resample_poly(samples, factor, 1)
        sampleRate = sampleRate * factor

    times, frames = splitIntoFrames(samples, sampleRate)

    loudness = [np.sqrt(np.mean(frame**2)) for frame in frames]     # RMS
    silenceLevel = max(SILENCE_RATIO * max(loudness), SILENCE_FLOOR)

    pitches = []
    for i in range(len(frames)):
        if loudness[i] < silenceLevel:
            pitches.append(np.nan)
        else:
            pitches.append(detectPitch(frames[i], sampleRate))
    return times, np.array(pitches)
