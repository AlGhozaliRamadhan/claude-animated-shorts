# Remotion to HyperFrames Migration Guide

This document defines how every part of the legacy Remotion workspace (`engine/`, `templates/bridge/`, `scripts/render_remotion.py`) maps into **HyperFrames** (`engine-hyperframes/`, `projects/<slug>/video/`, `scripts/hyperframes_cli.py`).

> **Scope note:** This workspace now defaults to HyperFrames for all new and migrated projects. Past finished project folders (`projects/example-30s/`, `projects/fifa-posisi-5min/`, `projects/data-sains-review-5min/`, `projects/hf-smoke/`) and the legacy `engine/` source remain read-only historical references unless explicitly ported.

---

## 1. Workspace & CLI Mapping

| Legacy Remotion | HyperFrames Replacement | Notes |
|---|---|---|
| `engine/` (`remotion@4.0.540`) | `engine-hyperframes/` (`hyperframes@0.9.85`) | Pinned CLI; no React/Webpack/bundler step needed for standard compositions |
| `python scripts/new_project.py <slug> --kind remotion` | `python scripts/new_project.py <slug>` (default `--kind hyperframes`) | Scaffolds `projects/<slug>/video/` + `PROJECT.md` + `naskah.md`; pass `--resolution portrait\|landscape\|square` |
| `engine/video-registry.json` + `engine/src/videos/registry.ts` | `projects/<slug>/video/index.html` + `compositions/*.html` | Root `index.html` mounts scenes via `data-composition-src="compositions/<scene>.html"` |
| `python scripts/render_remotion.py --still <Comp> out.png --frame N` | `python scripts/hyperframes_cli.py snapshot <dir> --at <sec>` | Also `--range START,END --frames N`, `--zoom "#selector"`, and `--review` |
| `npm run typecheck` + `npm run compositions` | `python scripts/hyperframes_cli.py lint` & `check --snapshots --json` | `check` covers lint, runtime JS/network errors, layout, WCAG contrast, craft, audio, and `*.motion.json` |
| `python scripts/render_remotion.py <Comp> final.mp4 --concurrency 1` | `python scripts/hyperframes_cli.py render <dir> --output final.mp4 --workers 1` | Wrapper routes `TEMP`/`TMP` and caches to `D:` and prepends `D:\hyperframes-tools\ffmpeg\bin` |
| `--scale 1.3333` (`1080x1920 -> 1440x2560`) | Author root natively at `data-width="1440" data-height="2560"` | HyperFrames `--resolution` requires integer scale (`2x` = 4K works; `4/3` for 1080->1440 does not) |
| `REMOTION_TMP=D:\remotion-tmp` | `HYPERFRAMES_CACHE_DIR`, `HYPERFRAMES_EXTRACT_CACHE_DIR`, `TEMP`/`TMP` on `D:` | Handled automatically by `scripts/hyperframes_cli.py` |

---

## 2. Core Runtime Contract Mapping

| Remotion Pattern | HyperFrames Equivalent |
|---|---|
| `useCurrentFrame()` + `useVideoConfig()` | **DOM/GSAP scenes:** `gsap.timeline({ paused: true })` registered on `window.__timelines["<id>"]`.<br>**Three.js / Canvas2D scenes:** `window.addEventListener("hf-seek", (e) => { renderAt(e.detail.time); })` where `frame = e.detail.time * fps`. |
| `delayRender()` / `continueRender()` | `window.__hf = window.__hf \|\| {}; window.__hf.buildReady["<key>"] = setupPromise;` (plus `document.fonts.ready` before registering `window.__timelines`, and `e.detail.waitUntil(promise)` synchronously inside `hf-seek` for async GPU/image work). |
| `<AbsoluteFill>` + `<Sequence from durationInFrames>` | `<div id="scene" class="clip" data-start="0" data-duration="4" data-track-index="1">` or sub-composition `<div id="scene" data-composition-id="scene" data-composition-src="compositions/scene.html" data-start="0" data-duration="4">`. |
| `interpolate(frame, ...)` & `Easing` | **GSAP:** `tl.fromTo(el, { ... }, { ..., duration, ease }, absSec)` (never `gsap.from`).<br>**Math/Canvas/3D:** deterministic pure functions of `t` (`smooth`, `easeOut`, closed-form springs). |
| `staticFile("...")` + `@font-face` | Relative paths `assets/...` (no leading `/`) in both `index.html` and `compositions/*.html`. Vendor local `.woff2` files in `video/assets/fonts/` with `@font-face`, or use HyperFrames bundled font families. |
| `getInputProps()` | Declare schema on `<html>` with `data-composition-variables='[...]'`, override per host via `data-variable-values='{...}'` or CLI `--variables '{...}'`, and read via `window.__hyperframes.getVariables()`. |
| `frameMap` excerpt wrapper (`Example30s`) | Either pass `tau(t)` / segment mapping inside `story.js` driven by `e.detail.time`, or mount trimmed `<video>` / sub-compositions with `data-start`, `data-duration`, and `data-media-start`. |

### Rules that prevent silent HyperFrames render bugs

1. **ID parity:** The sub-composition host's `id`, host `data-composition-id`, `<template>` `#root`'s `data-composition-id`, and `window.__timelines["<id>"]` key must match exactly. A mismatch causes a 45 s stall per scene and static frames.
2. **Register timelines last:** Build every tween (and await `document.fonts.ready` if measuring layout) BEFORE setting `window.__timelines[id] = tl`.
3. **Never `.add()` scene timelines onto root:** HyperFrames activates sibling compositions automatically; nesting seeks scenes twice.
4. **Never tween `display`, `visibility`, or `autoAlpha` on `.clip`:** Animate a child inside the `.clip`.
5. **No `requestAnimationFrame` loops, `Date.now()`, unseeded `Math.random()`, or CSS `transition`:** `Date.now()` and `performance.now()` freeze to the seek time during render; seed procedural choices (`mulberry32` / index hash).

---

## 3. Porting Legacy Bridge 3D (`templates/bridge/` -> HyperFrames)

The legacy `templates/bridge/` folder contains the proven three.js toon world (`Bridge.tsx`, `story.ts`, `world.ts`, `build.ts`, `paint.ts`, `toon.ts`, `cast.ts`, `cardshade.ts`, `lights.ts`, `shade.ts`, `ink.ts`, `lensblur.ts`, `grade.ts`). In HyperFrames, the React/Remotion shell is removed while the Three.js/Canvas/GLSL math ports directly to browser ES modules:

1. **Remove React & Remotion wrappers (`Bridge.tsx` -> `video/assets/js/stage.js`):**
   - Replace `<ThreeCanvas>` + `@react-three/fiber` + `@react-three/postprocessing` with vanilla `THREE.WebGLRenderer`, `THREE.PerspectiveCamera`, `THREE.Scene`, and `postprocessing` (`EffectComposer`, `RenderPass`, `EffectPass`, `BloomEffect`, `ToneMappingEffect`), vendored locally under `video/assets/vendor/` (zero network fetches).
   - Keep `Bridge.tsx`'s exact pass order and parameters:
     1. `InkPass` (world layer `0`; character billboards, sky, clouds, smoke on layer `NOINK = 3`)
     2. `LensBlur.pre` (`Effect` pass)
     3. `LensBlur.main` (`Effect` pass)
     4. Merged `EffectPass(camera, bloomEffect, toneMappingEffect, gradeEffect)` with `ToneMappingMode.NEUTRAL` and MSAA `4`.
   - Keep `BloomEffect` MIP-chain sizing locked to `round((1920 * w) / max(h, 1)) x 1920` and scale `InkPass` / `LensBlur` pixel parameters by `outputHeight / 1920`.
2. **Replace `useKit` (`delayRender`) with `window.__hf.buildReady`:**
   - Copy required Kenney `.glb` files and `Textures/colormap.png` into `video/assets/kenney/`.
   - Load them in `loadKit("assets/kenney/")`, build `World`, call `await renderer.compileAsync(scene, camera)`, and assign the promise to `window.__hf.buildReady["bridge-stage"]`.
3. **Replace `useCurrentFrame()` and `layersAt(f)` crossfades:**
   - On `hf-seek`, compute `const f = e.detail.time * 30` (using exact or floored frame math matching `story.ts`).
   - Where `Bridge.tsx` mounted two `<ThreeCanvas>` elements for `XFADE` crossfades, render active shot layers (`layersAt(f)`) to offscreen `WebGLRenderTarget`s (or dual render passes blended in a lightweight screen quad) and drive `FLASH_AT` either in the final composite shader or on a timed HTML overlay `<div>` synced to `t`.
4. **Pure JS modules (`story.ts`, `world.ts`, `toon.ts`, `paint.ts`, `build.ts`, `cast.ts`, `lights.ts`, `shade.ts`):**
   - These TypeScript modules already use pure Three.js and Canvas2D (`Pen`, `ctex`, `twoTone`, `Pool`). Strip type annotations (or pre-bundle locally into `video/assets/js/`), replace `staticFile(...)` with relative `assets/...`, and keep all formulas, `NOINK`, `LIGHTS`, `LOOK`, `SHOTS`, `CAMS`, and `dofAt` intact.
5. **Motion verification:**
   - Run `python scripts/hyperframes_cli.py snapshot <dir> --at 4,0,4 --no-end` and confirm both `4 s` PNGs are byte-identical (proves out-of-order seek determinism).

---

## 4. Porting Typography / Motion Graphics (`TypeTest.tsx` / `Video1-3.tsx` -> HyperFrames)

For 2D typography and presentation projects (such as the patterns established in `projects/fifa-posisi-5min/`):

1. **Fonts:** Copy `.woff2` files into `video/assets/fonts/` and declare `@font-face` in `index.html` and/or each `compositions/*.html` (no `staticFile()`, no CDN URLs).
2. **Continuous Camera Stage (`#world`):** Place a `#world` wrapper inside a scene `<template>` and animate `x`, `y`, `scale`, `rotation` with `gsap.fromTo` tweens on `window.__timelines[id]` instead of `interpolate(frame, ...)`.
3. **Sheet wipes & hard cuts:**
   - Hard cut = adjacent sub-composition hosts in `index.html` (`data-start` of scene B equals `data-start + data-duration` of scene A).
   - Sheet wipe (`20 frames` = `0.667 s` at 30 fps) = overlay `.clip` or child layer animated with `gsap.fromTo` (`power3.inOut` / `cubic-bezier`) timed to span the seam cleanly.
4. **Automated motion contracts (`*.motion.json`):** Add assertions (`appearsBy`, `before`, `staysInFrame`, `keepsMoving`) next to `index.html` so `hyperframes check` verifies timing and screen bounds on the seeked timeline.

---

## 5. Porting Audio (`templates/audio/` & `render_remotion.py` mux -> HyperFrames)

- **Legacy Remotion:** Remotion wrote a silent audio track, requiring a manual `ffmpeg -map 0:v:0 -map 1:a:0` mux step after video encoding.
- **HyperFrames:** Render audio directly as part of the composition:
  1. Generate stems or mix with `templates/audio/` (`mix.py`, `sfx.py`, `music.py`) or `/media-use` tools into `video/assets/audio/`.
  2. Mount `<audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="..." data-volume="1"></audio>` (plus `music` and `sfx` `<audio>` elements, each with a unique `id` and no `crossorigin`).
  3. Apply ducking via `data-automation` volume lanes or `hyperframes normalize-audio`.
  4. Verify audio before and after render with `python scripts/hyperframes_cli.py audio <project-or-mp4> --json`.

---

## 6. Verification Checklist After Any Migration

1. Zero imports from `remotion`, `@remotion/three`, `@react-three/fiber`, or `@react-three/postprocessing` in `projects/<slug>/video/`.
2. Zero calls to `render_remotion.py`, `bridge-stills.mjs`, or `--kind remotion`.
3. `python scripts/hyperframes_cli.py check projects/<slug>/video --at ... --snapshots --json` passes with `ok: true` and `browserSkipped: false`.
4. Seek-determinism check (`snapshot --at 4,0,4 --no-end`) produces identical `4 s` outputs.
5. `python scripts/hyperframes_cli.py render projects/<slug>/video --output projects/<slug>/render/final.mp4 --quality delivery --workers 1` succeeds and passes `ffprobe`, decoded-frame check (`-fps_mode passthrough`), and `audio --json`.
