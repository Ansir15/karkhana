# SCORECARD.md

Scores are 1 (poor) to 5 (publish-ready). Updated 2026-12-30, before the fix had a green run.

| Dimension | Score | Evidence |
|---|---|---|
| Reliability | 2/5 | The only CI run failed: [run 52278644452](https://github.com/Ansir15/karkhana/actions/runs/52278644452). Transcribe exited immediately with `SyntaxError: unterminated string literal` and uploaded nothing. The replacement pipeline fails if the SRT is empty or the MP4 is not 1080x1920. Score stays 2 until a green run exists. |
| Output quality | 2/5 | No green artifact yet. The new path burns an SRT after silence removal so times can match the cut. The picture is still a black frame. No motion design, no Urdu, no Roman Urdu, and no check that the transcript matches the script. |
| Ease of use | 2/5 | One command: `python -m karkhana.reel --out out`, documented in [docs/reel-engine.md](docs/reel-engine.md). It still needs FFmpeg, espeak-ng, fonts, and a Whisper download. It does not take a real video. |
| Uniqueness | 2/5 | JSON stage envelopes are the start of the pipeline product, and the niche is multilingual shorts. The demo itself is still a normal open-source speech-to-caption path. HyperFrames is not wired in. |

## Checklist

| Item | Status | Notes |
|------|--------|-------|
| Public repo | yes | https://github.com/Ansir15/karkhana |
| Apache-2.0 LICENSE | yes | GPL tools are invoked, not vendored |
| Milestone 1 CI green | no | run 52278644452 failed |
| 9:16 sample artifact | no | |
| Tests for SRT and silence filter | written | not green in CI yet |
| HyperFrames | no | after 1.1 |
| Urdu / Roman Urdu | no | milestone 1.1b |
