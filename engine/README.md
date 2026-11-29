# Engine (ARCHIVED LEGACY REMOTION)

> **ARCHIVED / LEGACY ENGINE — DO NOT USE FOR NEW VIDEOS.**
>
> All active and new videos in this workspace use **HyperFrames** in [`../engine-hyperframes/`](../engine-hyperframes/README.md) (`projects/<slug>/video/` via [`../scripts/hyperframes_cli.py`](../scripts/hyperframes_cli.py)).
> Read [`../AGENTS.md`](../AGENTS.md), [`../REMOTION_TO_HYPERFRAMES.md`](../REMOTION_TO_HYPERFRAMES.md), and [`../SETUP_CHECK.md`](../SETUP_CHECK.md).

This folder holds the archived Remotion application (`remotion@4.0.540`, `@remotion/three`, `@react-three/fiber`, `@react-three/postprocessing`, `three@0.178.0`) strictly so past historical projects (`BridgeShort`, `Example30s`, `FifaVideo1-3`) remain inspectable and reproducible if ever needed.

## Historical Reference Only

- **Do not create new projects here.** Use `python scripts/new_project.py <slug> --title "<Title>"` (which defaults to HyperFrames).
- **Porting patterns to HyperFrames:** see [`../REMOTION_TO_HYPERFRAMES.md`](../REMOTION_TO_HYPERFRAMES.md) and [`../SKILL.md`](../SKILL.md) for converting `Bridge.tsx`, `story.ts`, `world.ts`, `ink.ts`, `lensblur.ts`, `grade.ts`, and `TypeTest.tsx` to `hf-seek` + `window.__hf.buildReady` + `window.__timelines`.
- **Pinned stack warning:** if you ever need to inspect or re-run an archived composition (`Example30s`, `BridgeShort`), keep `engine/package.json` versions pinned exactly, run `npm run typecheck`, and render via `python ../scripts/render_remotion.py ... --concurrency 1` (see [`../LESSONS.md`](../LESSONS.md) Section 6).

## Archived Commands (Only for Historical Reproduction)

Run from `engine/` only when explicitly maintaining an archived Remotion project:

```powershell
npm run typecheck
npm run compositions
python ../scripts/render_remotion.py --still Example30s ../projects/example-30s/render/qa/f030.png --frame 30 --scale 0.5
python ../scripts/render_remotion.py Example30s ../projects/example-30s/render/final.mp4 --scale 1.0 --concurrency 1
```
