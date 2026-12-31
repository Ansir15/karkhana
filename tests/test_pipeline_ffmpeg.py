# SPDX-License-Identifier: Apache-2.0
"""Local/CI checks that do not download a Whisper model."""

import shutil
import subprocess
from pathlib import Path

import pytest

from karkhana.media import probe
from karkhana.reel import burn_captions, cut_silence, mux_vertical

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg required")


def _tone(path: Path, seconds: float, freq: int) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency={freq}:duration={seconds}:sample_rate=22050",
            "-ac",
            "1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def _silence(path: Path, seconds: float) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=22050:cl=mono",
            "-t",
            str(seconds),
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def _speech_with_gap(path: Path, work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    _tone(work / "a.wav", 0.6, 440)
    _silence(work / "gap.wav", 1.2)
    _tone(work / "b.wav", 0.6, 660)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(work / "a.wav"),
            "-i",
            str(work / "gap.wav"),
            "-i",
            str(work / "b.wav"),
            "-filter_complex",
            "[0:a][1:a][2:a]concat=n=3:v=0:a=1[a]",
            "-map",
            "[a]",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def _light_pixels(video: Path, crop: str) -> int:
    proc = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            "0.25",
            "-i",
            str(video),
            "-frames:v",
            "1",
            "-vf",
            f"crop={crop},format=gray",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "pipe:1",
        ],
        check=True,
        capture_output=True,
    )
    return sum(1 for pixel in proc.stdout if pixel > 40)


def test_cut_silence_removes_the_gap(tmp_path: Path):
    source = tmp_path / "speech.wav"
    _speech_with_gap(source, tmp_path / "work")
    dest = tmp_path / "cut.wav"
    info = cut_silence(source, dest)
    assert info["after_seconds"] < info["before_seconds"] - 0.5
    assert probe(dest)["duration_seconds"] == pytest.approx(info["after_seconds"], abs=0.05)


def test_burn_paints_caption_pixels(tmp_path: Path):
    source = tmp_path / "speech.wav"
    _speech_with_gap(source, tmp_path / "work")
    cut = tmp_path / "cut.wav"
    cut_silence(source, cut)
    raw = tmp_path / "raw.mp4"
    mux_vertical(cut, raw)
    srt = tmp_path / "captions.srt"
    srt.write_text(
        "1\n00:00:00,050 --> 00:00:01,200\nHello Karkhana\n",
        encoding="utf-8",
    )
    final = tmp_path / "short.mp4"
    info = burn_captions(raw, srt, final)
    assert info["width"] == 1080
    assert info["height"] == 1920
    # Lower third. PlayRes is 1080x1920, MarginV is 8% of the height.
    assert _light_pixels(final, "1000:420:40:1450") > 30
