# HyperFrames Smoke Test

## Brief

Video uji 8 detik, 1080x1920, 30 fps, tanpa audio. Tujuannya bukan konten: membuktikan bahwa pipeline HyperFrames di workspace ini bisa scaffold, check, snapshot, dan render MP4 deterministik di mesin ini (Windows, RAM terbatas, cache di D:). Dipakai sebagai contoh struktur project HyperFrames untuk video berikutnya.

Tiga beat: judul masuk ("HTML in. / MP4 out."), counter frame 000 sampai 240 yang berjalan dari timeline, lalu stempel DETERMINISTIC. Tidak ada narator, tidak ada klaim faktual.

## Deliverables

- [x] Komposisi HyperFrames: `video/index.html` + 3 sub-komposisi di `video/compositions/`
- [x] `check` lolos tanpa error dan tanpa warning (lint, runtime, layout, motion, contrast, craft)
- [x] QA still di `render/qa/` (8 waktu kunci + contact sheet) dan sudah diperiksa manual
- [x] Render final: `render/final.mp4` (8.0 s, 1080x1920, h264, 240 frame, 30 fps)
- [x] Frame hasil encode dibandingkan dengan still QA
- [x] `PROJECT.md` diperbarui

## Status

Terakhir diupdate: 2026-11-26

### Selesai

- Wrapper `scripts/hyperframes_cli.py` dan instalasi CLI 0.9.85 di `engine-hyperframes/`.
- FFmpeg + FFprobe statis di `D:\hyperframes-tools\ffmpeg\bin` (imageio-ffmpeg tidak punya ffprobe).
- Scaffold lewat `scripts/new_project.py --kind hyperframes` (sekarang default).
- Komposisi 8 detik dengan 3 sub-komposisi, GSAP vendored lokal, sadar safe zone TikTok/Reels/Shorts.
- `check --at ... --snapshots`: 0 error, 0 warning; contrast 18/18 lolos.
- Render `--workers 1`: 240 frame dalam 21.9 s; ffprobe: h264, 1080x1920, yuv420p, 30/1, 240 frame, durasi 8.000 s.
- Regresi Remotion: `npm run typecheck` lolos, `Example30s` frame 30 masih render.

### Sedang dikerjakan

- Tidak ada. Project contoh ini selesai.

### Belum dimulai

- Port `BridgeShort` ke HyperFrames: butuh persetujuan user dan skill `/remotion-to-hyperframes`.
- Uji render dengan audio (music + SFX) dan `--workers` lebih dari 1 setelah RAM mencukupi.

## Catatan

- Struktur yang benar: `index.html` hanya mounting sub-komposisi; tiap scene punya `window.__timelines[<id>]` sendiri dan memakai `fromTo`, bukan `from`.
- Semua teks di bawah y=840 harus berada di kolom x 120..780 (band TikTok), kalau tidak `check` memberi `outside_safe_zone`.
- Type floor `check` adalah 28 px pada 1080x1920; label 26 px gagal craft, 30 px lolos.
- GSAP di-vendor di `video/assets/vendor/gsap.min.js` supaya render tidak menyentuh CDN.
- Cache dan temp HyperFrames di D: (`D:\hyperframes-cache`, `D:\hyperframes-extract-cache`, `D:\hyperframes-tmp`). Jangan hapus saat render.
- Satu kegagalan Remotion saat regresi: Chrome headless timeout 25 s. Profil puppeteer basi di `D:\remotion-tmp` dihapus, retry lolos. Kalau terulang, hapus `puppeteer_dev_chrome_profile-*` dulu.

## Link File

- Komposisi → [`video/index.html`](video/index.html)
- Scene → [`video/compositions/`](video/compositions/)
- QA still → `render/qa/`
- Video final → `render/final.mp4`
