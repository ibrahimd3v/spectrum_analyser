"""Step 4: turn pitches into named notes."""

import numpy as np

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
A4_FREQUENCY = 440         # Hz
A4_NUMBER = 69             # MIDI number, goes up by 1 per semitone
MIN_FRAMES = 3


def nameNote(frequency):
    """Return (name, cents), e.g. 445 Hz gives ("A4", 19.6)."""
    # An octave doubles the frequency and is split into 12 semitones
    number = A4_NUMBER + 12 * np.log2(frequency / A4_FREQUENCY)
    nearest = round(number)
    octave = nearest // 12 - 1
    name = NAMES[nearest % 12] + str(octave)
    cents = 100 * (number - nearest)
    return name, cents


def groupNotes(times, pitches):
    """Join neighbouring frames that have the same note name."""
    notes = []
    currentName = None         # None means silence
    first = 0

    for i in range(len(pitches)):
        if np.isnan(pitches[i]):
            name = None
        else:
            name, _ = nameNote(pitches[i])

        if name != currentName:
            if currentName is not None:
                addNote(notes, times[first:i], pitches[first:i])
            currentName = name
            first = i

    # the last note can run up to the end of the file
    if currentName is not None:
        addNote(notes, times[first:], pitches[first:])
    return notes


def addNote(notes, times, pitches):
    """Add one note to the list, unless it is too short to be real."""
    if len(pitches) < MIN_FRAMES:
        return
    pitch = np.median(pitches)
    name, cents = nameNote(pitch)
    notes.append({"name": name, "start": times[0], "end": times[-1],
                  "pitch": pitch, "cents": cents})
