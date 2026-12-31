# CONTEXT.md — Current state of the work

## Repo

- **URL**: https://github.com/Ansir15/karkhana
- **Created**: 2026-12-28
- **License**: Apache-2.0
- **Default branch**: main

## State (2026-12-31)

Milestone 1.1 rendered in CI.

- [Run 52278644452](https://github.com/Ansir15/karkhana/actions/runs/52278644452) failed: Python lived in the workflow heredoc and raised `SyntaxError`.
- [Run 52675350864](https://github.com/Ansir15/karkhana/actions/runs/52675350864) failed: `faster-whisper==1.2.1` called `av.open(metadata_errors=...)` and the runner had `av==19.1.0`.
- [Run 52897439431](https://github.com/Ansir15/karkhana/actions/runs/52897439431) on PR #1 passed. 18 tests. Render line: `OK 1080x1920 duration=7.588s captions=1 silence=10.008s->7.588s`. Artifact `karkhana-sample-short` (117937 bytes). Installed `av-18.1.1`.

Open PR: https://github.com/Ansir15/karkhana/pull/1 (`fix/reel-milestone-1`). Not merged yet. Main is still the red skeleton until the merge, and the merge will start a `main` run.

## Decision

ADR-008. Decode with FFmpeg and pass float32 samples. Pin `av>=16.1.0,<19`. Do not bump faster-whisper off 1.2.1 until a release contains the PyAV 19 fix.

Issue creation from an earlier run opened a confirm form and was not submitted. ROADMAP.md is the checklist. Do not block the merge on an Issue.

## Blockers

- Main does not have the green pipeline until PR #1 merges and its push run passes.
- Hugging Face downloads are unauthenticated. A hub outage can still fail a later run.
- No Urdu, Roman Urdu, or HyperFrames. Phase 1 is not done.

## Next step

1. Merge PR #1 after this docs commit is green.
2. Wait for the `main` workflow. If it fails, fix that before any feature.
3. Then milestone 1.2: shell out to the HyperFrames CLI (Apache-2.0, not vendored) for one title card on the sample short. If the runner cannot install Node for that in one workflow change, do milestone 1.1b first: an Urdu or Roman Urdu espeak voice and a second caption artifact, still with no paid API.
