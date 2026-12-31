# CONTEXT.md — Current state of the work

## Repo

- **URL**: https://github.com/Ansir15/karkhana
- **Created**: 2026-12-28
- **License**: Apache-2.0
- **Default branch**: main

## State (2026-12-31)

CI on main is red. Two failed runs of Reel Engine Milestone 1:

1. [Run 52278644452](https://github.com/Ansir15/karkhana/actions/runs/52278644452) — `SyntaxError` in the workflow heredoc. Fixed on PR #1 by moving the pipeline into `karkhana/reel.py`.
2. [Run 52675350864](https://github.com/Ansir15/karkhana/actions/runs/52675350864) on PR #1 — pytest 14 passed, then `python -m karkhana.reel` died in faster-whisper:

```
TypeError: open() got an unexpected keyword argument 'metadata_errors'
```

`faster-whisper==1.2.1` calls `av.open(..., metadata_errors="ignore")`. The runner resolved `av==19.1.0`, which removed that argument. No artifact was uploaded.

Open PR: https://github.com/Ansir15/karkhana/pull/1 (`fix/reel-milestone-1`).

## Decision

ADR-008. Decode the cut WAV with FFmpeg and pass a float32 array into faster-whisper so PyAV is not on the transcription path. Also pin `av>=16.1.0,<19`. Do not wait for an unreleased faster-whisper 1.2.2.

Local check on 2026-12-31, espeak-ng 1.51 + faster-whisper tiny + FFmpeg 7.0.2: `1080x1920`, duration 7.59s, silence `10.01s -> 7.59s`, one caption cue matching the three script lines, caption pixels in the lower third. That is not CI.

Issue creation previously opened a confirm form and was not submitted. The backlog stays ROADMAP.md until an Issue exists. Do not block the CI fix on that.

## Blockers

- This fix is not success until the workflow on the PR, then on main, is green.
- Hugging Face downloads are unauthenticated. Model load retries three times. A hub outage can still fail the job.
- No Urdu, Roman Urdu, or HyperFrames yet. Phase 1 is not done.

## Next step

1. Push the PyAV workaround to `fix/reel-milestone-1` and wait for the workflow.
2. If it is red, fix that failure before any feature work.
3. If it is green, merge the PR, check the 1.1 boxes in ROADMAP.md, and raise Reliability in SCORECARD.md with the green run as evidence.
4. Then the smaller of milestone 1.2 (HyperFrames title, not vendored) or 1.1b (Urdu / Roman Urdu). Prefer 1.2 only if it does not need a new runtime the runner cannot install. Otherwise ship a second language sample first.
