# Video Pelan Lantai – Slim River

`video-pelan-slim-river.mp4`: 1920×1080, 9.8 saat, gaya sama seperti video contoh TEMPLATE_PELAN.
Rumah 35' × 37', 1,075 kaki persegi, 3 bilik tidur, 2 bilik air.

## Cara buat semula / tukar data
Edit bahagian `DATA RUMAH` dalam `render_landskap.py` (lokasi, ukuran, keluasan), kemudian:

```bash
python3 render_landskap.py
```

Untuk pelan lain, koordinat dinding/bilik (`WALLS`, `LABELS`, `BEDROOMS`, `BATHS`) perlu dikemas kini ikut gambar pelan.

| Fail | Isi |
|---|---|
| `pelan.png` | Pelan asal |
| `render_landskap.py` | Skrip lukis & animasi |
| `template-audio.m4a` | Audio dari video contoh |
| `fonts/` | Montserrat (OFL) |
