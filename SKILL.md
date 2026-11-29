---
name: cartoon-3d-short
description: Make a ~55-70 s vertical cartoon story short or stylized explainer in the "2D characters in a colourful 3D world" or editorial motion style (flat bean-head cartoon cards with plum ink outlines, painted 3D town/world with black ink lines, saturated sky, depth-of-field backgrounds, gliding cameras, voice narration, synthesized SFX + march-style music), rendered deterministically with HyperFrames (HTML + GSAP + vanilla Three.js/Canvas2D via hf-seek). Migrated from the legacy Remotion bridge workflow. Use when the user asks for another video "like the bridge video", "like the soldiers/bridge short", "in that cartoon 3D style", a history/science story short with cartoon characters in 3D, or any HyperFrames story short.
---

# Cartoon 3D Story Short (HyperFrames)

Proven visual targets come from **The Bridge That Fell for a Song** (67 s short about the 1831 Broughton bridge) and the private channel measurements in `references/`. The original Remotion source in `templates/bridge/` and `engine/` is preserved as **read-only porting reference**; all new shorts are built and rendered in **HyperFrames** inside `projects/<slug>/video/`.

For the exact Remotion-to-HyperFrames API and post-processing translation, read [`REMOTION_TO_HYPERFRAMES.md`](REMOTION_TO_HYPERFRAMES.md).

## Workspace setup & scaffold

- Verify environment first using [`SETUP_CHECK.md`](SETUP_CHECK.md) (`python scripts/doctor.py` and `python scripts/hyperframes_cli.py doctor --json`).
- Scaffold a new short (HyperFrames is default):
  ```powershell
  python scripts/new_project.py <slug> --title "<Title>" --resolution portrait
  ```
- Read HyperFrames core skills before editing `video/`: `/hyperframes`, `/hyperframes-cli`, `/hyperframes-registry`, `/media-use`.
- Style research: `references/STYLE_BIBLE.md` and `references/reports/*.md`.
  - `references/` is private study material. Never upload, publish, or send any of it externally.
  - Never copy reference scripts, characters, or shots. Story, characters, and voice are always original.
  - Never mention the studied channel's name in a voice-over or description.

User rules that apply to the cartoon story-short style:
- No burned-in captions or corner labels unless explicitly requested.
- English only (for the cartoon short style; campus/Indonesian projects specify their language in `PROJECT.md`).
- Voice: one steady tone; jokes are researched real facts.
- Standard mix: music bed ducked under speech (around -10 to -12 LU below voice, or `+3 dB` / `-6 dB` relative rules mapped to LUFS targets), SFX around -6 dB relative to naive level, voice clean without heavy colouration; integrated loudness around -15 to -14 LUFS, true peak <= -1.2 dBTP.
- Final export 2K vertical (`1440x2560`): author the HyperFrames composition natively at `data-width="1440" data-height="2560"` (because `--resolution portrait-1440p` on a `1080x1920` root fails integer scaling), or render `1080x1920` at `--quality delivery`. Scale all pixel-sized shader/stroke parameters by `outputHeight / 1920`.
- Strict verification at every check; inspect every PNG personally; save and update `PROJECT.md` after every step.

## Pipeline (HyperFrames)

1. **Topic and facts.** Pick one surprising true story with a physical cause and effect (visual) plus a simple everyday analogy.
   - Write facts with citations at the top of `projects/<slug>/naskah.md`.
2. **Script & Storylines** (~3.5-3.7 words/s for fast cartoon shorts, 55-70 s; ~2.2 words/s for measured TTS explainers). Beat formula:
   - **Hook:** absurd fact in one line, sentence 1, no setup ("Seventy-four soldiers knocked down an iron bridge just by walking across it.").
   - **Setting:** year, place, pride (1-2 lines).
   - **Action:** escalation over 3-4 beats, each a little bigger.
   - **Snap:** the moment it breaks.
   - **Deadpan double line:** "Luckily ... / Unluckily ...".
   - **Explanation:** one physics idea through an everyday analogy (the kid on a swing).
   - **Consequence:** the rule it created.
   - **Callback twist:** the ending.
   - Never put text on screen describing what the viewer already sees.
   - Write `STORYLINES.md` (if exploring options) and `SPEC.md` (concrete hex colours, px type sizes, frame counts, camera eases, and `BANNED` list).
3. **Voice.** Record or generate voice stems (e.g., `projects/<slug>/video/assets/audio/voice.wav`), then produce `words.json` / `transcript.json` (via `python scripts/hyperframes_cli.py transcribe` if whisper is installed, or external STT, hand-corrected). Every visual reaction lands 0-3 frames (0-100 ms) before its anchor word.
4. **HyperFrames composition layout (`projects/<slug>/video/`).**
   - `index.html`: root container `<div id="root" data-composition-id="main" data-start="0" data-duration="<total_sec>" data-width="1080" data-height="1920" data-fps="30">` (or `1440x2560` for native 2K).
   - Mount `<audio>` elements (`voice`, `music`, `sfx`) in `index.html` with explicit `id`, `data-start`, `data-volume`, and optional `data-automation` ducking curves.
   - Register deterministic timelines:
     - **For 2D / typography / GSAP scenes**: sub-compositions in `compositions/*.html` (`<template>`, `#root`, `window.__timelines[id] = tl` paused, built with `gsap.fromTo`, registered AFTER `document.fonts.ready` and all tweens).
     - **For continuous 3D / Three.js worlds**: mount `<canvas id="stage">` inside the stage composition, load vendored local `three` + `postprocessing` ES modules from `assets/vendor/`, register heavy async setup (`loadKit`, textures, `renderer.compileAsync`) in `window.__hf.buildReady["stage"]`, and render every frame deterministically inside `window.addEventListener("hf-seek", (e) => { ... })`. Never run `requestAnimationFrame` loops or `Date.now()` clocks!
     - Also register `window.__timelines["main"] = gsap.timeline({ paused: true })` (or `data-no-timeline` if pure `hf-seek` canvas with no GSAP timeline) and attach a `*.motion.json` sidecar if automating DOM assertions.
5. **Shot plan (`assets/js/story.js`, ported from `story.ts`).**
   - `FPS = 30`, `TOTAL`, `SHOTS` (`id`, `a`/`b` frames, `light` day/golden, crowd mode, `tau` story time).
   - `XFADE`: crossfades at place/time changes (composited cleanly between two WebGL render targets or scene passes driven deterministically from `t`).
   - `FLASH_AT`: 4-frame white flash overlay (`[1, 0.75, 0.45, 0.2]`) driven by `t` or GSAP tween.
   - `CAMS`: per-shot keys `{ f, dur?, cut?, s: f => ({ pos, look, fov, roll }) }`.
   - `KICKS`: impact flip-shakes decaying over 7 frames.
   - `DOF` / `dofAt(f)`: lens blur circle-of-confusion per beat.
   - `FOREGROUND`: near framing props.
6. **World & Painted Assets (`assets/js/lights.js`, `shade.js`, `build.js`, `paint.js`, `world.js`).**
   - Vendor GLB props (e.g. Kenney CC0 kit from `engine/public/bridge/kenney/` copied locally into `video/assets/kenney/`) so zero network calls occur during render.
   - `lights.js`: `LIGHTS` + `LOOK` sky/river/cloud palette per lighting state.
   - `shade.js`: two-tone shading and `untone()`.
   - `build.js`: town, houses, recoloured Kenney GLBs, sight-line culling of anything blocking a camera ray.
   - `paint.js`: deterministic HD Canvas2D painted textures with dark seam tints.
   - `world.js`: sky shader, fog = horizon colour, river, deterministic per-frame posing from `f = t * 30`, sun frozen per shot and camera-relative.
7. **Characters (`assets/js/toon.js`, `cast.js`, `cardshade.js`).**
   - `toon.js`: Canvas2D `Pen` drawing API (`600x1000` design canvas, soles at `y = 975`, bean heads, stick limbs, plum variable-width outline `#241726`, 14 expressions).
   - `cast.js`: camera-facing billboards, crowds, effect cards, blinks (0.5-2.3 s, 4 frames), walk cycles. All billboards on `NOINK` layer.
   - `cardshade.js`: cards lit by scene light, no pasted-on emissive.
8. **Post-processing (`assets/js/post.js` + `ink.js` + `lensblur.js` + `grade.js`).**
   - Use vanilla `postprocessing` (`EffectComposer`, `EffectPass`, `BloomEffect`, `ToneMappingEffect`) without React/R3F wrappers.
   - Composer order: `InkPass` (world ink lines) -> `LensBlur` pre -> `LensBlur` main -> `BloomEffect` (ADD blend, MIP chain locked to `540x960` aspect-scaled) -> `ToneMappingEffect(NEUTRAL)` -> `GradeEffect`, MSAA 4.
   - Scale every pixel-sized parameter by `outputHeight / 1920`. Keep film grain OFF by default.
9. **Sound (`templates/audio/` -> `video/assets/audio/`).**
   - Synthesize SFX + original score ducked under voice using `templates/audio/` scripts (`timeline.py`, `sfx_gen.py`, `sfx.py`, `music.py`, `instruments.py`, `dsp.py`, `mix.py`), or source/mix assets via `/media-use` + `hyperframes normalize-audio`.
   - Output 48 kHz WAV stems (`stem_voice.wav`, `stem_music.wav`, `stem_sfx.wav` or `mix.wav`) into `video/assets/audio/` and mount them as `<audio>` elements in `index.html`.
   - Lock picture timing constants before final audio generation. Any later timing edit requires re-generating cues/stems.
10. **Pre-render QA & Look checks.**
    - Run static + browser gate:
      ```powershell
      python scripts/hyperframes_cli.py check projects/<slug>/video --at 0,2,4.33,10,33,43.43,54,67 --snapshots --json
      ```
    - Capture review sheets & specific beat frames:
      ```powershell
      python scripts/hyperframes_cli.py snapshot projects/<slug>/video --review
      python scripts/hyperframes_cli.py snapshot projects/<slug>/video --at 4,0,4 --no-end --output-dir projects/<slug>/render/qa/determinism
      ```
      Verify that seeking `4 -> 0 -> 4` produces identical `4 s` frames!
    - For look-matching against references, make side-by-sides:
      ```powershell
      python templates/scripts/sbs_sheet.py projects/<slug>/render/qa/sbs.jpg --ours ... --ref ...
      ```
    - Open and inspect every PNG directly (use a fresh verifier subagent with `REVIEW.md` / `SPEC.md` and contact sheets when appropriate; write P0/P1 fixes rather than vague 1-10 scores alone).
11. **Final render & verification.**
    - Render safely with `--workers 1`:
      ```powershell
      python scripts/hyperframes_cli.py render projects/<slug>/video --output projects/<slug>/render/final.mp4 --quality delivery --workers 1
      ```
    - Verify encoded MP4:
      - Run `D:\hyperframes-tools\ffmpeg\bin\ffprobe.exe` to confirm duration, resolution, fps (`30/1`), `yuv420p`, and audio stream.
      - Run `python scripts/hyperframes_cli.py audio projects/<slug>/render/final.mp4 --json` to confirm audio hits and LUFS range.
      - Run `python templates/scripts/short_qa.py projects/<slug>/render/final.mp4 projects/<slug>/render/qa_final` (or extract frames with `-fps_mode passthrough`) to catch black, white, frozen, or pop frames.
12. **Deliver.** Update `PROJECT.md` and write `REVIEW.md`.

## Final Look Targets (Proven on Bridge Short & `references/reports/`)

Use these calibrated parameters when building in the cartoon 3D style (see `templates/bridge/` for exact legacy TS implementations to port into `video/assets/js/`):

- **Light presets** (`lights.ts` -> `lights.js`, sun camera-relative and frozen per shot):
  - **day**: az `75` / el `48`, lit `[1.58, 1.5, 1.33]`, shade `[.30, .29, .36]`, lift `[.05, .06, .11]` (cool tint ONLY in shade), sky top `#3e7fd2` -> horizon `#b8d0ec`, fog = horizon `25->300 m`, `uSat 1.08`, ~15% blue haze past 60 m.
  - **golden**: az `6` / el `7` (backlit low sun), key toward `#FFB36B x 1.5`, violet-blue shade (facade ~`#444380`), sky `#ffc47c` -> `#8a6f8a`, peach fog only past 50 m, sun disc `#ffcf9e` + bloom, contact blobs + real card shadows.
- **Albedos** (`paint.js` / `build.js`): muted brick / cream / ochre / terracotta houses with plinth, cornice, sills, hoods, door step, chimney + pot (heights `7 / 8.4 / 9.8 m`); warm grey/beige stone; ochre wood deck `C* ~51-58` with near-black seams; iron dark and desaturated. Never lemon, never lavender lit faces.
- **Ink** (`ink.js`): `#030303`, `5.1 px` near (6 m) -> `3.3 px` far (90 m) at `1080x1920`, creases `x0.8` from `35 deg`, depth jumps from `1%`, fog tint `0.3` only far; character cards on `NOINK` layer (they carry their own plum ink). World lines about `3 px` at `1080` wide, no lines on wall/floor joins or horizon.
- **Colour** (`references/reports/grade.md`): day median luma ~`0.57`, non-ink p5 ~`0.23` (no crushed blacks), lit chroma `C*` p90 ~`55`. Golden: peach horizon `#ffd08a`, violet-blue shadows (never brown).
- **Depth** (`lensblur.js` + `dofAt`): DOF on ~1/3 of screen time (CU, MS, inserts), `cInf` at `1080`: hook/river CU `15-16`, close-ups `12-14`, MS `10-12`, park `7`, golden sway `5`, wides/aerials `0`. Focus on front-row eyes. Bloom threshold `1.0`, intensity `0.5`, 6 levels, radius `0.6`.
- **Camera** (`story.js`): hard cuts on big jumps; smootherstep glides `18-40 f` (peak <= `25 px/f` at 720p); every hold creeps (`0.15-0.35 %/f`, `0.6 %/f` on punch words, no flat static hold >= 4 f); impact flip-shakes decaying over `7 f`; `4-4.6 deg` rolls; foreground props in ~1/3 of shots.
- **Characters** (`toon.js` / `cast.js` / `cardshade.js`): bean heads `h/w 0.94` (narrower chin, pointier crown), plum ink `#241726` (thicker on bottom/shadow side), eyes `0.26 W` apart, no blush or eye highlights, faces brightness ~`0.93`, 14 expressions; adults `3.5` head-heights, legs `1.4 HH`, stick limbs ~`0.055` head width, ink-dot hands; walk bob `3-7%`, lean `1-7 deg`, planted `0.8 m` stride; blinks every `0.5-2.3 s` lasting `4 f`; tight contact shadow ~`0.5` under feet + sun-direction tail by day; golden rim inner-only (head/torso only, never an offset outer copy).

## Look-match loop in HyperFrames

1. Measure the reference first into `references/reports/<topic>.md` using numbers, not adjectives (`CONTEXT.md`).
2. Isolate modules cleanly inside `video/assets/js/` (or temporary comparison HTML variants evaluated via `python scripts/hyperframes_cli.py compare`).
3. Keep cross-module contracts in shared exported constants (`NOINK`, `dofAt`, `FOREGROUND`, `LIGHTS`, `LOOK`).
4. Snapshot and compare side-by-side sheets (`sbs_sheet.py` or `hyperframes snapshot --against ref.mp4`), run `check --json`, inspect every frame at >= 0.5x or full resolution, and fix P0/P1 defects in order.

## Gotchas & Readability Traps (Ported + Verified)

- **Never depend on `requestAnimationFrame` or Remotion hooks** (`useCurrentFrame`, `delayRender`). Everything is driven by `hf-seek` + `window.__hf.buildReady` (3D/Canvas) or paused `window.__timelines` (GSAP).
- **Local assets only**: copy Kenney GLBs, `colormap.png`, fonts, and Three/GSAP bundles into `video/assets/`. No CDN fetches during headless Chrome capture.
- **Kenney materials** default to teal: recolour by material name in `build.js`.
- **Sight-line culling**: remove any building/prop intersecting a camera ray in `build.js` / `world.js`.
- **Ink pass order**: `InkPass` must be its own pass BEFORE `LensBlur`, never merged after blur.
- **Pixel scaling**: scale shader/ink/DOF pixel radii by `outputHeight / 1920`.
- **Film grain OFF**: 2.5% grain quadruples file size (~910 MB vs ~250 MB) and turns to mush under platform compression.
- **Readability traps from past verifier rounds**:
  - A swing drawn as one rope behind a kid reads as a hanging: always two ropes to a wide plank with the kid between them + an A-frame whose legs clear the arc.
  - Props < 2 m from a lens become giant cut-off edge blobs; re-check nearby props whenever camera paths move.
  - A foreground bush cut by the frame edge reads as a green ball; foreground props must be recognizable or removed.
  - Flags must be period-accurate (never accidental modern national flags).
  - Painted signs under side sunlight go grey-blue and unreadable: use unlit material for sign faces.
  - Golden rim as an offset outer copy creates picture-frame outlines: inner rim only on head/torso.
  - Rails/balconies at chest height slice characters: raise lens (~2.5 m) so rails cross legs.
  - Flat static holds >= 12 frames trigger frozen-frame detectors (`dead_stretch` / `short_qa`); keep subtle camera push-ins on narrative holds or mark deliberate holds with `data-hold` when appropriate.
