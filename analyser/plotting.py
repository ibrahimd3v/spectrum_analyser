"""Step 5: draw the waveform, spectrum and spectrogram."""

import matplotlib.pyplot as plt
import numpy as np

from .spectrum import HOP_SECONDS

BLUE = "#257de0"
ORANGE = "#f47230"
MAX_LABELS = 40            # more note names than this would overlap

# lets matplotlib draw very long recordings
plt.rcParams["agg.path.chunksize"] = 10000


def toDecibels(amplitudes):
    return 20 * np.log10(amplitudes + 1e-10)       # avoids log(0)


def makeFigure(result, title):
    """Draw all three plots from the dictionary returned by analyse()."""
    figure, axes = plt.subplots(3, 1, figsize=(10, 10), layout="constrained")
    # without parse_math=False a $ in the file name is read as LaTeX
    figure.suptitle(title, parse_math=False)
    plotWaveform(axes[0], result)
    plotSpectrum(axes[1], result)
    plotSpectrogram(axes[2], result)
    return figure


def plotWaveform(ax, result):
    times = np.arange(len(result["samples"])) / result["sampleRate"]
    ax.plot(times, result["samples"], color=BLUE, linewidth=0.6)
    ax.set_title("Waveform")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    ax.set_xlim(0, times[-1])


def plotSpectrum(ax, result):
    level = toDecibels(result["amplitudes"])
    ax.plot(result["frequencies"], level, color=BLUE, linewidth=0.8)
    ax.set_title(f"Spectrum of the whole file (strongest peak {result['strongest']:.1f} Hz)")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Level (dB)")
    ax.set_xscale("log")
    ax.set_xlim(20, result["sampleRate"] / 2)
    ax.set_ylim(np.max(level) - 90, np.max(level) + 5)
    ax.grid(color="#e7e7e7")


def plotSpectrogram(ax, result):
    times = result["gramTimes"]
    frequencies = result["gramFrequencies"]
    level = toDecibels(result["gramAmplitudes"])

    # extent gives the outer edges of the image, which are half a pixel
    # beyond the first and last values
    halfHop = HOP_SECONDS / 2
    halfBin = (frequencies[1] - frequencies[0]) / 2
    image = ax.imshow(level.T, origin="lower", aspect="auto", cmap="Blues",
                      extent=(times[0] - halfHop, times[-1] + halfHop,
                              frequencies[0] - halfBin, frequencies[-1] + halfBin),
                      vmin=np.max(level) - 70, vmax=np.max(level))
    ax.figure.colorbar(image, ax=ax, label="Level (dB)")

    ax.plot(result["pitchTimes"], result["pitches"], color=ORANGE, linewidth=2.5)

    if len(result["notes"]) <= MAX_LABELS:
        for note in result["notes"]:
            middle = (note["start"] + note["end"]) / 2
            ax.text(middle, 0.95 * frequencies[-1], note["name"], ha="center", va="top")

    ax.set_title("Spectrogram with detected pitch (orange) and note names")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Frequency (Hz)")
    ax.set_xlim(0, len(result["samples"]) / result["sampleRate"])
    ax.set_ylim(0, frequencies[-1])
