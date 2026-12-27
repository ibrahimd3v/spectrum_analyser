"""Runs steps 2 to 4 in order. Used by both main.py and app.py."""

from .notes import groupNotes
from .pitch import trackPitch
from .spectrum import (calculateSpectrogram, calculateSpectrum,
                       findStrongestFrequency)


def analyse(samples, sampleRate):
    """Return a dictionary holding all the results."""
    gramTimes, gramFrequencies, gramAmplitudes = calculateSpectrogram(samples, sampleRate)
    frequencies, amplitudes = calculateSpectrum(samples, sampleRate)
    pitchTimes, pitches = trackPitch(samples, sampleRate)

    return {
        "samples": samples,
        "sampleRate": sampleRate,
        "frequencies": frequencies,
        "amplitudes": amplitudes,
        "strongest": findStrongestFrequency(frequencies, amplitudes),
        "gramTimes": gramTimes,
        "gramFrequencies": gramFrequencies,
        "gramAmplitudes": gramAmplitudes,
        "pitchTimes": pitchTimes,
        "pitches": pitches,
        "notes": groupNotes(pitchTimes, pitches),
    }
