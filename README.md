# Claude Animated Shorts

> **Rules for AI:** read [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) first, verify the environment with [`SETUP_CHECK.md`](SETUP_CHECK.md), and check [`LESSONS.md`](LESSONS.md) before modifying timelines or rendering. For migrating legacy Remotion patterns, read [`REMOTION_TO_HYPERFRAMES.md`](REMOTION_TO_HYPERFRAMES.md).

This repository is a **HyperFrames** video production workspace plus the adapted **"Cartoon 3D / Animated Story Short"** skill and private visual reference studies.

Every active video is authored as deterministic HTML, CSS, GSAP, Canvas2D, or Three.js compositions inside `projects/<slug>/video/` and rendered frame-by-frame to MP4 using the pinned HyperFrames CLI (`0.9.85`) in [`engine-hyperframes/`](engine-hyperframes/README.md).

## Engine

- **HyperFrames (`engine-hyperframes/`, active engine)**: HTML, CSS, GSAP (`window.__timelines`), and Three.js/Canvas (`hf-seek` + `window.__hf.buildReady`) rendered deterministically via [`scripts/hyperframes_cli.py`](scripts/hyperframes_cli.py). Includes built-in static linting, headless Chrome layout/contrast/motion checks, contact-sheet review snapshots, audio loudness/onset analysis, and MP4/WebM encoding.
- **Legacy archive (`engine/`, `templates/bridge/`, `templates/html/`, read-only)**: older Remotion (`BridgeShort`, `Example30s`, `FifaVideo1-3`) and standalone HTML (`window.setTime`) codebases retained strictly for historical reference and porting patterns to HyperFrames. Do not start new videos on Remotion.

## What this makes

Edited videos with intentional pacing, camera/object motion, typography, sound, and verified MP4 metadata — not slide decks, PPTX files, or static images with fades.

- Every new story video starts with reference study (`references/STYLE_BIBLE.md`, `references/reports/`), storylines (`STORYLINES.md`), and a numeric visual spec (`SPEC.md`).
- Every scene has primary visible motion (`fromTo` GSAP timelines or deterministic `hf-seek` camera/world motion), never opacity fades alone.
- Quality is enforced before and after encoding (`check --snapshots --json`, `snapshot --review`, `ffprobe`, decoded frame checks, and `audio --json`).

## Workspace map

| Path | What it is |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | AI operating rules, visual standards, pre-render gates, and repo policy |
| `SKILL.md` | Full animated story short pipeline ported to HyperFrames (story, look targets, Three.js/2D, audio, QA) |
| `REMOTION_TO_HYPERFRAMES.md` | Complete migration guide mapping Remotion APIs, post-processing, audio, and CLI flags to HyperFrames |
| `SETUP_CHECK.md` | Step-by-step AI verification checklist for validating local tools, paths, caches, skills, and docs |
| `LESSONS.md` | Real machine and render failures with concrete adaptations (HyperFrames active + Remotion archive) |
| `engine-hyperframes/` | Pinned HyperFrames CLI (`0.9.85`) install; active engine for all videos |
| `scripts/` | `hyperframes_cli.py`, `new_project.py`, `doctor.py`, `fetch_ffmpeg.py` (plus legacy archive scripts) |
| `templates/project/` | `PROJECT.md` template used by `scripts/new_project.py` |
| `templates/audio/` | Synthesized Python audio pipeline (`sfx_gen.py`, `music.py`, `mix.py`) outputting WAV stems for `<audio>` |
| `templates/scripts/` | Visual QA helpers (`sbs_sheet.py`, `short_qa.py`) and legacy bridge tools |
| `projects/` | One folder per video (`PROJECT.md`, `naskah.md`, `video/`, `render/`) |
| `projects/hf-smoke/` | Working HyperFrames smoke test (8 s, 1080x1920, 3 sub-compositions, QA stills + `render/final.mp4`) |
| `references/` | Private style bible, 7 measured look-match reports, contact sheets, and frames (**do not upload/publish**) |
| `engine/`, `templates/bridge/`, `templates/html/` | Archived legacy Remotion app and HTML starter kept only as porting/historical reference |

## Quick start & AI setup check

On a fresh machine or before starting work:

```powershell
python -m pip install -r requirements.txt
cd engine-hyperframes
npm install
cd ..
python scripts/fetch_ffmpeg.py
python scripts/doctor.py
python scripts/hyperframes_cli.py doctor --json
```

Read [`SETUP_CHECK.md`](SETUP_CHECK.md) so the AI verifies `.ok` and `.checks[]` (Node `>= 22`, HyperFrames `0.9.85`, static `ffmpeg.exe` + `ffprobe.exe` in `D:\hyperframes-tools\ffmpeg\bin`, Chrome headless shell in `D:\hyperframes-cache`, `D:` cache/temp space, and RAM constraints requiring `--workers 1`).

## Inspect the HyperFrames reference project

[`projects/hf-smoke/`](projects/hf-smoke/PROJECT.md) is the working HyperFrames smoke test (`8.0 s`, `1080x1920`, 3 sub-compositions in `video/compositions/`):

```powershell
# lint + headless Chrome layout/motion/contrast check + annotated snapshots
python scripts/hyperframes_cli.py check projects/hf-smoke/video --at 0,0.5,2.6,5.6,7.9 --snapshots --json

# capture review sheets (beats, seam strips, phone preview)
python scripts/hyperframes_cli.py snapshot projects/hf-smoke/video --review

# open live Studio preview (background server)
python scripts/hyperframes_cli.py preview projects/hf-smoke/video --background

# render MP4 safely with 1 worker on limited RAM
python scripts/hyperframes_cli.py render projects/hf-smoke/video --output projects/hf-smoke/render/final.mp4 --quality delivery --workers 1
```

## Start a new video

`python scripts/new_project.py` defaults to `--kind hyperframes`:

```powershell
# portrait short (1080x1920, default)
python scripts/new_project.py my-short --title "My Short"

# landscape presentation / explainer (1920x1080)
python scripts/new_project.py my-explainer --title "My Explainer" --resolution landscape

# blank project docs only (PROJECT.md, naskah.md, aset/)
python scripts/new_project.py notes --title "Notes" --kind blank
```

Workflow for every new video:

```powershell
# 1. preview & iterate
python scripts/hyperframes_cli.py preview projects/my-short/video --background
python scripts/hyperframes_cli.py lint projects/my-short/video

# 2. pass all automated gates and inspect PNGs
python scripts/hyperframes_cli.py check projects/my-short/video --at 0,2,4,6 --snapshots --json
python scripts/hyperframes_cli.py snapshot projects/my-short/video --review

# 3. render final MP4 and verify output
python scripts/hyperframes_cli.py render projects/my-short/video --output projects/my-short/render/final.mp4 --quality delivery --workers 1
python scripts/hyperframes_cli.py audio projects/my-short/render/final.mp4 --json
```

## Rules that stay true

- Always invoke the CLI via `python scripts/hyperframes_cli.py` (never bare `npx hyperframes`).
- Always pass `--workers 1` for local renders on this 11.9 GB RAM machine.
- No em dashes in prose or scripts; active verbs, one paragraph one idea, numbers require a source.
- Every scene needs visible primary motion (not opacity fades alone).
- Foreground over busy backgrounds requires a scrim; preserve safe zones and minimum type floors (`28 px` at `1080`).
- Past project folders (`projects/data-sains-review-5min/`, `projects/example-30s/`, `projects/fifa-posisi-5min/`) are archived read-only history; do not modify them during other tasks.

## License

The code and docs are MIT (see [`LICENSE`](LICENSE)). Reference frames and reports in `references/` are private study material only.
