"""Rebuilds the example WAV files. Run with: python -m examples.makeExamples"""

from pathlib import Path

from analyser.signals import makeMelody, makeSquare, writeWav

FOLDER = Path(__file__).parent
C_MAJOR = [261.63, 293.66, 329.63, 349.23, 392.00, 440.00, 493.88, 523.25]

if __name__ == "__main__":
    writeWav(FOLDER / "square_200hz.wav", makeSquare(200, 1.0))
    writeWav(FOLDER / "scale.wav", makeMelody(C_MAJOR, harmonics=(1, 0.5, 0.3, 0.2)))
    # The second harmonic is the loudest here, so the tallest FFT peak is an
    # octave above the real note
    writeWav(FOLDER / "weak_fundamental.wav", makeMelody(C_MAJOR, harmonics=(0.3, 1, 0.6, 0.3)))
    print(f"Wrote 3 WAV files to {FOLDER}")
