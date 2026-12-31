# Karkhana

**Open-source AI content automation platform**  
One raw input becomes publish-ready content through modular pipelines.

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Reel Engine](https://github.com/Ansir15/karkhana/actions/workflows/reel-engine-milestone1.yml/badge.svg)](https://github.com/Ansir15/karkhana/actions/workflows/reel-engine-milestone1.yml)

## Vision

See [CLAUDE.md](CLAUDE.md) for the North Star, phases, and limits.

## Phases

1. **Reel Engine** — raw video → captioned (English, Urdu, Roman Urdu), motion-designed shorts *(current)*
2. **Clipper** — long video → many ranked shorts
3. **Repurposer** — transcript → threads, articles, posts, thumbnails
4. **Pipeline Builder** — visual web dashboard + reusable templates
5. **Developer layer** — CLI, API, plugin system, MCP server
6. **Learning loop** — feedback improves templates

## Reel Engine demo

Needs FFmpeg, espeak-ng, and DejaVu Sans. The core does not call a paid API.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt -r requirements.txt
python -m pytest -q
python -m karkhana.reel --out out
```

That writes `out/karkhana-sample-short.mp4` (1080x1920) and JSON stage files. Details: [docs/reel-engine.md](docs/reel-engine.md).

CI runs the same command and uploads the MP4.

## System tools

Invoked as separate programs, not copied into this repo:

- [FFmpeg](https://ffmpeg.org/)
- [espeak-ng](https://github.com/espeak-ng/espeak-ng) (GPL-3.0)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT), pinned in [requirements.txt](requirements.txt)

## License

Apache-2.0 — see [LICENSE](LICENSE).
