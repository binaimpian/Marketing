# Pembetulan subtitle – HT YT BUKIT KUCHING 8

Sumber: `HT YT BUKIT KUCHING 8 (subs v2).mp4` (Google Drive, 1920×1080, 30fps, 6:07).
Hasil: `HT YT BUKIT KUCHING 8 (subs v3).mp4`

Subtitle dah "burned-in", jadi pembetulan dibuat per-frame: teks lama dipadam (OpenCV inpaint) dan teks baru dilukis dengan gaya sama.

| Masa | Asal (v2) | Betul (v3) |
|---|---|---|
| 03:23.6 – 03:25.2 | 10'x7' | 10'x9' (Bilik 2) |
| 03:29.1 – 03:31.2 | 10'x7' Ok | 10'x9' Ok (Bilik 2) |
| 04:05.5 – 04:06.7 | 10'x7' Juga | 10'x9' Juga (Bilik 3) |
| 05:44.0 – 05:44.9 | Kontak Kami | Contact Kami |

## Gaya subtitle (untuk video seterusnya)
- Fon: **Poppins ExtraBold**, 54px (video 1080p)
- Warna isi: `#FCC016`, outline hitam 3px, bayang hitam offset 4px (~60%, blur sikit)
- Kedudukan: tengah, bahagian atas huruf pada y≈912

## Skrip
- `stats.py <video> <t0> <t1>` – cari frame dan kedudukan subtitle (piksel kuning).
- `fix.py <output.mp4> [t0,t1]` – tampal subtitle ikut senarai `SEG` dalam skrip; beri `t0,t1` untuk preview sebahagian sahaja.
  Perlu: ffmpeg, `pip install numpy opencv-python-headless pillow`, fon Poppins (`fonts/p800.ttf`). Laluan `D` dalam skrip perlu ditukar ke folder kerja.
