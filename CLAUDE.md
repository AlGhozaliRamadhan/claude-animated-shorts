# CLAUDE.md: HyperFrames Video Workspace

This repository produces deterministic **HyperFrames** videos (`HTML + CSS + GSAP / Three.js -> MP4`). All new work uses HyperFrames via [`engine-hyperframes/`](engine-hyperframes/README.md) and [`scripts/hyperframes_cli.py`](scripts/hyperframes_cli.py). Remotion (`engine/`) and standalone HTML timelines (`templates/html/`) are archived legacy workflows only.

## Read First

1. [`AGENTS.md`](AGENTS.md) — master AI workflow rules, visual craft rules, project structure, and pre-render gates.
2. [`SETUP_CHECK.md`](SETUP_CHECK.md) — mandatory AI verification protocol to confirm the local HyperFrames setup and workspace docs are valid.
3. [`REMOTION_TO_HYPERFRAMES.md`](REMOTION_TO_HYPERFRAMES.md) — exact mapping from Remotion (`BridgeShort`, `ThreeCanvas`, `useCurrentFrame`, `delayRender`, `render_remotion.py`) to HyperFrames (`window.__timelines`, `hf-seek`, `window.__hf.buildReady`, `hyperframes_cli.py`).
4. [`SKILL.md`](SKILL.md) — animated 3D/2D story short production pipeline built for HyperFrames.
5. [`LESSONS.md`](LESSONS.md) — recorded machine and render failures with exact adaptations.

## Non-Negotiable Rules

- **Always run HyperFrames through the Python wrapper**: use `python scripts/hyperframes_cli.py <cmd>`, never bare `npx hyperframes` (Windows `npx` swallows exit codes, and the wrapper redirects cache/temp to `D:` plus static `ffmpeg`/`ffprobe` in `D:\hyperframes-tools\ffmpeg\bin`).
- **Verify setup honestly**: `hyperframes doctor --json` always exits `0`; always inspect `.ok` and `.checks[]` as documented in [`SETUP_CHECK.md`](SETUP_CHECK.md).
- **Use `--workers 1` for local renders** on this 11.9 GB RAM laptop (or `--low-memory-mode`).
- **Follow the HyperFrames determinism contract**: register `window.__timelines[id]` paused after building tweens (with `fromTo`, never `from`), or drive Three.js/Canvas deterministically from `t` inside `hf-seek` + `window.__hf.buildReady`. Never use `Date.now()`, unseeded `Math.random()`, `requestAnimationFrame` clocks, CSS `transition`, or live network fetches.
- **Do not touch archived past projects** (`projects/data-sains-review-5min/`, `projects/example-30s/`, `projects/fifa-posisi-5min/`, `projects/hf-smoke/`) unless explicitly asked.
- **Keep `references/` private**: never upload, publish, or send study materials to external services.
