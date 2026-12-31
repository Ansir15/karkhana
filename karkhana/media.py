# SPDX-License-Identifier: Apache-2.0
"""FFmpeg process helpers. Tools are invoked, never vendored."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

_DURATION = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
_AUDIO = re.compile(r"Audio:\s*.*?,\s*(\d+)\s*Hz,\s*([A-Za-z0-9]+)")
_VIDEO_SIZE = re.compile(r"(\d{2,5})x(\d{2,5})")


def require_tool(name: str) -> str:
    found = shutil.which(name)
    if not found:
        raise RuntimeError(f"required tool is not on PATH: {name}")
    return found


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "")[-2000:]
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n{tail}"
        )


def escape_filter_path(path: str) -> str:
    """Escape a path for an FFmpeg filtergraph argument."""
    out = []
    for char in path:
        if char in "\\:'[],;":
            out.append("\\" + char)
        else:
            out.append(char)
    return "".join(out)


WHISPER_SAMPLE_RATE = 16000


def decode_pcm_f32le(path: Path, *, sample_rate: int = WHISPER_SAMPLE_RATE) -> bytes:
    """Decode to mono little-endian float32 PCM using FFmpeg, not PyAV.

    faster-whisper 1.2.1 opens files with av.open(metadata_errors=...), and
    PyAV 19 removed that argument. Samples passed into the model skip that call.
    """
    require_tool("ffmpeg")
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    if sample_rate < 8000:
        raise ValueError("sample_rate must be >= 8000")
    proc = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            str(sample_rate),
            "-f",
            "f32le",
            "-acodec",
            "pcm_f32le",
            "pipe:1",
        ],
        capture_output=True,
    )
    if proc.returncode != 0:
        tail = (proc.stderr or b"").decode("utf-8", "replace")[-1500:]
        raise RuntimeError(f"ffmpeg could not decode {path}: {tail}")
    if len(proc.stdout) < 4:
        raise RuntimeError(f"ffmpeg decoded no samples from {path}")
    return proc.stdout


def silence_remove_filter(
    *,
    threshold_db: float = -40.0,
    min_silence: float = 0.35,
    keep_silence: float = 0.08,
) -> str:
    """Drop silence longer than min_silence, leaving keep_silence behind.

    Pauses between sentences go away. Gaps inside a word stay, because they
    are shorter than min_silence. Thresholds use FFmpeg's dB parser.
    """
    if threshold_db >= 0:
        raise ValueError("threshold_db must be negative")
    if min_silence <= 0:
        raise ValueError("min_silence must be > 0")
    if keep_silence < 0:
        raise ValueError("keep_silence must be >= 0")
    if keep_silence >= min_silence:
        raise ValueError("keep_silence must be shorter than min_silence")
    threshold = f"{threshold_db:g}dB"
    return (
        "silenceremove="
        f"start_periods=1:start_duration=0.02:start_threshold={threshold}:"
        f"stop_periods=-1:stop_duration={min_silence:g}:stop_threshold={threshold}:"
        f"stop_silence={keep_silence:g}"
    )


def _duration_seconds(hours: str, minutes: str, seconds: str) -> float:
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def parse_ffmpeg_info(text: str) -> dict:
    duration = _DURATION.search(text)
    if not duration:
        raise RuntimeError("could not parse media duration")
    info = {
        "duration_seconds": _duration_seconds(*duration.groups()),
        "width": None,
        "height": None,
        "sample_rate": None,
        "channel_layout": None,
    }
    audio = _AUDIO.search(text)
    if audio:
        info["sample_rate"] = int(audio.group(1))
        info["channel_layout"] = audio.group(2)
    video = _VIDEO_SIZE.search(text)
    if video:
        info["width"] = int(video.group(1))
        info["height"] = int(video.group(2))
    return info


def _probe_ffprobe(path: Path) -> dict:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr[-1500:] or "ffprobe failed")
    data = json.loads(proc.stdout or "{}")
    info = {
        "duration_seconds": float(data.get("format", {}).get("duration") or 0),
        "width": None,
        "height": None,
        "sample_rate": None,
        "channel_layout": None,
    }
    for stream in data.get("streams", []):
        if stream.get("codec_type") == "video" and info["width"] is None:
            info["width"] = int(stream["width"])
            info["height"] = int(stream["height"])
        elif stream.get("codec_type") == "audio" and info["sample_rate"] is None:
            info["sample_rate"] = int(stream["sample_rate"])
            channels = int(stream.get("channels") or 1)
            info["channel_layout"] = stream.get("channel_layout") or (
                "mono" if channels == 1 else "stereo"
            )
    if info["duration_seconds"] <= 0:
        raise RuntimeError(f"ffprobe returned no duration for {path}")
    return info


def probe(path: Path) -> dict:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    if shutil.which("ffprobe"):
        info = _probe_ffprobe(path)
    else:
        proc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(path)],
            capture_output=True,
            text=True,
        )
        info = parse_ffmpeg_info(proc.stderr or "")
    info["size_bytes"] = path.stat().st_size
    info["path"] = str(path)
    return info


def assert_vertical_short(info: dict, *, width: int = 1080, height: int = 1920) -> None:
    if info.get("width") != width or info.get("height") != height:
        raise RuntimeError(
            f"expected {width}x{height}, got {info.get('width')}x{info.get('height')}"
        )
    if float(info.get("duration_seconds") or 0) < 1:
        raise RuntimeError(f"short is too short: {info.get('duration_seconds')}")
    if int(info.get("size_bytes") or 0) < 4096:
        raise RuntimeError(f"output is too small: {info.get('size_bytes')} bytes")
