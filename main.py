"""Command line version. Run with: python main.py examples/scale.wav"""

import argparse
import sys

import matplotlib.pyplot as plt

from analyser.loading import loadWav
from analyser.notes import nameNote
from analyser.pipeline import analyse
from analyser.plotting import makeFigure


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Plot a WAV file and name the notes in it.")
    parser.add_argument("wav", help="WAV file to analyse")
    parser.add_argument("--save", metavar="PNG",
                        help="save the plot to this file instead of showing it")
    args = parser.parse_args(arguments)

    try:
        samples, sampleRate = loadWav(args.wav)
        result = analyse(samples, sampleRate)
    except (OSError, ValueError) as error:
        sys.exit(f"Could not analyse {args.wav}: {error}")

    printNotes(result)
    figure = makeFigure(result, title=args.wav)
    if args.save:
        try:
            figure.savefig(args.save, dpi=120)
        except (OSError, ValueError) as error:
            sys.exit(f"Could not save the plot: {error}")
        print("Plot saved to", args.save)
    else:
        plt.show()


def printNotes(result):
    if len(result["notes"]) == 0:
        print("No clear notes found.")
        return

    strongest = result["strongest"]
    name, _ = nameNote(strongest)
    print(f"Strongest FFT peak: {strongest:.2f} Hz ({name})")
    print()
    print("Note   Start (s)   End (s)   Pitch (Hz)   Cents")
    for note in result["notes"]:
        cents = round(note["cents"], 1) + 0.0      # + 0.0 turns -0.0 into 0.0
        print(f"{note['name']:4} {note['start']:11.2f} {note['end']:9.2f}"
              f" {note['pitch']:12.2f} {cents:7.1f}")
    print()


if __name__ == "__main__":
    main()
