# SPDX-License-Identifier: Apache-2.0
import pytest

from karkhana.srt import clean_caption, format_timestamp, segments_to_srt, srt_to_ass


def test_format_timestamp_carries_seconds_and_hours():
    assert format_timestamp(0) == "00:00:00,000"
    assert format_timestamp(1.5) == "00:00:01,500"
    assert format_timestamp(65.007) == "00:01:05,007"
    assert format_timestamp(59.9995) == "00:01:00,000"
    assert format_timestamp(3600) == "01:00:00,000"


def test_format_timestamp_rejects_negative():
    with pytest.raises(ValueError):
        format_timestamp(-0.01)


def test_segments_to_srt_skips_blank_and_repairs_end():
    srt = segments_to_srt(
        [
            {"start": 0.0, "end": 1.0, "text": "  Hello\nKarkhana  "},
            {"start": 1.2, "end": 1.2, "text": "   "},
            {"start": 2.0, "end": 1.0, "text": "Next"},
        ]
    )
    assert srt.startswith("1\n00:00:00,000 --> 00:00:01,000\nHello Karkhana\n")
    assert "\n\n2\n00:00:02,000 --> 00:00:02,200\nNext\n" in srt
    assert srt.endswith("\n")


def test_empty_segments_make_empty_srt():
    assert segments_to_srt([{"start": 0, "end": 1, "text": "  \n"}]) == ""


def test_clean_caption_collapses_whitespace():
    assert clean_caption(" one   raw\ninput ") == "one raw input"


def test_srt_to_ass_uses_vertical_playres_and_escapes_braces():
    ass = srt_to_ass(
        "1\n00:00:01,200 --> 00:00:02,050\nHello {Karkhana}\n",
        width=1080,
        height=1920,
    )
    assert "PlayResX: 1080" in ass
    assert "PlayResY: 1920" in ass
    assert r"Hello \{Karkhana\}" in ass
    assert "Dialogue: 0,0:00:01.20,0:00:02.05,Caption,,0,0,0,," in ass
    assert "DejaVu Sans,65," in ass
