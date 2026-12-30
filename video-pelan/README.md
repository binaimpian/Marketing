# Video Pelan Lantai

Video animasi pelan lantai 1920×1080 (9.8 saat, atau ikut `DUR` dalam fail rumah), gaya sama seperti video contoh TEMPLATE_PELAN.

| Video | Rumah |
|---|---|
| `video-pelan-slim-river.mp4` | Slim River: 35' × 37', 1,075 kps, 3 bilik tidur, 2 bilik air |
| `video-pelan-sg-manggis-3.mp4` | Sg. Manggis 3: 20' × 30', 560 kps, 1 bilik tidur, 1 bilik air, surau |
| `video-pelan-sg-manggis-3-tiktok.mp4` | Sg. Manggis 3 versi TikTok (1080×1920) |
| `video-pelan-bangi-5.mp4` | Bangi 5 (dua aras, 12 s): 42' × 43', 1,571 kps, 5 bilik tidur, 3 bilik air |

## Cara buat semula / tukar data
Data setiap rumah (lokasi, ukuran, keluasan, dinding, pintu, tingkap, bilik) ada dalam folder `rumah/`.
Edit fail rumah, kemudian:

```bash
python3 render_pelan.py rumah/sg_manggis_3.py
```

Versi TikTok (1080×1920): letak `FORMAT = "tiktok"` dalam fail rumah, contoh `rumah/sg_manggis_3_tiktok.py`. Kandungan berpusat di tengah frame (x 540, y 960) dan dijauhkan dari bahagian paling atas TikTok.

Rumah dua aras: guna `FLOORS` + `SWITCH` (masa tukar aras) dan `DUR`, contoh `rumah/bangi_5.py`. Audio template dipanjangkan sendiri bila `DUR` lebih 9.8 s.

Untuk semak satu frame dahulu: `python3 render_pelan.py rumah/sg_manggis_3.py 7.4` (simpan `still-7.4.png`).

Rumah baru: salin fail dalam `rumah/`, tukar koordinat ikut pelan (pelan dengan ukuran kaki paling mudah, contoh `sg_manggis_3.py`).

| Fail | Isi |
|---|---|
| `render_pelan.py` | Skrip lukis & animasi |
| `rumah/*.py` | Data setiap rumah |
| `pelan-slim-river.png`, `pelan-sg-manggis-3.pdf`, `pelan-bangi-5.pdf` | Pelan asal |
| `template-audio.m4a` | Audio dari video contoh |
| `fonts/` | Montserrat (OFL) |
