# Reel Engine

Milestone 1 turns a known script into a captioned 9:16 MP4. There is no paid API.
Motion design (HyperFrames) and Urdu / Roman Urdu captions are not in this milestone.

## Stages

Each stage writes a JSON envelope under `out/stages/`:

```json
{
  "stage": "cut_silence",
  "ok": true,
  "input": {},
  "output": {}
}
```

`out/pipeline.json` lists them in order:

1. **synthesize** — espeak-ng speaks each line and inserts a 1.2s pause. Output: `speech.wav`.
2. **cut_silence** — FFmpeg `silenceremove` drops pauses longer than 0.35s and keeps 0.08s so the join is not a hard cut. Output: `speech.cut.wav`. This runs **before** transcription so caption times match the picture.
3. **transcribe** — faster-whisper (`tiny`, CPU, int8) writes `captions.srt`. The script is passed as `initial_prompt` only. The SRT text is the model output. An empty transcript fails the run.
4. **mux_vertical** — the cut audio is laid on a 1080x1920 black H.264 frame. Output: `raw.mp4`.
5. **burn_captions** — the SRT is converted to ASS with `PlayResX/Y` of 1080x1920 (SRT has no play resolution, so libass would otherwise assume 384x288 and blow the type up). DejaVu Sans, white with a black outline, lower third. Output: `karkhana-sample-short.mp4`. The file must be 1080x1920, at least one second, and at least 4KB.

## Run

System packages, not vendored: FFmpeg (libx264, libass), espeak-ng, fonts-dejavu.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt -r requirements.txt
python -m pytest -q
python -m karkhana.reel --out out
```

The first transcription downloads the Whisper tiny weights from Hugging Face.

## Tests

`tests/test_srt.py` and `tests/test_media.py` have no network and no FFmpeg.
`tests/test_pipeline_ffmpeg.py` builds a tone, cuts a real gap, muxes 1080x1920, burns an SRT, and checks that the caption band is not black. It does not download Whisper.
