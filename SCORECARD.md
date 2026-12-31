# SCORECARD.md

Scores are 1 (poor) to 5 (publish-ready). Updated 2026-12-31 after the first green PR run.

| Dimension | Score | Evidence |
|---|---|---|
| Reliability | 3/5 | [Run 52897439431](https://github.com/Ansir15/karkhana/actions/runs/52897439431) on PR #1 passed: 18 tests, then `OK 1080x1920 duration=7.588s captions=1 silence=10.008s->7.588s`, artifact `karkhana-sample-short` (117937 bytes). Earlier failures: [52278644452](https://github.com/Ansir15/karkhana/actions/runs/52278644452) (heredoc syntax) and [52675350864](https://github.com/Ansir15/karkhana/actions/runs/52675350864) (PyAV 19 vs faster-whisper 1.2.1). Still one happy path, and the Whisper download is unauthenticated. |
| Output quality | 3/5 | The green render is 1080x1920 with silence cut from 10.008s to 7.588s and one caption cue. A local run of the same command transcribed the three script lines exactly and painted caption pixels in the lower third. The picture is still a black frame. No motion design, no Urdu, no Roman Urdu. |
| Ease of use | 2/5 | One command: `python -m karkhana.reel --out out`, documented in [docs/reel-engine.md](docs/reel-engine.md). It still needs FFmpeg, espeak-ng, fonts, and a Whisper download. It does not take a real video. |
| Uniqueness | 2/5 | JSON stage envelopes are the start of the pipeline product, and the niche is multilingual shorts. The demo itself is still a normal open-source speech-to-caption path. HyperFrames is not wired in. |

## Checklist

| Item | Status | Notes |
|------|--------|-------|
| Public repo | yes | https://github.com/Ansir15/karkhana |
| Apache-2.0 LICENSE | yes | GPL tools are invoked, not vendored |
| Milestone 1 CI green | PR yes | run 52897439431; main updates after merge |
| 9:16 sample artifact | yes | artifact `karkhana-sample-short` on that run |
| Tests for SRT, silence, and the PCM handoff | yes | 18 passed in that run |
| HyperFrames | no | after 1.1 is on main |
| Urdu / Roman Urdu | no | milestone 1.1b |
