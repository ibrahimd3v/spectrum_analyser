# Audio spectrum analyser

Loads a WAV file, plots its waveform, frequency spectrum and spectrogram, and
names the musical notes in it (A4 = 440 Hz). It has a command line interface and a
small Streamlit app.

![Analysis of examples/weak_fundamental.wav](docs/example.png)

The example is a C major scale whose second harmonic is louder than its
fundamental. The orange line is the detected pitch: it follows the fundamental,
not the darker harmonic above it.

## Project structure

```
spectrum_analyser/
    main.py              command line version (start reading here)
    app.py               browser version (Streamlit)
    analyser/
        pipeline.py      analyse() runs steps 2 to 4 in order
        loading.py       step 1: read the WAV file, scale it to -1..1, make it mono
        spectrum.py      step 2: FFT spectrum, frames and spectrogram
        pitch.py         step 3: pitch of each frame, using autocorrelation
        notes.py         step 4: pitch to note name, join frames into notes
        plotting.py      step 5: draw the figure
        signals.py       makes test signals for tests/ and examples/
    examples/            example WAV files and the script that makes them
    tests/               automatic tests, run with pytest
    docs/                the image above
```

Both versions do the same thing:

```
WAV file -> loadWav -> analyse -> makeFigure -> plot and list of notes
```

## Usage

Needs Python 3 and the packages in `requirements.txt`. From the project folder:

```
python -m pip install -r requirements.txt

python main.py examples/scale.wav                    # show the plot
python main.py examples/scale.wav --save scale.png   # save it instead
python -m streamlit run app.py                       # app in the browser
python -m pytest                                     # run the tests
python -m examples.makeExamples                      # rebuild the example WAVs
```

On Windows, use `py` instead of `python` if `python` is not found.

Output for `examples/weak_fundamental.wav` (first three notes):

```
Strongest FFT peak: 783.98 Hz (G5)

Note   Start (s)   End (s)   Pitch (Hz)   Cents
C4          0.04      0.42       261.63     0.0
D4          0.54      0.96       293.66     0.0
E4          1.08      1.52       329.63     0.0
```

"Cents" is the distance from the exact note, in hundredths of a semitone.

## Method

**Spectrum.** The signal is multiplied by a Hann window and passed through an FFT.
The window reduces leakage, which happens when a frequency does not fit a whole
number of cycles into the recording. The result is scaled so a sine of amplitude A
gives a peak of height A.

**Spectrogram.** The same calculation on overlapping 80 ms frames, one every
20 ms. A longer frame separates close frequencies better (bin width = 1 / frame
length = 12.5 Hz) but blurs timing, so the frame length is a compromise.

**Pitch.** The tallest FFT peak can be a harmonic instead of the fundamental, so
pitch is found from the period instead. Audio below 80 kHz is upsampled first, because
a high note's period is only a few samples long and its peak could be missed. Then:

1. Skip frames quieter than 1% of the loudest frame (40 dB below it).
2. Compare the frame with a delayed copy of itself at every delay. This is the
   autocorrelation, scaled so that 1 is a perfect match.
3. The curve peaks at 1, 2, 3... periods. Take the first peak at least 90% as high as
   the tallest. If the tallest is below 0.8, the frame has no clear pitch.
4. Fit a parabola through the top three points to find the period to a fraction of a
   sample. Pitch = sample rate / period.

This can find the right pitch even when the fundamental is missing, because the
waveform still repeats at the fundamental period. The approach is based on the
McLeod pitch method (McLeod and Wyvill, 2005).

**Notes.** Each semitone multiplies the frequency by 2^(1/12), so the number of
semitones from A4 is 12 log2(f / 440), rounded to the nearest whole number. At least
three frames in a row with the same name become one note.

## Why a square wave has only odd harmonics

A square wave of frequency f is the sum

    (4/pi) [ sin(2 pi f t) + (1/3) sin(2 pi 3f t) + (1/5) sin(2 pi 5f t) + ... ]

Shifting it by half a period turns it upside down: s(t + T/2) = -s(t). In half a
period harmonic n goes through n/2 cycles. For odd n that flips its sign, as
required. For even n it is unchanged, so it can only satisfy the condition if its
amplitude is zero. The 1/n fall-off comes from the sudden jumps in the wave.

Measured from a 200 Hz square wave (1 s at 44.1 kHz), relative to the fundamental:

| Harmonic | 2 | 3 | 4 | 5 | 7 | 9 |
|---|---|---|---|---|---|---|
| Measured | 0.0008 | 0.3333 | 0.0008 | 0.2000 | 0.1428 | 0.1111 |
| Theory | 0 | 0.3333 | 0 | 0.2000 | 0.1429 | 0.1111 |

The small leftovers, including weak peaks at 100, 300, 500 Hz, are aliasing: a
square wave has harmonics above half the sample rate, which fold back to lower
frequencies.

## Limitations

- **One note at a time.** A chord gives a wrong answer, not an error: C4 + E4 + G4
  is reported as a single low note near C2, because that is where the combined
  waveform nearly repeats.
- If the fundamental is very weak and only the second harmonic is strong (ratio below
  about 0.23), the result is an octave too high.
- Pitches outside 50 to 2000 Hz are ignored.
- High notes in 8 kHz audio are less accurate (up to about 20 cents out near 2 kHz),
  because their harmonics are above the 4 kHz limit of the file.
- Noise: a sine in white noise is still found when the signal is about 7 dB above the
  noise, but at 5 dB it is reported as having no pitch.
- Note start and end times are good to about 0.05 s. Repeated notes with no gap merge
  into one, and wide vibrato or slides can split into several.
- Tested on synthetic signals only, not on recordings of real instruments.
- WAV files only. Stereo is averaged, so sound that is opposite in the two channels
  cancels.
