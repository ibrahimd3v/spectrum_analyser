import matplotlib
import pytest

matplotlib.use("Agg")      # draw without opening a window

from main import main
from analyser.signals import makeMelody, writeWav


# capsys is provided by pytest and captures what the program prints
def testPrintsNotesAndSavesPlot(tmp_path, capsys):
    wav = tmp_path / "test.wav"
    plot = tmp_path / "plot.png"
    writeWav(wav, makeMelody([440, 523.25]))
    main([str(wav), "--save", str(plot)])

    printed = capsys.readouterr().out
    assert "A4" in printed
    assert "C5" in printed
    assert plot.exists()


def testMissingFileGivesAClearMessage():
    with pytest.raises(SystemExit, match="Could not analyse"):
        main(["missing.wav"])


def testBadSavePathGivesAClearMessage(tmp_path):
    wav = tmp_path / "test.wav"
    writeWav(wav, makeMelody([440]))
    for name in ("missing_folder/plot.png", "plot.notAFormat"):
        with pytest.raises(SystemExit, match="Could not save"):
            main([str(wav), "--save", str(tmp_path / name)])


def testDollarSignInFileName(tmp_path):
    wav = tmp_path / "a$_$.wav"
    writeWav(wav, makeMelody([440]))
    main([str(wav), "--save", str(tmp_path / "plot.png")])
    assert (tmp_path / "plot.png").exists()
