# CONTEXT.md — Current state of the work

## Repo

- **URL**: https://github.com/Ansir15/karkhana
- **Created**: 2026-12-28
- **License**: Apache-2.0
- **Default branch**: main

## State (2026-12-30)

CI on main is red. [Run 52278644452](https://github.com/Ansir15/karkhana/actions/runs/52278644452) died in the transcribe step:

```
SyntaxError: unterminated string literal (detected at line 8)
text = seg.text.strip().replace("'", "'")
```

The Python lived in the workflow heredoc, so nothing tested it. The next step would also have cut silence after transcription and copied the video stream, so caption times would not match.

## Decision

Put the pipeline in `karkhana/reel.py` (ADR-005). Order is synthesize → cut silence → transcribe → mux 9:16 → burn SRT. The workflow only installs tools, runs pytest, runs `python -m karkhana.reel --out out`, and uploads `out/karkhana-sample-short.mp4`.

Issue creation from this run opened a confirm form and was not submitted. The backlog is ROADMAP.md until Issues exist. Do not wait on that form.

## Blockers

- This fix is not success until the workflow on the PR, then on main, is green.
- faster-whisper on espeak audio can return an empty or odd transcript. Empty fails the job on purpose. `initial_prompt` is only a hint.
- No local espeak-ng in the sandbox that wrote this change. FFmpeg tests were run here. The espeak + Whisper path runs in CI.

## Next step

1. If CI is red, fix the new failure before any feature work.
2. If CI is green, check the boxes in ROADMAP.md and raise Reliability only with the green run as evidence.
3. Then milestone 1.2: a HyperFrames title or lower-third (see RESEARCH.md). Do not vendor it.
4. Urdu and Roman Urdu captions (milestone 1.1b) are required before Phase 1 is done. They come after the motion spike only if 1.2 is smaller; otherwise do the language sample first if HyperFrames blocks on Node or a browser runtime.
