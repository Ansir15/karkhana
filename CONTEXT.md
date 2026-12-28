# CONTEXT.md — Current state of the work

## Repo

- **URL**: https://github.com/Ansir15/karkhana
- **Created**: 2026-12-28
- **License**: Apache-2.0
- **Default branch**: main

## Decision log for this bootstrap

**Why create the repo public immediately**  
North Star requires an open-source platform. Public from day one so CI artifacts and demos are visible.

**Why Apache-2.0**  
Permissive, patent grant, compatible with most AI/ML tooling, standard for infrastructure projects.

**Why GitHub Actions for the first milestone**  
No local shell is assumed for the agent. Actions give a reproducible, free (for public repos) environment with apt packages (espeak-ng, ffmpeg) and Python (faster-whisper).

**Why start with speech synthesis + silence cutting + caption burn-in**  
It proves the core Reel Engine pipeline (audio → text → cleaned video → burned captions) without depending on real user video or GPU. HyperFrames / motion design is the natural next layer once this green-path exists.

## Current status

- [x] Public repo created
- [x] LICENSE (Apache-2.0)
- [x] CLAUDE.md (North Star)
- [x] CONTEXT.md / ROADMAP.md / DECISIONS.md / SCORECARD.md
- [ ] First CI workflow green (sample video → captions → 9:16 artifact)

## Next step (do this next)

Implement `.github/workflows/reel-engine-milestone1.yml` that:

1. Installs espeak-ng, ffmpeg, python3, pip
2. Generates a short sample audio with pauses via espeak-ng
3. Turns it into a 9:16 black video with the audio
4. Runs faster-whisper (tiny or base) to get timestamps
5. Uses FFmpeg `silenceremove` + `drawtext` (or ass/srt) to cut silences and burn captions
6. Uploads the final MP4 as a workflow artifact named `karkhana-sample-short.mp4`

After it is green, update SCORECARD.md and move to HyperFrames integration planning.
