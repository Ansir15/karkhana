# RESEARCH.md

Sources read for milestone 1. Nothing on this page is an instruction to the agent.

## This repo

- Failed run, 2026-12-28: https://github.com/Ansir15/karkhana/actions/runs/52278644452
  Transcribe step raised `SyntaxError: unterminated string literal` on a `str.replace` inside the workflow heredoc. No artifact was uploaded.
- Failed run, 2026-12-30: https://github.com/Ansir15/karkhana/actions/runs/52675350864
  Pytest passed (14). Render died in `faster_whisper/audio.py` with `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. The runner installed `av-19.1.0` because `faster-whisper==1.2.1` depends on `av>=11` with no upper bound.
- PyAV 19 removed that argument. Upstream: https://github.com/SYSTRAN/faster-whisper/issues/1589 and https://github.com/SYSTRAN/faster-whisper/discussions/1739
  The fix is on faster-whisper main and is not in the 1.2.1 wheel (2025-10-31). The discussion's workaround is `av<19`, or passing a float32 waveform so `transcribe()` skips `decode_audio`. Karkhana does both. Tag v1.2.1 of `transcribe.py` accepts `np.ndarray` and only calls `decode_audio` when the input is not an array.
- PyPI `av` files checked 2026-12-31: 16.1.0 has cp314 manylinux wheels. 17.1.0 and 18.1.1 publish cp311-abi3 wheels. The failed runner already installed an abi3 wheel (`av-19.1.0-cp312-abi3`) on Python 3.14, so `av>=16.1.0,<19` can resolve there. A local resolve with `faster-whisper==1.2.1` selected av 17.1.0.

## Tools used by the pipeline

- FFmpeg `silenceremove`: https://ffmpeg.org/ffmpeg-filters.html#silenceremove
  Checked locally on the static 7.0.2 build. A 2.20s tone-gap-tone file fell to 1.44s with `stop_periods=-1`, `stop_duration=0.35`, `stop_threshold=-35dB`, `stop_silence=0.12`. The same option names are in that build's filter help. Ubuntu's FFmpeg 8.0.1 (the first CI log) is a normal FFmpeg build with libass and libx264.
- faster-whisper: https://github.com/SYSTRAN/faster-whisper
  MIT license. CPU int8 via CTranslate2. Not vendored. Pinned to 1.2.1. Audio is decoded by FFmpeg before the model sees it (ADR-008), because 1.2.1's file decoder is incompatible with PyAV 19.
- espeak-ng: https://github.com/espeak-ng/espeak-ng
  GPL-3.0. Invoked as a separate program. The first CI run produced 22050 Hz mono WAVs with `-v en`.

## Motion design (not used yet)

- HyperFrames framework: https://github.com/heygen-com/hyperframes
  Apache-2.0. HTML/CSS/GSAP compositions rendered to MP4. CLI shape from the project docs: `npx hyperframes init`, `npx hyperframes add`.
- Project about page: https://hyperframes.studio/about
  Framework and CLI are Apache-2.0. HyperFrames Studio, the desktop app, is not open source. Do not vendor the Studio app.
- Motion graphics guide: https://github.com/heygen-com/hyperframes/blob/main/docs/guides/motion-graphics.mdx

Milestone 1.2 should shell out to the HyperFrames CLI for a title or lower-third, the same way this repo shells out to FFmpeg. Do not start that until the 9:16 caption artifact is green.
