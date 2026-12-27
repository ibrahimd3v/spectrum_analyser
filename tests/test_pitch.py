import numpy as np

from analyser.spectrum import calculateSpectrum, findStrongestFrequency
from analyser.pitch import autocorrelate, trackPitch
from analyser.signals import SAMPLE_RATE, makeSquare, makeTone


def checkPitch(samples, expected, maxCents, sampleRate=SAMPLE_RATE):
    """Check the median pitch. 100 cents is one semitone."""
    _, pitches = trackPitch(samples, sampleRate)
    cents = 1200 * np.log2(np.median(pitches) / expected)
    assert abs(cents) < maxCents


def testAutocorrelationMatchesTheSlowLoop():
    frame = np.random.default_rng(0).normal(size=200)
    fast = autocorrelate(frame)
    for lag in range(200):
        a = frame[:200 - lag]
        b = frame[lag:]
        slow = 2 * np.sum(a * b) / np.sum(a**2 + b**2)
        assert abs(fast[lag] - slow) < 1e-9


def testSines():
    for frequency in (55, 110, 261.63, 443.7, 1000, 1950):
        checkPitch(makeTone(frequency, 0.3), frequency, maxCents=1)


def testSquareWave():
    checkPitch(makeSquare(200, 0.3), 200, maxCents=1)


def testStrongestFftPeakIsNotThePitch():
    loudSecondHarmonic = (0.3, 1, 0.6, 0.3)
    missingFundamental = (0, 1, 1, 1)
    for harmonics in (loudSecondHarmonic, missingFundamental):
        samples = makeTone(220, 0.5, harmonics)
        frequencies, amplitudes = calculateSpectrum(samples, SAMPLE_RATE)
        assert findStrongestFrequency(frequencies, amplitudes) > 400
        checkPitch(samples, 220, maxCents=1)


def testOtherSampleRates():
    for sampleRate in (8000, 16000, 22050, 48000, 96000):
        samples = makeTone(880, 0.5, (0.3, 1, 0.6), sampleRate)
        checkPitch(samples, 880, maxCents=5, sampleRate=sampleRate)


def testNoisySine():
    noise = np.random.default_rng(0).normal(0, 0.2, round(0.5 * SAMPLE_RATE))
    checkPitch(makeTone(220, 0.5) + noise, 220, maxCents=5)


def testSilenceAndNoiseHaveNoPitch():
    silence = np.zeros(SAMPLE_RATE)
    noise = np.random.default_rng(0).normal(0, 0.3, SAMPLE_RATE)
    for samples in (silence, noise):
        _, pitches = trackPitch(samples, SAMPLE_RATE)
        assert np.all(np.isnan(pitches))


def testHighNotesWithStrongHarmonics():
    # These used to come out an octave too low
    checkPitch(makeTone(1870.8, 0.3, (0.81, 0.59, 0.3, 0.29, 0.09, 0.06, 0.88)), 1870.8, maxCents=5)
    checkPitch(makeTone(1800.2, 0.3, (0.6, 0.31, 0.27, 0.21, 0.6, 0.75)), 1800.2, maxCents=5)
