# SPDX-License-Identifier: Apache-2.0
"""Transcription must not hand a file path to faster-whisper 1.2.1.

That release calls av.open(metadata_errors=...), which PyAV 19 removed.
"""

import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from karkhana.media import WHISPER_SAMPLE_RATE, decode_pcm_f32le
from karkhana.reel import samples_from_pcm, transcribe

pytestmark_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg required")


def _tone(path: Path, seconds: float) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=440:duration={seconds}:sample_rate=22050",
            "-ac",
            "1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def test_samples_from_pcm_is_writable_float32():
    pcm = np.array([0.0, 0.25, -0.5], dtype="<f4").tobytes()
    samples = samples_from_pcm(pcm)
    assert samples.dtype == np.float32
    assert samples.flags.writeable
    assert samples.tolist() == pytest.approx([0.0, 0.25, -0.5])
    with pytest.raises(RuntimeError):
        samples_from_pcm(b"\x00\x00")


@pytestmark_ffmpeg
def test_decode_pcm_is_16k_mono(tmp_path: Path):
    source = tmp_path / "tone.wav"
    _tone(source, 0.5)
    pcm = decode_pcm_f32le(source)
    samples = samples_from_pcm(pcm)
    assert samples.shape[0] == pytest.approx(0.5 * WHISPER_SAMPLE_RATE, abs=WHISPER_SAMPLE_RATE * 0.05)
    assert float(np.max(np.abs(samples))) > 0.1


@pytestmark_ffmpeg
def test_transcribe_passes_samples_not_a_path(tmp_path, monkeypatch):
    source = tmp_path / "tone.wav"
    _tone(source, 0.4)
    captured = {}

    class Info:
        language = "en"

    class Seg:
        start = 0.05
        end = 0.35
        text = " Welcome to Karkhana. "

    class FakeModel:
        def __init__(self, model_size, device, compute_type):
            captured["init"] = (model_size, device, compute_type)

        def transcribe(self, audio, **options):
            captured["kind"] = type(audio).__name__
            captured["dtype"] = str(audio.dtype)
            captured["writeable"] = bool(audio.flags.writeable)
            captured["samples"] = int(audio.shape[0])
            captured["options"] = options
            return iter([Seg()]), Info()

    module = types.ModuleType("faster_whisper")
    module.WhisperModel = FakeModel
    monkeypatch.setitem(sys.modules, "faster_whisper", module)

    result = transcribe(source, language="en", model_size="tiny", initial_prompt="Welcome to Karkhana.")
    assert captured["init"] == ("tiny", "cpu", "int8")
    assert captured["kind"] == "ndarray"
    assert captured["dtype"] == "float32"
    assert captured["writeable"] is True
    assert captured["samples"] == pytest.approx(0.4 * WHISPER_SAMPLE_RATE, abs=800)
    assert captured["options"]["vad_filter"] is False
    assert captured["options"]["initial_prompt"] == "Welcome to Karkhana."
    assert result["segments"][0]["text"] == "Welcome to Karkhana."
    assert "Welcome to Karkhana." in result["srt"]
    assert result["sample_rate"] == WHISPER_SAMPLE_RATE


@pytestmark_ffmpeg
def test_transcribe_retries_when_the_first_pass_is_empty(tmp_path, monkeypatch):
    source = tmp_path / "tone.wav"
    _tone(source, 0.3)
    calls = []

    class Info:
        language = "en"

    class Seg:
        start = 0.0
        end = 0.2
        text = "This is the Reel Engine milestone."

    class FakeModel:
        def __init__(self, *args, **kwargs):
            return None

        def transcribe(self, audio, **options):
            calls.append(options)
            if len(calls) == 1:
                return iter(()), Info()
            return iter([Seg()]), Info()

    module = types.ModuleType("faster_whisper")
    module.WhisperModel = FakeModel
    monkeypatch.setitem(sys.modules, "faster_whisper", module)

    result = transcribe(source, language="en", model_size="tiny")
    assert len(calls) == 2
    assert "initial_prompt" not in calls[1]
    assert calls[1]["condition_on_previous_text"] is False
    assert result["segments"][0]["text"] == "This is the Reel Engine milestone."
