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
**Status**: Accepted  
**Decision**: The initial Reel Engine proof is a GitHub Actions workflow, not a local script.  
**Why**: Agent has no guaranteed shell; Actions is reproducible and produces downloadable artifacts.

## ADR-004 — faster-whisper + espeak-ng + FFmpeg for milestone 1
**Date**: 2026-12-28  
**Status**: Accepted  
**Decision**: Use espeak-ng for synthetic speech, faster-whisper (CPU) for transcription, FFmpeg for silence removal and caption burn-in.  
**Why**: Zero GPU requirement, pure open-source, runs on `ubuntu-latest`.
