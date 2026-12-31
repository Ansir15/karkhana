# SPDX-License-Identifier: Apache-2.0
"""Caption writing. No third-party imports, so unit tests stay offline."""

from __future__ import annotations


def format_timestamp(seconds: float) -> str:
    if seconds < 0:
        raise ValueError(f"timestamp must be >= 0, got {seconds}")
    total_ms = int(round(float(seconds) * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def clean_caption(text: str) -> str:
    return " ".join(str(text).replace("\n", " ").split())


def segments_to_srt(segments: list[dict]) -> str:
    blocks: list[str] = []
    index = 1
    for seg in segments:
        text = clean_caption(seg.get("text", ""))
        if not text:
            continue
        start = float(seg["start"])
        end = float(seg["end"])
        if end <= start:
            end = start + 0.2
        blocks.append(
            f"{index}\n{format_timestamp(start)} --> {format_timestamp(end)}\n{text}\n"
        )
        index += 1
    if not blocks:
        return ""
    return "\n".join(blocks) + "\n"


def parse_srt_timestamp(stamp: str) -> float:
    hms, millis = stamp.strip().split(",")
    hours, minutes, seconds = [int(part) for part in hms.split(":")]
    return hours * 3600 + minutes * 60 + seconds + int(millis) / 1000


def format_ass_timestamp(seconds: float) -> str:
    if seconds < 0:
        raise ValueError(f"timestamp must be >= 0, got {seconds}")
    total_cs = int(round(float(seconds) * 100))
    hours, rem = divmod(total_cs, 360_000)
    minutes, rem = divmod(rem, 6_000)
    secs, centis = divmod(rem, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def _escape_ass_text(text: str) -> str:
    # Braces are ASS override tags. Keep the words, drop the injection.
    return text.replace("{", r"\{").replace("}", r"\}")


def parse_srt_cues(srt: str) -> list[tuple[float, float, str]]:
    chunks = [chunk.strip() for chunk in srt.replace("\r\n", "\n").split("\n\n")]
    cues: list[tuple[float, float, str]] = []
    for chunk in chunks:
        if not chunk:
            continue
        lines = [line for line in chunk.split("\n") if line.strip()]
        timing_index = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing_index is None:
            continue
        start_raw, end_raw = [part.strip().split()[0] for part in lines[timing_index].split("-->")]
        text = clean_caption(" ".join(lines[timing_index + 1 :]))
        if not text:
            continue
        cues.append((parse_srt_timestamp(start_raw), parse_srt_timestamp(end_raw), text))
    return cues


def srt_to_ass(srt: str, *, width: int = 1080, height: int = 1920) -> str:
    """ASS with PlayRes matching the vertical frame.

    SRT has no play resolution. libass then assumes 384x288 and a small font
    becomes enormous on a 1080x1920 frame. Burning this ASS keeps the type
    in the lower third.
    """
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")
    font_size = max(32, round(height * 0.034))
    margin_v = max(48, round(height * 0.08))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,DejaVu Sans,{font_size},&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,0,2,80,80,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.rstrip("\n")]
    for start, end, text in parse_srt_cues(srt):
        if end <= start:
            end = start + 0.2
        lines.append(
            "Dialogue: 0,"
            f"{format_ass_timestamp(start)},{format_ass_timestamp(end)},"
            f"Caption,,0,0,0,,{_escape_ass_text(text)}"
        )
    return "\n".join(lines) + "\n"
