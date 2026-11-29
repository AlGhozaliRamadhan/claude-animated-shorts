# AI Setup & Readiness Check (`SETUP_CHECK.md`)

Protokol wajib bagi AI agent untuk memverifikasi bahwa environment HyperFrames di mesin ini dan dokumentasi workspace di repo sudah benar sebelum memulai produksi video atau melaporkan setup siap.

> **Penting:** Panduan ini adalah protokol **cek / audit read-only** kecuali user meminta perbaikan instalasi. Jangan otomatis menjalankan `npm install` atau mengubah file setup saat user hanya meminta verifikasi/dokumentasi.

---

## 1. Perintah cek yang wajib dijalankan AI

Jalankan kedua perintah berikut dari root repo (`E:\claude-animated-shorts`):

```powershell
python scripts/doctor.py
python scripts/hyperframes_cli.py doctor --json
```

### Aturan kritis membaca output `doctor --json`

`hyperframes doctor --json` **selalu keluar dengan exit code `0`** meskipun ada pengecekan yang gagal. AI **dilarang** hanya memeriksa exit code! AI wajib mengurai JSON-nya:

1. Periksa header wrapper dari `scripts/hyperframes_cli.py`:
   - `cache:` mengarah ke `D:\hyperframes-cache` (bukan `C:\Users\...`)
   - `temp:` mengarah ke `D:\hyperframes-tmp`
   - Node menjalankan `E:\claude-animated-shorts\engine-hyperframes\node_modules\hyperframes\dist\cli.js` (bukan `npx`)
2. Periksa field `.checks[]` pada JSON `doctor --json`:

| Check Name | Wajib untuk render lokal? | Syarat Lolos |
|---|---|---|
| `Version` | Ya | `0.9.85` sesuai `engine-hyperframes/package.json` |
| `CLI binary` | Ya | Mengarah ke `engine-hyperframes\node_modules\hyperframes\dist\cli.js` (`ok: true`) |
| `Node.js` | Ya | Versi `>= 22` (`ok: true`) |
| `Disk` | Ya | Ruang kosong cukup |
| `Frames cache` | Ya | Mengarah ke `D:\hyperframes-extract-cache` (`ok: true`, ruang kosong `> 10 GB`) |
| `FFmpeg` | Ya | `D:\hyperframes-tools\ffmpeg\bin\ffmpeg.exe` (`ok: true`) |
| `FFprobe` | Ya | `D:\hyperframes-tools\ffmpeg\bin\ffprobe.exe` (`ok: true`) |
| `Chrome` | Ya | Chrome headless shell terpasang di `D:\hyperframes-cache\chrome\...` (`ok: true`) |
| `Memory` | Peringatan operasional | Di laptop `11.9 GB` RAM, jika free RAM rendah (`ok: false`), wajib jalankan render dengan `--workers 1` (atau `--low-memory-mode`). |
| `whisper-cpp` | Opsional | Hanya wajib jika memakai `hyperframes transcribe` lokal |
| `TTS (Kokoro)` | Opsional | Hanya wajib jika memakai `hyperframes tts` lokal |
| `Docker` / `Docker running` | Opsional | Hanya wajib jika menjalankan `render --docker` |

---

## 2. Cek integritas repo & konfigurasi wrapper

AI memeriksa file berikut untuk memastikan workspace konsisten ke HyperFrames:

1. **`engine-hyperframes/package.json`**: dependency `hyperframes` di-pin ke versi eksak (`"0.9.85"`).
2. **`scripts/hyperframes_cli.py`**:
   - Menetapkan `HYPERFRAMES_CACHE_DIR`, `HYPERFRAMES_EXTRACT_CACHE_DIR`, `TEMP`, `TMP` ke `D:`.
   - Menetapkan `HYPERFRAMES_NO_UPDATE_CHECK=1`, `HYPERFRAMES_NO_AUTO_INSTALL=1`, `HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_AGENT=1`.
   - Menambahkan `D:\hyperframes-tools\ffmpeg\bin` ke `PATH`.
3. **`scripts/new_project.py`**:
   - Default `--kind` adalah `hyperframes` (`--resolution` default `portrait`).
   - Template status mengarah ke `templates/project/PROJECT.md` dan memakai template HyperFrames (bukan slide/PPTX).
4. **`.gitignore`**:
   - Mengabaikan `.hyperframes/`, `projects/*/video/renders/`, `projects/*/render/**/*.mp4`, `projects/*/render/qa/`, dan `references/`.
5. **Skill lokal HyperFrames**:
   - Cek keberadaan skill di `~/.agents/skills/` (atau `~/.claude/skills/`): `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`.
   - Catatan: jika `remotion-to-hyperframes` belum terpasang sebagai skill terpisah, gunakan [`REMOTION_TO_HYPERFRAMES.md`](REMOTION_TO_HYPERFRAMES.md) di root repo sebagai acuan resmi workspace.
6. **Konsistensi `.md` workspace**:
   - `AGENTS.md`, `CLAUDE.md`, `README.md`, `SKILL.md`, `LESSONS.md`, `REMOTION_TO_HYPERFRAMES.md`, `SETUP_CHECK.md`, `engine-hyperframes/README.md`, `engine/README.md`, dan `templates/project/PROJECT.md` sepakat bahwa **HyperFrames** adalah mesin aktif tunggal, dan `engine/` / `projects/example-30s/` / `projects/fifa-posisi-5min/` / `projects/data-sains-review-5min/` berstatus arsip/referensi lama.

---

## 3. Uji smoke read-only (opsional bila diminta verifikasi eksekusi)

Jika user meminta pembuktian bahwa komposisi HyperFrames benar-benar jalan (tanpa membuat project baru atau mengubah file arsip), jalankan pemeriksaan read-only pada `projects/hf-smoke/video`:

```powershell
python scripts/hyperframes_cli.py lint projects/hf-smoke/video --json
python scripts/hyperframes_cli.py check projects/hf-smoke/video --at 0,0.4,2.6,5.6,7.9 --json
```

Syarat lulus:
- `lint`: 0 error.
- `check --json`: `ok: true` dan `browserSkipped: false`.

---

## 4. Format laporan AI Setup Check

Setiap kali AI selesai memeriksa setup, laporkan secara jujur hanya fakta yang terlihat dari output tool:

```markdown
## Hasil Setup Check HyperFrames

- **doctor.py**: <X failure(s), Y warning(s)>
- **HyperFrames CLI**: <versi, path cli.js, cache/temp di D:>
- **FFmpeg & FFprobe**: <ok/fail + path>
- **Chrome headless shell**: <ok/fail + path>
- **Memory & Worker policy**: <total/available RAM -> pakai --workers 1>
- **Opsional (whisper / kokoro / docker)**: <status saat ini>
- **Skill & Dokumentasi `.md`**: <konsisten / daftar temuan>
- **Kesimpulan**: <SIAP untuk produksi HyperFrames dengan --workers 1 / ADA BLOCKER: ...>
```

Jangan pernah menyembunyikan status `ok: false` atau mengklaim test/check lulus tanpa melihat output aktualnya setelah edit terakhir.
