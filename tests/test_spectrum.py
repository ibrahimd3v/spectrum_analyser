import numpy as np

from analyser.spectrum import calculateSpectrum, calculateSpectrogram, findStrongestFrequency
from analyser.signals import SAMPLE_RATE, makeSquare, makeTone


def testPeakHeightIsTheSineAmplitude():
    _, amplitudes = calculateSpectrum(makeTone(440, 0.1, harmonics=(0.5,)), SAMPLE_RATE)
    assert abs(np.max(amplitudes) - 0.5) < 0.001


def testStrongestFrequencyBetweenTwoBins():
    # 0.1 s of audio gives bins 10 Hz apart, so 443.7 Hz falls between two.
    frequencies, amplitudes = calculateSpectrum(makeTone(443.7, 0.1), SAMPLE_RATE)
    assert abs(findStrongestFrequency(frequencies, amplitudes) - 443.7) < 0.2


def testSquareWaveHasOddHarmonicsOnly():
    # 1 s of audio gives bins 1 Hz apart, so harmonic n is at index 200 * n.
    _, amplitudes = calculateSpectrum(makeSquare(200, 1), SAMPLE_RATE)
    first = amplitudes[200]
    assert abs(first - 4 / np.pi) < 0.001
    for n in (3, 5, 7, 9):
        assert abs(amplitudes[200 * n] / first - 1 / n) < 0.001
    for n in (2, 4, 6, 8):
        assert amplitudes[200 * n] / first < 0.001


def testSpectrogramFollowsAChangeOfFrequency():
    samples = np.concatenate([makeTone(500, 0.5), makeTone(1500, 0.5)])
    times, frequencies, amplitudes = calculateSpectrogram(samples, SAMPLE_RATE)
    for i in range(len(times)):
        loudest = frequencies[np.argmax(amplitudes[i])]
        if times[i] < 0.45:
            assert abs(loudest - 500) < 7      # bins are 12.5 Hz apart
        if times[i] > 0.55:
            assert abs(loudest - 1500) < 7
