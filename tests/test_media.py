# SPDX-License-Identifier: Apache-2.0
import pytest

from karkhana.media import escape_filter_path, parse_ffmpeg_info, silence_remove_filter
from karkhana.stages import STAGE_ORDER, stage_envelope


FFMPEG_BANNER = """
Input #0, wav, from 'speech.wav':
  Duration: 00:00:10.02, bitrate: 352 kb/s
  Stream #0:0: Audio: pcm_s16le ([1][0][0][0] / 0x0001), 22050 Hz, mono, s16, 352 kb/s
"""

MP4_BANNER = """
Input #0, mov,mp4, from 'short.mp4':
  Duration: 00:00:08.40, start: 0.000000, bitrate: 98 kb/s
  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 1080x1920 [SAR 1:1 DAR 9:16], 17 kb/s, 30 fps
  Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 22050 Hz, mono, fltp, 46 kb/s
"""


def test_silence_filter_keeps_word_gaps_and_uses_db():
    filt = silence_remove_filter()
    assert "stop_periods=-1" in filt
    assert "start_threshold=-40dB" in filt
    assert "stop_duration=0.35" in filt
    assert "stop_silence=0.08" in filt


def test_silence_filter_rejects_bad_thresholds():
    with pytest.raises(ValueError):
        silence_remove_filter(threshold_db=1)
    with pytest.raises(ValueError):
        silence_remove_filter(keep_silence=0.5, min_silence=0.35)


def test_escape_filter_path():
    assert escape_filter_path("out/captions.srt") == "out/captions.srt"
    assert escape_filter_path("C:\\a:b,c.srt") == r"C\:\\a\:b\,c.srt"


def test_parse_wav_banner():
    info = parse_ffmpeg_info(FFMPEG_BANNER)
    assert info["duration_seconds"] == pytest.approx(10.02)
    assert info["sample_rate"] == 22050
    assert info["channel_layout"] == "mono"
    assert info["width"] is None


def test_parse_mp4_banner():
    info = parse_ffmpeg_info(MP4_BANNER)
    assert info["width"] == 1080
    assert info["height"] == 1920
    assert info["sample_rate"] == 22050
    assert info["duration_seconds"] == pytest.approx(8.40)


def test_stage_envelope_and_order():
    env = stage_envelope("cut_silence", {"audio": "a.wav"}, {"audio": "b.wav"})
    assert env == {
        "stage": "cut_silence",
        "ok": True,
        "input": {"audio": "a.wav"},
        "output": {"audio": "b.wav"},
    }
    assert STAGE_ORDER[1] == "cut_silence"
    assert STAGE_ORDER.index("transcribe") < STAGE_ORDER.index("burn_captions")
    with pytest.raises(ValueError):
        stage_envelope("  ", {}, {})
