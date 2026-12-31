# SCORECARD.md

Scores are 1 (poor) to 5 (publish-ready). Updated 2026-12-31. CI is still red, so Reliability does not go up.

| Dimension | Score | Evidence |
|---|---|---|
| Reliability | 2/5 | [Run 52278644452](https://github.com/Ansir15/karkhana/actions/runs/52278644452) died on a YAML heredoc syntax error. [Run 52675350864](https://github.com/Ansir15/karkhana/actions/runs/52675350864) passed 14 tests, then transcription raised `TypeError: unexpected keyword argument 'metadata_errors'` (`av` 19.1.0 vs faster-whisper 1.2.1). No artifact. The replacement decodes with FFmpeg and pins `av<19`. Score stays 2 until a green run exists. |
| Output quality | 2/5 | No CI artifact yet. A local render of the same command was 1080x1920, 7.59s, silence cut from 10.01s, and the SRT matched the three script lines, with caption pixels in the lower third. The picture is still a black frame. No motion design, no Urdu, no Roman Urdu. |
| Ease of use | 2/5 | One command: `python -m karkhana.reel --out out`, documented in [docs/reel-engine.md](docs/reel-engine.md). It still needs FFmpeg, espeak-ng, fonts, and a Whisper download. The PyAV pin is in requirements, not something the caller passes. It does not take a real video. |
| Uniqueness | 2/5 | JSON stage envelopes are the start of the pipeline product, and the niche is multilingual shorts. The demo itself is still a normal open-source speech-to-caption path. HyperFrames is not wired in. |

## Checklist

| Item | Status | Notes |
|------|--------|-------|
| Public repo | yes | https://github.com/Ansir15/karkhana |
| Apache-2.0 LICENSE | yes | GPL tools are invoked, not vendored |
| Milestone 1 CI green | no | runs 52278644452 and 52675350864 failed |
| 9:16 sample artifact | local only | not uploaded by CI |
| Tests for SRT, silence, and the PCM handoff | written | 18 passed locally; CI has not run them yet |
| HyperFrames | no | after 1.1 |
| Urdu / Roman Urdu | no | milestone 1.1b |
