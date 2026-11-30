# Piston — Cara Kerja Piston Mesin (2D in 3D)

Animasi 2D-in-3D realistis, modern, simpel, dan efisien yang menunjukkan
cara kerja piston mesin. Dibuat dari nol dengan Blender (Python) dan
dirender di GitHub Actions.

## Desain

- **Industrial gelap & dramatis** — bukan studio putih.
- **Silinder cutaway** (dipotong setengah) supaya piston terlihat jelas.
- **Batang penghubung tembaga** sebagai aksen hangat.
- **Cahaya bengkel hangat + rim biru dingin.**
- Piston aluminium terang, poros engkol baja gelap, dudukan test stand.

## Cara kerja

Poros engkol berputar 2 putaran penuh dalam 10 detik. Gerak putar engkol
diubah jadi gerak lurus naik-turun piston lewat batang penghubung.
Posisi piston dihitung dari kinematika mesin yang benar:

- `z = Zc + R·cos(θ) + √(L² − (R·sin θ)²)`
- `R` = radius engkol 0.4, `L` = panjang batang 1.2

## Spesifikasi

- Vertikal **1080×1920** (9:16), **30fps**, **300 frame** (10 detik)
- Blender 4.5.0, Cycles CPU, **16 sample** + denoise (efisien)
- 1 frame ~2 menit di GitHub runner

## File

| File | Isi |
|---|---|
| `scene.py` | Scene Blender lengkap (bangun `.blend`) |
| `render_frames.py` | Render 5 frame preview (1, 75, 150, 225, 300) |
| `render_video.py` | Render 300 frame penuh |
| `.github/workflows/render.yml` | Workflow preview 5 frame |
| `.github/workflows/render-video.yml` | Workflow video 10 detik (MP4) |
| `preview.gif` | Preview hasil render |

## Cara pakai

**Preview (otomatis):** setiap kali `scene.py` berubah, workflow "Render 3D"
jalan dan menghasilkan 5 frame. Unduh dari tab Actions → artifact `frames`.

**Video penuh (manual):** tab Actions → "Render Video 10s" → Run workflow.
Hasil MP4 ada di artifact `video-10s`.

> **Catatan:** 300 frame ~10 jam, melebihi batas 360 menit job GitHub Actions.
> Sebelum video penuh: turunkan resolusi, kurangi frame, atau pecah render.

## Preview

![Preview Piston](preview.gif)
