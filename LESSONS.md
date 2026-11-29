# Lessons for Future Agents

Last updated: 2026-11-29

This file is memory, not policy. Each entry records a real failure in this workspace, the mechanism behind it, and a way to adapt next time. Read the mechanism and decide for the current job. Do not turn one bad render into a permanent ban on a setting that may be correct elsewhere.

## How to use this file

- Read it before changing the render pipeline, editing timelines, running setup checks, or updating project status.
- Treat **Adapt** as a decision prompt. It tells you what to check, not what to blindly refuse.
- Treat **Verify** as the proof. If you skip a check, say why in the handoff.
- Add an entry when something fails. Keep the evidence: time/frame, error text, file path, command output.
- When a lesson conflicts with the user's request, explain the tradeoff and ask.

---

## 1. HyperFrames render pipeline & Windows tooling

### 1.1 Calling `npx hyperframes` directly swallows exit codes and ignores drive limits

**What happened.** Windows `npx.CMD` returned exit code `1` on successful runs or hid CLI failures, while unpinned `npx` risks fetching a different renderer version and dumping large caches/temp files onto the small `C:` drive.

**Why.** The Windows `npx` shim breaks exit-code propagation, and HyperFrames defaults to `~/.cache/hyperframes` plus system `%TEMP%`.

**Adapt.** Always invoke HyperFrames through `python scripts/hyperframes_cli.py <command>`. It runs `node engine-hyperframes/node_modules/hyperframes/dist/cli.js` directly, locks telemetry/auto-update off, prepends `D:\hyperframes-tools\ffmpeg\bin` to `PATH`, and redirects `HYPERFRAMES_CACHE_DIR`, `HYPERFRAMES_EXTRACT_CACHE_DIR`, and `TEMP`/`TMP` to `D:`.

**Verify.** Output header prints `cache: D:\hyperframes-cache` and `temp: D:\hyperframes-tmp`, and `python scripts/doctor.py` passes `hyperframes cli`.

### 1.2 `hyperframes doctor --json` exits 0 even when checks fail

**What happened.** Running `python scripts/hyperframes_cli.py doctor --json` on this machine returned exit code `0` even though JSON reported `"ok": false` (`Memory: 11.9 GB total · 1.3 GB available`, optional `whisper-cpp`, `TTS (Kokoro)`, and `Docker` missing).

**Why.** `doctor --json` is designed as a diagnostic envelope that exits `0` and leaves gating to the caller's inspection of `.ok` and `.checks[]`.

**Adapt.** Never treat exit code `0` from `doctor --json` as proof of readiness. Parse `.checks[]` explicitly: gate mandatory local-render checks (`Version`, `CLI binary`, `Node.js` >= 22, `FFmpeg`, `FFprobe`, `Chrome`, `Disk`, `Frames cache`), check `Memory` to choose `--workers 1`, and separate optional tools (`whisper-cpp`, `TTS (Kokoro)`, `Docker`) based on what the current video needs.

**Verify.** Read `SETUP_CHECK.md` and report exact `ok` states from both `scripts/doctor.py` and `hyperframes_cli.py doctor --json`.

### 1.3 Parallel render workers risk OOM on an 11.9 GB RAM laptop

**What happened.** This laptop has 8 CPU cores (`i5-8250U`) and `11.9 GB` total RAM (often ~`1.3 GB` free). Because HyperFrames' `--low-memory-mode` auto-detection triggers only when total RAM is `<= 8 GB`, default `--workers auto` can spawn multiple Chrome render workers (~256 MB+ each) and exhaust RAM.

**Why.** Core count drives `auto` worker parallelism, while `11.9 GB` sits above the `8 GB` auto-fallback threshold.

**Adapt.** Start all HyperFrames renders on this machine with `--workers 1` (or `--low-memory-mode`). Raise `--workers` only if RAM is freed and a short segment benchmark succeeds cleanly.

**Verify.** `projects/hf-smoke` rendered 240 frames cleanly in 21.9 s with `--workers 1` (`h264`, `1080x1920`, `30/1`, `8.000 s`).

### 1.4 `imageio-ffmpeg` ships `ffmpeg` without `ffprobe`

**What happened.** HyperFrames requires both `ffmpeg` and `ffprobe` to inspect media, check audio, and render, whereas the Python `imageio-ffmpeg` package only bundles `ffmpeg.exe`.

**Why.** `imageio-ffmpeg` strips `ffprobe` from its wheel.

**Adapt.** Run `python scripts/fetch_ffmpeg.py` to place static `ffmpeg.exe` and `ffprobe.exe` in `D:\hyperframes-tools\ffmpeg\bin`, and call HyperFrames through `scripts/hyperframes_cli.py`. Note: `doctor --json` records `ffmpeg 9.1-essentials_build` vs `8.0.1` for LUFS comparability; keep all loudness comparisons consistent with the same FFmpeg version (`hyperframes audio` / `normalize-audio`).

**Verify.** `doctor --json` shows `FFmpeg: ok: true` and `FFprobe: ok: true` at `D:\hyperframes-tools\ffmpeg\bin\`.

### 1.5 Non-integer `--resolution` scaling fails on 1080p -> 1440p

**What happened.** Remotion used `--scale 1.3333` to turn `1080x1920` into `1440x2560`, whereas HyperFrames `--resolution` requires an **integer** Chrome `deviceScaleFactor` matching the composition orientation (`1080 -> 2160` 4K works at `2x`, `1080 -> 1440` does not because `4/3` is non-integer).

**Why.** HyperFrames supersamples via browser `deviceScaleFactor`, not fractional canvas stretch.

**Adapt.** If the deliverable is `1440x2560` (or `2560x1440`), author the composition directly with `data-width="1440" data-height="2560"` (or `2560x1440`). Otherwise render at native `1080` or `4k` (`2x`) and downscale in FFmpeg if needed.

**Verify.** `ffprobe` reports the exact target `width x height`.

---

## 2. HyperFrames timelines, seeking, and sub-compositions

### 2.1 Using `gsap.from()` inside sub-compositions drifts on seek-back

**What happened.** Sub-compositions using `gsap.from(...)` broke or held wrong initial states when HyperFrames seeked backwards or re-entered a mounted scene.

**Why.** `gsap.from()` reads the current CSS/computed state once at construction time, while HyperFrames re-seeks scenes independently across arbitrary timestamps and workers.

**Adapt.** Always use `gsap.fromTo(...)` with explicit start and end properties inside sub-compositions (`projects/hf-smoke/video/compositions/*.html`), and place tweens at explicit absolute seconds.

**Verify.** `python scripts/hyperframes_cli.py snapshot <dir> --at 4,0,4 --no-end` produces identical frames for both `4 s` samples.

### 2.2 Host `id`, `data-composition-id`, and `window.__timelines` key mismatch stalls renders

**What happened.** If a sub-composition host's `id` or `data-composition-id` differs from `#root`'s `data-composition-id` or the key in `window.__timelines[...]`, or if a root/host lacks a timeline without `data-no-timeline`, HyperFrames waits up to 45 seconds per scene and captures static frames.

**Why.** The runtime resolves each mounted composition's timeline by matching its composition id against `window.__timelines`.

**Adapt.** Keep host `id`, host `data-composition-id`, sub-composition `#root` `data-composition-id`, and `window.__timelines["<id>"]` identical. Register `window.__timelines[id]` **last** (after all tweens and after `document.fonts.ready` / async builds). Never call `.add()` on the root timeline for a sub-composition timeline. Never tween `display`, `visibility`, or `autoAlpha` on a `.clip` element itself — animate a child.

**Verify.** `python scripts/hyperframes_cli.py check <dir> --json` reports `ok: true`, `browserSkipped: false`, and no `sweep_static` or `missing_data_no_timeline` errors.

### 2.3 Three.js / Canvas scenes need `hf-seek` + `window.__hf.buildReady`, never `requestAnimationFrame`

**What happened.** Clock-driven `requestAnimationFrame` loops, `Date.now()`, `THREE.Clock`, or unseeded `Math.random()` cause frame drift, frozen seeks, or inconsistent seams across render workers.

**Why.** During render, HyperFrames seeks frames out of order and freezes `Date.now()` / `performance.now()` to the seek timestamp.

**Adapt.** Register async scene loading and `await renderer.compileAsync(scene, camera)` inside `window.__hf.buildReady["<key>"]`, draw only inside `window.addEventListener("hf-seek", (e) => { ... })` from `e.detail.time`, register async GPU/image work synchronously with `e.detail.waitUntil(promise)`, and seed all procedural randomness.

**Verify.** `snapshot --at 4,0,4 --no-end` gives byte-identical `4 s` frames, and `check --json` passes without `sweep_static`.

---

## 3. Text, layout, and HyperFrames safe zones

### 3.1 TikTok/Reels/Shorts safe zone narrowed below `y = 840` (`hf-smoke`)

**What happened.** During `projects/hf-smoke` verification on `1080x1920`, text below `y = 840` extending right of `x = 780` triggered `outside_safe_zone`, and `26 px` caption/label text failed `text_below_floor`.

**Why.** Vertical social UI leaves `x: 120..888, y: 288..1248` clear at the top/middle, narrowing to `x: 120..780` below `y = 840` for the right-hand action rail; HyperFrames `craft` enforces a minimum readable text floor of `2.6%` of the frame's short side (`28 px` at `1080`).

**Adapt.** Keep portrait copy inside `x: 120..780` below `y = 840` (`width: 660px` from `left: 120px`), bump secondary labels to `>= 30 px` at `1080`, or add narrow opt-out attributes (`data-layout-ignore` only for non-reading texture/credit marks).

**Verify.** `check --at ... --snapshots --json` passes with zero `outside_safe_zone` or `text_below_floor` surprises.

### 3.2 Title crowding and overlapping fixed elements (from historical projects)

**What happened.** In `Example30s`, an 82 px two-line title crowded the right edge and stayed visible into a bright shot without its scrim. In `data-sains-review-5min`, fixed elements overlapped (warning bar over red circle, full-width question hitting left journal, identity badge over `NVDA / NASDAQ`).

**Why.** Width was estimated by eye, exits were fixed timers rather than shot-aware, and foreground elements lacked bounding-box audits and scrims.

**Adapt.** Measure line fit (`window.__hyperframes.fitTextFontSize`), check `check --snapshots` finding crops (`finding-NN-<code>.png`) and `--zoom`, tie scrim opacity/motion directly to the foreground element it protects, and run `snapshot --review` to inspect `review-phone.jpg` (360 px width) and cut seams (`-0.2 s` to `+0.2 s`).

**Verify.** Zero `content_overlap`, `canvas_overflow`, or contrast errors in `check --json`, plus manual inspection of full-size PNGs and `review-phone.jpg`.

---

## 4. Assets, paths, and workspace hygiene

### 4.1 Asset paths and vendored dependencies must resolve offline inside `video/`

**What happened.** Relative path mistakes (`../paper_pages/...` from an HTML file inside `aset/`) produced blank images, and CDN `<script>` / Google Font requests risk failing or drifting during offline/headless renders.

**Why.** Browser paths resolve relative to the HTML/composition file URL, and HyperFrames compositions in this workspace must render deterministically offline (`assets/...` without leading `/`).

**Adapt.** Place vendored JS (`assets/vendor/gsap.min.js`, `three`), `@font-face` font files (`assets/fonts/*.woff2`), images, GLBs, and audio inside `projects/<slug>/video/assets/` and reference them with `assets/...` (no leading `/`) in both `index.html` and `compositions/*.html`. Keep `crossorigin` off media tags and always set an `id` on `<audio>`.

**Verify.** `hyperframes lint` and `check --json` pass with zero `runtime` failed requests, zero `audio_src_not_found`, and zero `font_family_without_font_face`.

### 4.2 Recursive PowerShell scans time out and shell/ffmpeg flags differ on Windows

**What happened.** `Get-ChildItem -Recurse` timed out past 120 s walking `node_modules/` and huge media folders; `Get-FileHash` was missing in the constrained PowerShell profile; and FFmpeg 9 rejected `-vsync 0` (`Unrecognized option 'vsync'`).

**Why.** PowerShell `-Exclude` does not prune recursion into `node_modules`, and FFmpeg 9 replaced `-vsync 0` with `-fps_mode passthrough`.

**Adapt.** Use Python (`os.walk` with directory pruning, `hashlib`, `subprocess`) instead of recursive PowerShell directory walks, and use `-fps_mode passthrough` when extracting encoded frames from MP4s.

**Verify.** Commands finish in seconds and extract exact frames cleanly.

### 4.3 `projects/` is huge (~900 MB) and `references/` must never be uploaded

**What happened.** A blind `git add .` would stage hundreds of MB of renders, assets, and private reference studies; the initial clone also pointed at the upstream author's remote (removed on 2026-11-06).

**Why.** Active project media lives inside the working tree.

**Adapt.** Check `.gitignore` and `git status` before staging. Keep `.hyperframes/`, `video/renders/`, renders, and `references/` out of commits/uploads. Check `git remote -v` before any push and never push without explicit user instruction.

**Verify.** `git diff --cached --stat` shows only intended docs/source before committing.

---

## 5. Proof, claims, and delivery

### 5.1 Static `lint` passing is not render QA

**What happened.** Static checks (`lint`, or `typecheck` in older code) can pass while WebGL shaders, canvas pixels, missing media, contrast errors, or cut seams still fail visually.

**Why.** Static lint checks HTML attributes and script patterns without running headless Chrome or decoding the encoded MP4.

**Adapt.** Enforce the full gate in order:
1. `lint` while drafting
2. `check --at ... --snapshots --json` (`ok: true`, `browserSkipped: false`)
3. `snapshot --review` (inspect `review-beats.jpg`, `review-seam-*.jpg`, `review-phone.jpg` and key full-res PNGs)
4. `render --workers 1` -> `ffprobe` metadata -> `ffmpeg -fps_mode passthrough` encoded frame comparison -> `hyperframes audio <mp4> --json` (if audio) -> `REVIEW.md` + `PROJECT.md` Status update.

**Verify.** Report the exact commands run, PNG/MP4 paths inspected, metadata from `ffprobe`, and any warnings waived on purpose.

### 5.2 Do not normalize a surprising source number

**What happened.** In `data-sains-review-5min`, the reviewed paper reported LSTM MAE 9.15 and RMSE 6.72 (mathematically impossible because RMSE >= MAE).

**Why.** The impossible metric was an actual finding in the reviewed paper, not a typo.

**Adapt.** Verify every surprising number against the primary source (`Tabel X / halaman Y`). Preserve it if the source states it, and explain it as a finding rather than altering data silently.

---

## 6. Archive: Historical Remotion & HTML Timeline Lessons (Reference Only)

These failures occurred in the archived Remotion (`engine/`) and HTML (`scripts/render_html.py`) pipelines before migrating to HyperFrames. Keep them as historical context when reading `engine/` or porting legacy scenes:

- **WebGL `--concurrency 1` in Remotion (2026-11-06):** `Example30s` crashed at frame 145 (`TimeoutError 33000ms` / `Target closed`) at default concurrency 4 because four parallel WebGL tabs starved CPU/GPU; `--concurrency 1` succeeded. In HyperFrames, the equivalent protection is `--workers 1`.
- **Remotion temp & `npx` wrapper (`render_remotion.py`):** `npx.CMD` hid exit codes and Remotion copied ~1.3 GB of `public/` into `C:` temp per bundle; solved by `D:\remotion-tmp` and direct Node invocation (carried over to `scripts/hyperframes_cli.py`).
- **Remotion dependency pinning (`engine/package.json`):** Bumping `@react-three/postprocessing` / `three` blanked the `BridgeShort` `EffectComposer`; keep `engine/package.json` frozen if touching legacy compositions.
- **Stale Chrome profile in `D:\remotion-tmp`:** A leftover `puppeteer_dev_chrome_profile-*` caused 25 s browser-connect timeouts after interrupted runs; deleting stale profile folders resolved it.
- **Crossfade cut & constant/QA drift (`Example30s`):** Cutting inside `layersAt(f)` at story 1410 / frame 424 created a double exposure; moving the cut to 420 / 1545 left stale comments and stale `render/qa/f424.png` stills until cleaned up. In HyperFrames, inspect `review-seam-NN.jpg` around every cut and keep `SPEC.md` + `PROJECT.md` synced.
- **Documentation drift (`README.md` vs `Excerpt.tsx`):** Documenting import paths from memory (`../bridge` instead of `./Bridge`) caused false docs; always verify file paths directly against disk before documenting.

---

## 7. Minimum proof before delivery (HyperFrames)

1. `python scripts/doctor.py` and `python scripts/hyperframes_cli.py doctor --json` checked per `SETUP_CHECK.md`.
2. `python scripts/hyperframes_cli.py check <project>/video --at ... --snapshots --json` passes with `ok: true` and `browserSkipped: false`; every craft warning reviewed.
3. `python scripts/hyperframes_cli.py snapshot <project>/video --review` (plus key full-resolution stills) opened and inspected directly by the AI.
4. `python scripts/hyperframes_cli.py render <project>/video --output <project>/render/final.mp4 --quality delivery --workers 1` completes cleanly.
5. `ffprobe` confirms duration, resolution, fps, codec, and streams; decoded frames (`-fps_mode passthrough`) match QA stills; `hyperframes_cli.py audio <mp4> --json` checks audio (measured, not heard — state explicitly in `REVIEW.md`).
6. `PROJECT.md` Status and `REVIEW.md` are updated.
