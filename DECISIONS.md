# DECISIONS.md — Architecture Decision Records

## ADR-001 — Public repo from day one
**Date**: 2026-12-28  
**Status**: Accepted  
**Context**: North Star demands open-source.  
**Decision**: Create `Ansir15/karkhana` as public.  
**Consequences**: CI minutes free for public repos; anyone can watch progress.

## ADR-002 — Apache-2.0
**Date**: 2026-12-28  
**Status**: Accepted  
**Decision**: Use Apache License 2.0.  
**Why**: Patent grant + broad compatibility.

## ADR-003 — First pipeline lives in GitHub Actions
**Date**: 2026-12-28  
**Status**: Superseded by ADR-005  
**Decision**: The initial Reel Engine proof is a GitHub Actions workflow, not a local script.  
**Why**: Agent has no guaranteed shell; Actions is reproducible and produces downloadable artifacts.

## ADR-004 — faster-whisper + espeak-ng + FFmpeg for milestone 1
**Date**: 2026-12-28  
**Status**: Accepted  
**Decision**: Use espeak-ng for synthetic speech, faster-whisper (CPU) for transcription, FFmpeg for silence removal and caption burn-in.  
**Why**: Zero GPU requirement, pure open-source, runs on `ubuntu-latest`.

## ADR-005 — Python stages, workflow is only a runner
**Date**: 2026-12-30  
**Status**: Accepted  
**Context**: Run 52278644452 failed in one second. A `str.replace` inside the workflow heredoc was not valid Python. Caption code in YAML cannot be unit tested, and silence was going to be cut after transcription with `-c:v copy`, so timestamps would not match the picture.  
**Decision**: The pipeline lives in `karkhana/` and reads/writes JSON stage envelopes. `.github/workflows/reel-engine-milestone1.yml` installs tools, runs pytest, runs `python -m karkhana.reel`, and uploads the MP4. Silence is removed from the WAV before faster-whisper.  
**Consequences**: Tests cover SRT formatting, the silence filter, and a real FFmpeg burn without downloading Whisper. The workflow no longer embeds Python.

## ADR-006 — HyperFrames is the motion layer, after 1.1 is green
**Date**: 2026-12-30  
**Status**: Accepted  
**Decision**: Milestone 1.2 will call the HyperFrames CLI (`heygen-com/hyperframes`, Apache-2.0) for a title or lower-third. Do not vendor it. Do not use HyperFrames Studio (not open source).  
**Why**: It is the open-source motion tool named in the North Star, and it renders deterministic MP4s from HTML. Starting it before a green caption artifact splits the failing CI fix.

## ADR-007 — Do not vendor GPL tools
**Date**: 2026-12-30  
**Status**: Accepted  
**Decision**: espeak-ng (GPL-3.0) and FFmpeg are system dependencies invoked by argument list, never copied into this repo. faster-whisper (MIT) is a pinned Python dependency.  
**Why**: Keeps the Apache-2.0 repo free of copied GPL source.

## ADR-008 — Decode speech with FFmpeg, not PyAV
**Date**: 2026-12-31
**Status**: Accepted
**Context**: Run 52675350864 installed `faster-whisper==1.2.1` and `av==19.1.0`. Transcription then raised `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. PyAV 19 removed that argument. The 1.2.1 wheel still passes it. No 1.2.2 release contains the upstream fix.
**Decision**: `transcribe()` decodes the cut WAV with FFmpeg to 16 kHz mono float32 and passes the array to `WhisperModel.transcribe`. `requirements.txt` also pins `av>=16.1.0,<19` so a file-path decode inside the library still works. An empty transcript is retried once without the initial prompt, then fails. Model load retries transient errors three times.
**Consequences**: The pipeline does not depend on the PyAV 19 keyword. Tests cover the array handoff without downloading weights. A local espeak render produced a 1080x1920 MP4 whose caption text matched the three script lines. CI is still the gate.

