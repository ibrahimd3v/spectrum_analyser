"""Step 1: read a WAV file into a mono array between -1 and 1."""

import struct
import warnings

import numpy as np
from scipy.io import wavfile

MIN_FILE_RATE = 1000       # Hz

# scipy warns about harmless extra metadata in WAV files
warnings.filterwarnings("ignore", category=wavfile.WavFileWarning)


def loadWav(file):
    """Return (samples, sampleRate). file can be a path or an open file."""
    try:
        sampleRate, data = wavfile.read(file)
    except struct.error:
        raise ValueError("the WAV file is damaged or incomplete")

    if len(data) == 0:
        raise ValueError("the WAV file contains no audio")
    if sampleRate < MIN_FILE_RATE:
        raise ValueError(f"the sample rate is below {MIN_FILE_RATE} Hz")

    samples = scaleToOne(data)

    # stereo has shape (samples, channels), so average the channels
    if samples.ndim == 2:
        samples = samples.mean(axis=1)

    if not np.all(np.isfinite(samples)):
        raise ValueError("the WAV file contains invalid samples (NaN or infinity)")
    return samples, sampleRate


def scaleToOne(data):
    """Convert any WAV number format to floats where full volume is 1."""
    if data.dtype == np.uint8:
        return (data.astype(float) - 128) / 128    # 8-bit silence is at 128
    if data.dtype == np.int16:
        return data / 2**15
    if data.dtype == np.int32:
        return data / 2**31                        # 24-bit files also end up here
    if data.dtype in (np.float32, np.float64):
        return data.astype(float)
    raise ValueError(f"unsupported sample format: {data.dtype}")
