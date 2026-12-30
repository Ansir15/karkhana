# ROADMAP.md

## Phase 1 — Reel Engine (current)

### Milestone 1.1 — Green path in CI (this sprint)
- [ ] Sample video generation (espeak-ng + FFmpeg)
- [ ] Transcription (faster-whisper)
- [ ] Silence cutting before caption timestamps
- [ ] Caption burn-in
- [ ] 9:16 MP4 artifact
- [ ] Unit tests for SRT and the silence filter

Code for this milestone is in `karkhana/reel.py`. It is done only when CI on `main` is green.

### Milestone 1.1b — Caption languages
Phase 1 is not done until all three exist. English is the 1.1 sample.
- [ ] English captions on a real render (1.1)
- [ ] Urdu captions
- [ ] Roman Urdu captions

### Milestone 1.2 — Motion design
- [ ] HyperFrames CLI (Apache-2.0, not the Studio app), shelled out, not vendored
- [ ] Simple title or lower-third on the sample short
- [ ] Brandable template skeleton

### Milestone 1.3 — Real input path
- [ ] Accept arbitrary video/audio input
- [ ] Scene / highlight ranking (basic)
- [ ] Vertical reframing with face tracking (optional)

## Phase 2 — Clipper
Long-form → many ranked shorts.

## Phase 3 — Repurposer
Transcript → threads / articles / posts / thumbnails.

## Phase 4 — Pipeline Builder
Visual dashboard + reusable templates.

## Phase 5 — Developer layer
CLI, API, plugins, MCP server.

## Phase 6 — Learning loop
Feedback and results improve templates.
