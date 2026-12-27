from analyser.notes import groupNotes, nameNote
from analyser.pitch import trackPitch
from analyser.signals import SAMPLE_RATE, makeMelody


def testNoteNames():
    expected = {440: "A4", 261.63: "C4", 246.94: "B3", 27.5: "A0", 466.16: "A#4"}
    for frequency in expected:
        name, cents = nameNote(frequency)
        assert name == expected[frequency]
        assert abs(cents) < 0.1


def testCents():
    name, cents = nameNote(445)
    assert name == "A4"
    assert abs(cents - 19.56) < 0.01


def testMelodyWithARepeatedNote():
    samples = makeMelody([261.63, 440, 440, 392], harmonics=(0.3, 1, 0.6))
    times, pitches = trackPitch(samples, SAMPLE_RATE)
    notes = groupNotes(times, pitches)

    names = [note["name"] for note in notes]
    assert names == ["C4", "A4", "A4", "G4"]
    for i in range(4):
        start = 0.55 * i                   # each note is 0.4 s plus a 0.15 s gap
        assert abs(notes[i]["start"] - start) < 0.05
        assert abs(notes[i]["end"] - (start + 0.4)) < 0.05
