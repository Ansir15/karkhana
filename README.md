# Karkhana

**Open-source AI content automation platform**  
One raw input becomes publish-ready content through modular pipelines.

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

## Vision

See [CLAUDE.md](CLAUDE.md) for the full North Star, phases, autonomy rules and limits.

## Phases

1. **Reel Engine** — raw video → captioned, motion-designed shorts *(current)*
2. **Clipper** — long video → many ranked shorts
3. **Repurposer** — transcript → threads, articles, posts, thumbnails
4. **Pipeline Builder** — visual web dashboard + reusable templates
5. **Developer layer** — CLI, API, plugin system, MCP server
6. **Learning loop** — feedback improves templates

## Current milestone

First green path in CI:

- Generate sample speech (espeak-ng)
- Transcribe (faster-whisper)
- Cut silences (FFmpeg)
- Burn captions
- Emit 9:16 MP4 artifact

See [CONTEXT.md](CONTEXT.md) and [ROADMAP.md](ROADMAP.md).

## License

Apache-2.0 — see [LICENSE](LICENSE).
