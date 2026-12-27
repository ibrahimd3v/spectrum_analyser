import wave

import numpy as np
import pytest
from scipy.io import wavfile

from analyser.loading import loadWav
from analyser.signals import makeTone, writeWav

SINE = makeTone(440, 0.1, harmonics=(0.5,))


def saveAndLoad(folder, data):
    path = folder / "test.wav"
    wavfile.write(path, 44100, data)
    samples, sampleRate = loadWav(path)
    assert sampleRate == 44100
    return samples


# tmp_path is an empty folder that pytest makes for each test
def testEveryFormatGivesTheSameSignal(tmp_path):
    eightBit = np.uint8(np.round(SINE * 127 + 128))
    sixteenBit = np.int16(SINE * 32767)
    thirtyTwoBit = np.int32(SINE * 2147483647)
    assert np.allclose(saveAndLoad(tmp_path, eightBit), SINE, atol=0.01)
    assert np.allclose(saveAndLoad(tmp_path, sixteenBit), SINE, atol=0.0001)
    assert np.allclose(saveAndLoad(tmp_path, thirtyTwoBit), SINE)
    assert np.allclose(saveAndLoad(tmp_path, np.float32(SINE)), SINE, atol=1e-6)
    assert np.allclose(saveAndLoad(tmp_path, SINE), SINE)


def test24Bit(tmp_path):
    # scipy cannot write 24-bit files, so build the 3 bytes per sample by hand.
    audio = b""
    for value in SINE:
        audio += int(value * 8388607).to_bytes(3, "little", signed=True)
    file = wave.open(str(tmp_path / "test.wav"), "wb")
    file.setnchannels(1)
    file.setsampwidth(3)
    file.setframerate(44100)
    file.writeframes(audio)
    file.close()

    samples, _ = loadWav(tmp_path / "test.wav")
    assert np.allclose(samples, SINE, atol=1e-6)


def testStereoIsAveraged(tmp_path):
    stereo = np.column_stack([SINE, np.zeros(len(SINE))])
    assert np.allclose(saveAndLoad(tmp_path, stereo), SINE / 2)


def testFileThatIsNotAWav(tmp_path):
    path = tmp_path / "test.wav"
    path.write_text("this is not audio")
    with pytest.raises(ValueError):
        loadWav(path)


def testCutOffFile(tmp_path):
    path = tmp_path / "test.wav"
    wavfile.write(path, 44100, SINE)
    path.write_bytes(path.read_bytes()[:20])       # stops halfway through the header
    with pytest.raises(ValueError, match="damaged"):
        loadWav(path)


def testVeryLowSampleRate(tmp_path):
    path = tmp_path / "test.wav"
    wavfile.write(path, 10, SINE)
    with pytest.raises(ValueError, match="sample rate"):
        loadWav(path)


def testWritingSilence(tmp_path):
    writeWav(tmp_path / "test.wav", np.zeros(1000))
    samples, _ = loadWav(tmp_path / "test.wav")
    assert np.all(samples == 0)
