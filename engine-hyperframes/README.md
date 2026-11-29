# HyperFrames engine (active default)

Pinned install of the [HyperFrames](https://hyperframes.heygen.com) CLI (`0.9.85`). All active workspace rules live in [`../AGENTS.md`](../AGENTS.md), [`../CLAUDE.md`](../CLAUDE.md), [`../SKILL.md`](../SKILL.md), and the installed skills (`/hyperframes`, `/hyperframes-cli`, `/hyperframes-registry`, `/media-use`). For mapping legacy Remotion compositions into HyperFrames, read [`../REMOTION_TO_HYPERFRAMES.md`](../REMOTION_TO_HYPERFRAMES.md).

HyperFrames renders HTML, CSS, GSAP, Canvas2D, and Three.js compositions to MP4 by seeking a deterministic timeline frame by frame (`window.__timelines` and/or `hf-seek` + `window.__hf.buildReady`), so the same source produces identical frames.

## Install & Setup Verification

```powershell
cd engine-hyperframes
npm install
cd ..
python scripts/fetch_ffmpeg.py
```

Before starting work, run the AI setup check in [`../SETUP_CHECK.md`](../SETUP_CHECK.md):

```powershell
python scripts/doctor.py
python scripts/hyperframes_cli.py doctor --json
```

> **Important:** `hyperframes doctor --json` always exits `0` even when checks report `ok: false`. Always inspect `.checks[]` (especially `Node.js` >= 22, `CLI binary`, `FFmpeg`, `FFprobe`, `Chrome`, `Frames cache`, and `Memory`).

The CLI version is pinned exactly (`0.9.85`) so projects re-render identically over time. Deliberate upgrade flow:

```powershell
cd engine-hyperframes
npm install hyperframes@<new-version> --save-exact
cd ..
python scripts/hyperframes_cli.py doctor --json
```

## Use (Always via Wrapper)

Always invoke HyperFrames through `scripts/hyperframes_cli.py`, never bare `npx hyperframes`:

```powershell
python scripts/hyperframes_cli.py doctor --json
python scripts/hyperframes_cli.py lint projects/<slug>/video
python scripts/hyperframes_cli.py check projects/<slug>/video --at 0,3,6 --snapshots --json
python scripts/hyperframes_cli.py snapshot projects/<slug>/video --review
python scripts/hyperframes_cli.py snapshot projects/<slug>/video --at 0,3,6 --no-end --output-dir projects/<slug>/render/qa
python scripts/hyperframes_cli.py preview projects/<slug>/video --background
python scripts/hyperframes_cli.py render projects/<slug>/video --output projects/<slug>/render/final.mp4 --quality delivery --workers 1
python scripts/hyperframes_cli.py audio projects/<slug>/render/final.mp4 --json
```

Why the wrapper is mandatory:

- Windows `npx` does not propagate real exit codes (see [`../LESSONS.md`](../LESSONS.md) 1.1).
- `HYPERFRAMES_CACHE_DIR` (`D:\hyperframes-cache`), `HYPERFRAMES_EXTRACT_CACHE_DIR` (`D:\hyperframes-extract-cache`), and `TEMP`/`TMP` (`D:\hyperframes-tmp`) stay off the small `C:` drive.
- Static `ffmpeg.exe` + `ffprobe.exe` in `D:\hyperframes-tools\ffmpeg\bin` (from `scripts/fetch_ffmpeg.py`) are prepended to `PATH` (`imageio-ffmpeg` lacks `ffprobe`).
- Telemetry, auto-update checks, and auto-install are disabled (`HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_NO_UPDATE_CHECK=1`, `HYPERFRAMES_NO_AUTO_INSTALL=1`, `HYPERFRAMES_AGENT=1`) because `references/` holds private study material.

## Machine Constraints & Notes

- **Always start renders with `--workers 1`** (or `--low-memory-mode`) on this 11.9 GB RAM laptop; HyperFrames auto-fallback only activates at `<= 8 GB` total RAM, while each worker spawns a Chrome process (~256 MB+).
- **Resolution scaling:** `--resolution` requires an integer Chrome `deviceScaleFactor`. Author native `1440x2560` directly in `data-width`/`data-height` instead of trying to upscale `1080x1920` by `4/3`.
- **Archive note:** `../engine/` holds the archived legacy Remotion app (`BridgeShort`, `Example30s`, `FifaVideo*`) and should not be used for new videos.
