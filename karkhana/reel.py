# SPDX-License-Identifier: Apache-2.0
"""Reel Engine milestone 1: script to a captioned 9:16 MP4.

Silence is removed before transcription so the SRT matches the picture.
faster-whisper is imported only inside transcribe(), so unit tests stay offline.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from karkhana.media import (
    WHISPER_SAMPLE_RATE,
    assert_vertical_short,
    decode_pcm_f32le,
    escape_filter_path,
    probe,
    require_tool,
    run,
    silence_remove_filter,
)
from karkhana.srt import clean_caption, segments_to_srt, srt_to_ass
from karkhana.stages import STAGE_ORDER, stage_envelope, write_json

SAMPLE_LINES = (
    "Welcome to Karkhana.",
    "One raw input becomes publish ready content.",
    "This is the Reel Engine milestone.",
)

WIDTH = 1080
HEIGHT = 1920
FPS = 30


def synthesize_speech(
    dest: Path,
    lines: list[str],
    *,
    pause_seconds: float,
    voice: str,
    words_per_minute: int = 140,
) -> dict:
    """Speak each line with espeak-ng and insert pause_seconds between them."""
    require_tool("espeak-ng")
    require_tool("ffmpeg")
    if pause_seconds < 0.5:
        raise ValueError("pause_seconds must be >= 0.5 so the silence cut can see it")
    if not lines:
        raise ValueError("at least one line is required")
    work = dest.parent / "parts"
    work.mkdir(parents=True, exist_ok=True)
    parts: list[Path] = []
    for index, line in enumerate(lines):
        text = clean_caption(line)
        if not text:
            raise ValueError(f"line {index} is empty")
        wav = work / f"part{index}.wav"
        run(
            [
                "espeak-ng",
                "-v",
                voice,
                "-s",
                str(words_per_minute),
                "-w",
                str(wav),
                text,
            ]
        )
        parts.append(wav)
    first = probe(parts[0])
    rate = int(first["sample_rate"])
    layout = first["channel_layout"] or "mono"
    silence = work / "silence.wav"
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"anullsrc=r={rate}:cl={layout}",
            "-t",
            f"{pause_seconds}",
            str(silence),
        ]
    )
    args = ["ffmpeg", "-y"]
    input_index = 0
    for index, part in enumerate(parts):
        args.extend(["-i", str(part)])
        input_index += 1
        if index != len(parts) - 1:
            args.extend(["-i", str(silence)])
            input_index += 1
    chains = []
    norm_labels = []
    for index in range(input_index):
        chains.append(
            f"[{index}:a]aresample={rate},aformat=channel_layouts={layout}[n{index}]"
        )
        norm_labels.append(f"[n{index}]")
    filt = (
        ";".join(chains)
        + ";"
        + "".join(norm_labels)
        + f"concat=n={input_index}:v=0:a=1[a]"
    )
    args.extend(["-filter_complex", filt, "-map", "[a]", str(dest)])
    run(args)
    info = probe(dest)
    return {
        "audio": str(dest),
        "duration_seconds": info["duration_seconds"],
        "sample_rate": info["sample_rate"],
        "lines": [clean_caption(line) for line in lines],
        "pause_seconds": pause_seconds,
        "voice": voice,
    }


def cut_silence(source: Path, dest: Path) -> dict:
    """Remove long pauses from speech. Fail if the file does not get shorter."""
    require_tool("ffmpeg")
    filt = silence_remove_filter()
    run(["ffmpeg", "-y", "-i", str(source), "-af", filt, str(dest)])
    before = probe(source)
    after = probe(dest)
    if after["duration_seconds"] >= before["duration_seconds"] * 0.95:
        raise RuntimeError(
            "silence cut did not shrink the audio "
            f"({before['duration_seconds']:.2f}s -> {after['duration_seconds']:.2f}s)"
        )
    if after["duration_seconds"] < 0.4:
        raise RuntimeError("silence cut removed almost all audio")
    return {
        "audio": str(dest),
        "before_seconds": before["duration_seconds"],
        "after_seconds": after["duration_seconds"],
        "filter": filt,
    }


def samples_from_pcm(pcm: bytes):
    """float32 waveform for faster-whisper. A copy, because frombuffer is read-only."""
    import numpy as np

    if len(pcm) < 4 or len(pcm) % 4 != 0:
        raise RuntimeError("decoded audio is not a non-empty float32 buffer")
    samples = np.frombuffer(pcm, dtype="<f4").copy()
    if samples.size == 0 or not np.isfinite(samples).all():
        raise RuntimeError("decoded audio is empty or not finite")
    return samples


def _whisper_model(model_size: str):
    """Load the CPU model. Retry hub/network failures, not programming errors."""
    from faster_whisper import WhisperModel

    delay = 2.0
    last: Exception | None = None
    for attempt in range(3):
        try:
            return WhisperModel(model_size, device="cpu", compute_type="int8")
        except (TypeError, ValueError, ImportError):
            raise
        except Exception as exc:
            last = exc
            if attempt == 2:
                break
            time.sleep(delay)
            delay *= 2
    raise RuntimeError(f"could not load faster-whisper model {model_size!r}: {last}") from last


def _collect_segments(iterator) -> list[dict]:
    return [
        {"start": float(seg.start), "end": float(seg.end), "text": seg.text}
        for seg in iterator
    ]


def transcribe(
    audio: Path,
    *,
    language: str,
    model_size: str,
    initial_prompt: str | None = None,
) -> dict:
    """Transcribe with faster-whisper on CPU. Empty output is a failure.

    Audio is decoded with FFmpeg to 16 kHz mono float32 and passed as an array.
    faster-whisper 1.2.1 would otherwise call av.open(metadata_errors=...), which
    PyAV 19 rejects. See RESEARCH.md.
    """
    pcm = decode_pcm_f32le(audio, sample_rate=WHISPER_SAMPLE_RATE)
    samples = samples_from_pcm(pcm)
    model = _whisper_model(model_size)
    attempts: list[dict] = []
    hinted = {
        "language": language,
        "word_timestamps": False,
        "vad_filter": False,
        "beam_size": 5,
    }
    if initial_prompt:
        hinted["initial_prompt"] = initial_prompt
    attempts.append(hinted)
    attempts.append(
        {
            "language": language,
            "word_timestamps": False,
            "vad_filter": False,
            "beam_size": 1,
            "condition_on_previous_text": False,
        }
    )

    chosen_segments: list[dict] = []
    chosen_srt = ""
    info = None
    for options in attempts:
        iterator, info = model.transcribe(samples, **options)
        chosen_segments = _collect_segments(iterator)
        chosen_srt = segments_to_srt(chosen_segments)
        if chosen_srt.strip():
            break
    if not chosen_srt.strip():
        raise RuntimeError("faster-whisper returned no caption text")
    return {
        "language": language,
        "detected_language": getattr(info, "language", None),
        "model": model_size,
        "sample_rate": WHISPER_SAMPLE_RATE,
        "samples": int(samples.shape[0]),
        "segments": [
            {"start": s["start"], "end": s["end"], "text": clean_caption(s["text"])}
            for s in chosen_segments
            if clean_caption(s["text"])
        ],
        "srt": chosen_srt,
    }


def mux_vertical(audio: Path, dest: Path) -> dict:
    require_tool("ffmpeg")
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=black:s={WIDTH}x{HEIGHT}:r={FPS}",
            "-i",
            str(audio),
            "-c:v",
            "libx264",
            "-tune",
            "stillimage",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(dest),
        ]
    )
    info = probe(dest)
    if info["width"] != WIDTH or info["height"] != HEIGHT:
        raise RuntimeError(
            f"mux produced {info['width']}x{info['height']}, expected {WIDTH}x{HEIGHT}"
        )
    return {
        "video": str(dest),
        "width": info["width"],
        "height": info["height"],
        "duration_seconds": info["duration_seconds"],
        "size_bytes": info["size_bytes"],
    }


def burn_captions(video: Path, srt: Path, dest: Path) -> dict:
    require_tool("ffmpeg")
    if not srt.is_file() or srt.stat().st_size == 0:
        raise RuntimeError(f"caption file is missing or empty: {srt}")
    ass_path = srt.with_suffix(".ass")
    ass_path.write_text(
        srt_to_ass(srt.read_text(encoding="utf-8"), width=WIDTH, height=HEIGHT),
        encoding="utf-8",
    )
    vf = f"subtitles={escape_filter_path(str(ass_path))}"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video),
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(dest),
        ]
    )
    info = probe(dest)
    assert_vertical_short(info, width=WIDTH, height=HEIGHT)
    return {
        "video": str(dest),
        "width": info["width"],
        "height": info["height"],
        "duration_seconds": info["duration_seconds"],
        "size_bytes": info["size_bytes"],
        "captions": str(srt),
        "ass": str(ass_path),
    }


def render(out_dir: Path, *, language: str, model_size: str, voice: str, pause_seconds: float) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stages_dir = out_dir / "stages"
    speech = out_dir / "speech.wav"
    cut = out_dir / "speech.cut.wav"
    raw = out_dir / "raw.mp4"
    srt_path = out_dir / "captions.srt"
    final = out_dir / "karkhana-sample-short.mp4"

    spoken = synthesize_speech(
        speech, list(SAMPLE_LINES), pause_seconds=pause_seconds, voice=voice
    )
    write_json(
        stages_dir / "01-synthesize.json",
        stage_envelope(
            "synthesize",
            {"lines": list(SAMPLE_LINES), "voice": voice, "pause_seconds": pause_seconds},
            spoken,
        ),
    )

    cut_info = cut_silence(speech, cut)
    write_json(
        stages_dir / "02-cut-silence.json",
        stage_envelope("cut_silence", {"audio": str(speech)}, cut_info),
    )

    transcript = transcribe(
        cut,
        language=language,
        model_size=model_size,
        initial_prompt=" ".join(SAMPLE_LINES),
    )
    srt_path.write_text(transcript["srt"], encoding="utf-8")
    write_json(
        stages_dir / "03-transcribe.json",
        stage_envelope(
            "transcribe",
            {"audio": str(cut), "language": language, "model": model_size},
            {
                "captions": str(srt_path),
                "detected_language": transcript["detected_language"],
                "sample_rate": transcript["sample_rate"],
                "samples": transcript["samples"],
                "audio_input": "pcm_f32le",
                "segments": transcript["segments"],
            },
        ),
    )

    mux_info = mux_vertical(cut, raw)
    write_json(
        stages_dir / "04-mux.json",
        stage_envelope("mux_vertical", {"audio": str(cut)}, mux_info),
    )

    burned = burn_captions(raw, srt_path, final)
    write_json(
        stages_dir / "05-burn-captions.json",
        stage_envelope(
            "burn_captions",
            {"video": str(raw), "captions": str(srt_path)},
            burned,
        ),
    )

    pipeline = {
        "name": "reel-engine-milestone-1",
        "input": {
            "kind": "script",
            "language": language,
            "lines": list(SAMPLE_LINES),
        },
        "stages": list(STAGE_ORDER),
        "output": {"video": str(final), "captions": str(srt_path)},
    }
    write_json(out_dir / "pipeline.json", pipeline)
    return {
        "pipeline": pipeline,
        "summary": {
            "video": str(final),
            "captions": str(srt_path),
            "width": burned["width"],
            "height": burned["height"],
            "duration_seconds": round(burned["duration_seconds"], 3),
            "segments": len(transcript["segments"]),
            "silence_before": round(cut_info["before_seconds"], 3),
            "silence_after": round(cut_info["after_seconds"], 3),
        },
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="karkhana.reel",
        description="Render the Reel Engine milestone 1 sample short.",
    )
    parser.add_argument("--out", default="out", help="output directory")
    parser.add_argument("--language", default="en", help="Whisper language code")
    parser.add_argument("--model", default="tiny", help="faster-whisper model size")
    parser.add_argument("--voice", default="en", help="espeak-ng voice")
    parser.add_argument("--pause", type=float, default=1.2, help="silence between lines, seconds")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        result = render(
            Path(args.out),
            language=args.language,
            model_size=args.model,
            voice=args.voice,
            pause_seconds=args.pause,
        )
    except (RuntimeError, ValueError, FileNotFoundError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        "OK {width}x{height} duration={duration_seconds}s captions={segments} "
        "silence={silence_before}s->{silence_after}s -> {video}".format(**result["summary"])
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
