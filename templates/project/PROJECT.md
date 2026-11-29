# [Judul Project]

## Brief

[Satu paragraf: apa videonya, untuk apa, format apa, durasi target, siapa yang menyampaikan, deadline kalau ada]

## Deliverables

- [ ] Riset referensi & 3 arah treatment (`STORYLINES.md`) atau catatan konsep
- [ ] Spesifikasi visual & shot list numerik (`SPEC.md`)
- [ ] Naskah final (`naskah.md`): X kata, durasi target Y detik, bebas em dash
- [ ] Komposisi HyperFrames (`video/index.html` + `video/compositions/*.html` + aset lokal di `video/assets/`)
- [ ] Audio stems / mix terpasang di `<audio>` (`video/assets/audio/`), diverifikasi via `hyperframes_cli.py audio`
- [ ] Gate `check --at ... --snapshots --json` lolos (`ok: true`, `browserSkipped: false`, warning ditinjau)
- [ ] Review sheet (`snapshot --review`) & still QA di `render/qa/` sudah diperiksa AI
- [ ] Render final (`render/final.mp4`, `--workers 1`) lolos verifikasi `ffprobe` + frame hasil encode
- [ ] Catatan pasca-render (`REVIEW.md`) & update `PROJECT.md`

## Status

Terakhir diupdate: YYYY-MM-DD

### Selesai

- Scaffold project HyperFrames lewat `scripts/new_project.py`

### Sedang dikerjakan

- Penulisan naskah & `SPEC.md`

### Belum dimulai

- Implementasi komposisi `video/`
- QA `check` & `snapshot --review`
- Render final `render/final.mp4`

## Catatan

[Keputusan teknis, palet hex, ukuran font px, angka kritis, hal yang harus konsisten lintas sesi]

**Angka / klaim yang tidak boleh salah:**
| Klaim | Sumber |
|---|---|
| [klaim] | [Tabel X / hal. Y] |

## Link File

- Naskah final → [`naskah.md`](naskah.md)
- Spesifikasi visual → `SPEC.md`
- Komposisi HyperFrames → [`video/index.html`](video/index.html)
- Sub-komposisi scene → [`video/compositions/`](video/compositions/)
- QA still → `render/qa/`
- Render final → `render/final.mp4`
- Catatan review → `REVIEW.md`
