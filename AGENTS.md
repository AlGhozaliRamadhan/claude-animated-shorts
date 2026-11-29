# AGENTS.md: HyperFrames Video Workspace

Baca ini dulu. Repo ini adalah workspace produksi video berbasis **HyperFrames** (`HTML + CSS + GSAP / Three.js -> MP4` deterministik), bukan aplikasi web yang di-`npm test`.

Semua pekerjaan video aktif dan baru memakai **HyperFrames** lewat [`engine-hyperframes/`](engine-hyperframes/README.md) dan [`scripts/hyperframes_cli.py`](scripts/hyperframes_cli.py). Referensi migrasi dari Remotion ada di [`REMOTION_TO_HYPERFRAMES.md`](REMOTION_TO_HYPERFRAMES.md), dan protokol cek setup untuk AI ada di [`SETUP_CHECK.md`](SETUP_CHECK.md).

## 1. Peta repo

### Workspace aktif (HyperFrames)

- `AGENTS.md` / `CLAUDE.md` / `README.md`: aturan kerja AI dan panduan workspace.
- `SKILL.md`: pipeline produksi short animasi 3D bergaya kartun / story short dengan HyperFrames + Three.js / Canvas2D + audio sintetis.
- `LESSONS.md`: catatan kegagalan nyata dan cara adaptasi. Baca sebelum mengubah timeline, render, atau status project.
- `REMOTION_TO_HYPERFRAMES.md`: peta lengkap konversi konsep, API, komposisi, post-processing, audio, dan CLI dari Remotion ke HyperFrames.
- `SETUP_CHECK.md`: daftar cek terstruktur bagi AI untuk memastikan setup HyperFrames dan dokumentasi repo valid.
- `engine-hyperframes/`: install CLI HyperFrames yang di-pin (`0.9.85`) plus `package.json`. Ini satu-satunya mesin produksi aktif.
- `scripts/hyperframes_cli.py`: wrapper CLI HyperFrames. **Semua perintah HyperFrames wajib lewat script ini** (cache/temp di `D:`, static `ffmpeg`/`ffprobe`, telemetry off, exit code benar).
- `scripts/new_project.py`: scaffold project baru (`hyperframes` sebagai default; `--kind blank` untuk catatan saja).
- `scripts/doctor.py`: cek cepat toolchain lokal (Node, npm, Python, Playwright, HyperFrames CLI, FFmpeg/FFprobe statis, cache di `D:`).
- `scripts/fetch_ffmpeg.py`: unduh `ffmpeg.exe` + `ffprobe.exe` statis ke `D:\hyperframes-tools\ffmpeg\bin`.
- `templates/project/PROJECT.md`: template status project untuk `scripts/new_project.py`.
- `templates/audio/`, `templates/scripts/`: modul sintesis audio (`sfx_gen.py`, `music.py`, `mix.py`) dan helper QA (`sbs_sheet.py`, `short_qa.py`).
- `references/`: bahan studi privat (`STYLE_BIBLE.md`, `reports/*.md`). **Jangan upload, publikasi, atau kirim ke layanan lain.**
- `projects/[slug]/`: satu folder per video. Status ada di `PROJECT.md`, komposisi HyperFrames ada di `video/`.

### Arsip lama (Read-Only, jangan dipakai untuk video baru)

- `engine/`, `templates/bridge/`, `templates/html/`, `scripts/render_remotion.py`, `scripts/preview_video.py`, `scripts/render_html.py`, `scripts/fetch_bridge_assets.py`: sisa pipeline Remotion dan HTML timeline lama. Dipertahankan hanya sebagai referensi porting ke HyperFrames atau reproduksi proyek masa lalu.
- `projects/data-sains-review-5min/`, `projects/example-30s/`, `projects/fifa-posisi-5min/`, `projects/hf-smoke/`: proyek lama / uji selesai. Jangan ubah atau render ulang kecuali diminta eksplisit.

Root repo tidak punya `package.json`, test suite, lint, atau CI. Jangan mengarang perintah `npm test` / `npm run build` di root.

## 2. Mulai sesi & cek setup oleh AI

Sebelum membuat atau merender video (atau saat user meminta verifikasi setup):

1. Jalankan protokol cek setup di [`SETUP_CHECK.md`](SETUP_CHECK.md):
   - `python scripts/doctor.py`
   - `python scripts/hyperframes_cli.py doctor --json`
   - Perhatian penting: `hyperframes doctor --json` selalu keluar dengan exit code `0` bahkan saat ada cek gagal. AI **wajib** membaca field `.ok` dan isi `.checks[]` (Node `>= 22`, CLI `0.9.85`, FFmpeg + FFprobe di `D:\hyperframes-tools\ffmpeg\bin`, Chrome di `D:\hyperframes-cache`, ruang disk `D:`, dan status `Memory`).
2. Baca [`LESSONS.md`](LESSONS.md), terutama bagian render, seek determinism, layout/safe zone, dan RAM terbatas.
3. Pastikan skill HyperFrames terbaca sebelum menulis komposisi: `/hyperframes`, `/hyperframes-cli`, `/hyperframes-registry`, `/media-use` (lokasi lokal di `~/.agents/skills/` atau `~/.claude/skills/`).
4. Buka `projects/[slug]/PROJECT.md` (atau buat dengan `scripts/new_project.py` kalau project baru), baca bagian **Status**, dan lanjutkan dari item yang belum selesai.
5. Setelah sesi, update **Status** di `PROJECT.md`: tanggal, yang selesai, yang harus dilanjutkan.

## 2b. Medium: video HyperFrames, bukan slide

- Setiap video baru dibuat sebagai komposisi HyperFrames di `projects/[slug]/video/`. Bukan PPTX, bukan slideshow, bukan kumpulan gambar diam yang diberi fade.
- Kontrak dasar HyperFrames (GSAP / DOM):
  - `video/index.html` sebagai komposisi root (`data-composition-id="main"`, `data-start="0"`, `data-duration`, `data-width`, `data-height`), memuat sub-komposisi dari `compositions/*.html` lewat `data-composition-src`.
  - Setiap sub-komposisi memakai `<template>` dengan root `#root`, `id` host == `data-composition-id` host == `data-composition-id` `#root` == key di `window.__timelines`.
  - Satu timeline GSAP `paused` didaftarkan **setelah** semua tween selesai dibangun (dan setelah `document.fonts.ready` / setup async): `window.__timelines["<id>"] = tl`.
  - Pakai `gsap.fromTo(...)` (bukan `gsap.from(...)`) di dalam sub-komposisi supaya seek ulang tidak menggeser state awal.
  - Elemen bertiming wajib punya `class="clip"`, `data-start`, dan `data-duration` dalam detik; jangan tween `display`, `visibility`, atau `autoAlpha` pada `.clip` (animasikan child-nya).
- Kontrak untuk 3D / Three.js / Canvas2D / simulasi (termasuk hasil migrasi dari Remotion):
  - Dengarkan event `hf-seek`: `window.addEventListener("hf-seek", (e) => { renderAt(e.detail.time); e.detail.waitUntil(promise); })`.
  - Setup berat (load GLB, build mesh, `renderer.compileAsync`) didaftarkan lewat `window.__hf.buildReady["<key>"]`.
  - Dilarang memakai `requestAnimationFrame` loop, `Date.now()`, `Math.random()` tanpa seed, CSS `transition`, atau fetch jaringan saat render. Semua visual adalah fungsi deterministik dari `t`.
- Riset dan pra-produksi sebelum coding komposisi baru:
  1. Baca `references/STYLE_BIBLE.md` dan minimal dua report di `references/reports/` untuk standar craft dan pengukuran referensi.
  2. Tulis alternatif treatment (`STORYLINES.md`) dan spesifikasi terukur (`SPEC.md`: resolusi, fps, durasi, palet hex, ukuran font px, kurva easing, daftar shot per beat, daftar `BANNED`).
  3. Setiap scene minimal punya satu gerakan utama yang terlihat, bukan hanya opacity fade.

## 3. Struktur project

```text
projects/[slug]/
├── PROJECT.md
├── naskah.md
├── naskah-draft.md
├── SPEC.md                 # opsional tapi wajib untuk film > 15 s
├── REVIEW.md               # catatan review sebelum/sesudah render final
├── aset/                   # bahan mentah, sumber, catatan riset
├── video/                  # komposisi HyperFrames aktif
│   ├── index.html
│   ├── meta.json
│   ├── hyperframes.json
│   ├── package.json
│   ├── *.motion.json       # asersi gerak untuk hyperframes check
│   ├── compositions/       # sub-komposisi <template> per scene
│   └── assets/             # vendor/gsap.min.js, fonts/, audio/, img/
└── render/
    ├── qa/                 # still PNG & sheet inspeksi
    └── final.mp4
```

- Jangan taruh file di luar folder project. Jangan buat `naskah-v2.md`; update `naskah.md` langsung.
- Mulai project baru dengan scaffold, bukan copy-paste manual:

```powershell
python scripts/new_project.py my-short --title "My Short"
python scripts/new_project.py my-landscape --title "My Landscape" --resolution landscape
python scripts/new_project.py notes --title "Notes" --kind blank
```

Preset `--resolution` default adalah `portrait` (`1080x1920`). Untuk 16:9 gunakan `landscape` (`1920x1080`). Aset, font (`@font-face`), dan library JS (`gsap.min.js`, `three`, dll.) harus disimpan lokal di `video/assets/` dengan path relatif `assets/...` (tanpa `/` di depan).

## 4. Gate sebelum render (wajib)

Jangan render MP4 final sebelum semua langkah ini lolos:

1. **Lint saat iterasi:**

   ```powershell
   python scripts/hyperframes_cli.py lint projects/<slug>/video
   ```

2. **Full browser gate (`check`) di timestamp kunci:**

   ```powershell
   python scripts/hyperframes_cli.py check projects/<slug>/video --at 0,2,4,6,8 --snapshots --json
   ```

   Pastikan `ok: true` dan `browserSkipped: false` (kalau `browserSkipped: true`, audit layout/motion/contrast belum berjalan). Semua error (`lint`, `runtime`, `layout`, `motion`, `contrast`, `audio`) harus nol. Semua warning craft (`text_below_floor`, `dead_stretch`, `line_unread`, `first_frame_empty`, `film_silent`) dan `outside_safe_zone` wajib ditinjau dan dijelaskan atau diperbaiki.

3. **Snapshot visual & review:**

   ```powershell
   python scripts/hyperframes_cli.py snapshot projects/<slug>/video --at 0,2,4,6 --no-end --output-dir projects/<slug>/render/qa
   python scripts/hyperframes_cli.py snapshot projects/<slug>/video --review
   ```

4. **Buka sendiri PNG hasilnya** (jangan suruh user mengecek). Cek:
   - gambar/aset/font hilang, area kosong, atau frame 0 gelap/kosong;
   - teks, kartu, atau badge tumpang tindih, terpotong, atau keluar safe zone (untuk `1080x1920`, area aman umum `x: 120..888, y: 288..1248`, menyempit ke `x: 120..780` di bawah `y: 840`);
   - kontras cukup dan z-order benar (highlight di belakang teks, scrim di atas background ramai);
   - tidak ada freeze/static sweep yang tidak disengaja.
5. **Baru render video**, lalu cek file output dengan `ffprobe`, ekstrak frame sampel (`-fps_mode passthrough`), dan cek audio (`python scripts/hyperframes_cli.py audio projects/<slug>/render/final.mp4 --json`).

## 5. Standar animasi dan aturan visual

- Fade in/fade out saja tidak cukup. Setiap scene minimal punya satu gerakan objek atau kamera yang jelas; elemen masuk dengan gerak lalu settle.
- Satu beat = satu ide. Reaksi visual mendarat selaras dengan kata/hit audio.
- Semua state timeline deterministik dari waktu HyperFrames (`window.__timelines` atau `hf-seek`). Jangan pakai CSS `transition`, `requestAnimationFrame` clock, `Date.now()`, atau `Math.random()` tanpa seed.

### Aturan visual yang tidak boleh dilanggar

- **Jangan pakai bilah warna vertikal di tepi kiri elemen.** `border-left` berwarna atau pita aksen kiri terlihat seperti template. Pakai underline, garis horizontal fungsional, atau stempel.
- **Foreground di atas background ramai wajib punya scrim.** Pasang backdrop gelap/kertas yang ikut beranimasi bersama elemennya.
- **Periksa kontras dan z-order, bukan cuma posisi.** Pastikan rasio kontras WCAG AA (4.5:1 teks normal, 3:1 teks besar) lolos di `check`.
- **Setiap scene butuh gerakan utama yang terlihat.** Minimal satu objek bergerak, garis menggambar, angka menghitung, atau kamera bergerak per beat besar.
- **Merah hanya untuk temuan yang mustahil/salah** (dalam video editorial/analitik; kecuali brand brief menetapkan lain dan dicatat di `SPEC.md`). Kuningan/aksen dipakai sangat hemat (1-2 highlight per beat).
- **Jangan pakai garis border berwarna atau terlalu sering memakai box.** Pisahkan blok dengan jarak, skala tipografi, hairline netral tipis (`rgba(..., 0.14)`), dan bidang warna seperlunya.

## 6. Proyek masa lalu (Arsip Read-Only)

Folder di bawah ini adalah proyek selesai / contoh historis dari era sebelum migrasi penuh ke HyperFrames. **Jangan ubah, refactor, atau render ulang tanpa permintaan eksplisit user:**

- `projects/data-sains-review-5min/`: video presentasi HTML final 5:00 (`render/final.mp4`). Jangan diubah.
- `projects/example-30s/`: contoh arsip Remotion 30s (`Example30s`).
- `projects/fifa-posisi-5min/`: video presentasi Remotion 7:37 yang sudah selesai (`render/final.mp4`).
- `projects/hf-smoke/`: smoke test awal HyperFrames 8 detik (`render/final.mp4`), dipakai sebagai referensi struktur komposisi HyperFrames.

## 7. Konten: anti-slop

- Setiap kalimat bisa diucapkan dengan napas normal; ideal 12-20 kata.
- Satu paragraf satu ide. Transisi merangkum yang baru dan menghubungkan ke berikutnya.
- Jangan pakai klise template ("Selanjutnya kita akan...", "Seperti yang bisa kita lihat...", "Hal ini menunjukkan bahwa...", kontras "bukan X, tapi Y" yang diulang-ulang).
- Kata kerja aktif. Angka harus punya sumber (Tabel X, Gambar Y, halaman Z); jangan bulatkan tanpa alasan dan jangan "memperbaiki" angka sumber yang memang janggal (catat sebagai temuan).
- Jangan pakai em dash. Ganti dengan koma, titik, titik dua, atau tanda hubung biasa.
- Target kata: 5 menit = 750-810 kata; 10 menit = 1500-1650 kata (atau ~2,2 kata/detik untuk TTS yang padat jeda visual). Hitung kata sebelum menyatakan selesai.

## 8. Format PROJECT.md

Gunakan [`templates/project/PROJECT.md`](templates/project/PROJECT.md) via `scripts/new_project.py`. Struktur wajib:

- **Brief**: satu paragraf (apa videonya, format HyperFrames `WxH @ fps`, durasi target, siapa penyampai, deadline).
- **Deliverables**: checklist naskah, `SPEC.md`, komposisi `video/`, hasil `check --json`, `snapshot --review`, `render/final.mp4`, dan `REVIEW.md`.
- **Status**: `Terakhir diupdate: YYYY-MM-DD`, dipisah menjadi `Selesai`, `Sedang dikerjakan`, dan `Belum dimulai`.
- **Catatan**: keputusan teknis, angka kritis + sumbernya, palet, dan temuan QA lintas sesi.

## 9. Render / export

- `ffmpeg` tidak ada di PATH sistem. HyperFrames memakai `ffmpeg.exe` + `ffprobe.exe` statis di `D:\hyperframes-tools\ffmpeg\bin` yang otomatis ditambahkan ke `PATH` oleh `scripts/hyperframes_cli.py`.
- Semua cache dan temp diarahkan ke `D:` (`D:\hyperframes-cache`, `D:\hyperframes-extract-cache`, `D:\hyperframes-tmp`). Jangan biarkan render menumpuk file di drive `C:`.
- Render lewat wrapper ke folder project, **wajib pakai `--workers 1`** di laptop ini (RAM total ~11.9 GB, tiap worker Chrome ~256 MB):

```powershell
python scripts/hyperframes_cli.py render projects/<slug>/video --output projects/<slug>/render/final.mp4 --quality delivery --workers 1
```

- Catatan resolusi: untuk `1440x2560`, buat komposisi langsung pada `data-width="1440" data-height="2560"` (jangan pakai `--resolution portrait-1440p` pada komposisi `1080x1920`, karena rasio `4/3` bukan kelipatan integer).
- Audio ditempatkan langsung lewat `<audio id="..." data-start="..." data-volume="...">` di `video/index.html` atau `compositions/*.html` (tidak butuh langkah mux terpisah).
- Setelah render selesai, verifikasi file MP4 hasil encode:
  1. Cek stream, durasi, resolusi, fps, codec via `ffprobe` (`D:\hyperframes-tools\ffmpeg\bin\ffprobe.exe`).
  2. Ekstrak frame uji memakai `-fps_mode passthrough` (jangan `-vsync 0`) dan cocokkan dengan still QA.
  3. Jika ada audio, jalankan `python scripts/hyperframes_cli.py audio projects/<slug>/render/final.mp4 --json`.

## 10. Sebelum menyatakan selesai

- [ ] AI Setup Check lolos (`python scripts/doctor.py` + `python scripts/hyperframes_cli.py doctor --json` diverifikasi `.ok` dan `.checks[]`)
- [ ] `python scripts/hyperframes_cli.py check <project>/video --at ... --snapshots --json` lolos (`ok: true`, `browserSkipped: false`, semua warning ditinjau)
- [ ] Screenshot QA (`snapshot` / `--review`) dibuka dan diperiksa sendiri oleh AI, bersih tanpa overlap/aset hilang
- [ ] Render `--workers 1` selesai, diverifikasi dengan `ffprobe`, frame hasil encode cocok dengan still QA, dan `audio --json` dicek bila ada audio
- [ ] Naskah sudah dihitung kata dan bebas em dash
- [ ] `PROJECT.md` **Status** dan `REVIEW.md` sudah diperbarui
- [ ] Tidak ada file versi duplikat (`naskah-v2.md`, dll.)
- [ ] Proyek arsip (`data-sains-review-5min`, `example-30s`, `fifa-posisi-5min`) tidak ikut terubah
