# BLE – Ilustrasi Tapak Binaan (berlapis)

| Fail | Guna |
|---|---|
| `ble-tapak-binaan-layers.svg` | Fail vektor berlapis – buka terus dalam Illustrator |
| `buka_dalam_illustrator.jsx` | Skrip: tukar setiap kumpulan jadi **layer** sebenar + simpan `.ai` |
| `build_svg.py` | Penjana SVG (ubah koordinat/warna di sini kalau nak jana semula) |
| `preview.png` | Pratonton |

## Cara dapat fail .ai
1. Letak `.svg` dan `.jsx` dalam folder yang sama.
2. Illustrator → **File › Scripts › Other Script…** → pilih `buka_dalam_illustrator.jsx`.
3. Siap – `ble-tapak-binaan-layers.ai` disimpan dalam folder yang sama, 19 layer bernama.

## Senarai layer (bawah → atas)
00 Rujukan gambar asal (tersembunyi, berkunci – untuk surih) · 01 Latar putih · 02 Gunung · 03 Pokok ·
04/05 Rumah kampung kiri/kanan · 06 Tanah & jalan · 07 Rumah utama (dinding, tingkap, bumbung, anjung, tangga) ·
08 Kekuda bumbung · 09 Perancah · 10 Longgokan pasir · 11 Pekerja (4 orang, setiap satu sublayer) · 12 Jengkaut ·
13 Lori simen · 14 Bahan tengah · 15 Blok simen kiri · 16 Besi tetulang & kayu · 17 Bahan kanan
(peti, guni simen, kereta sorong, baldi, pasir) · 18 Logo BLE (teks boleh edit).

Warna utama: `#2f3d6b` (garisan), `#7d89ad` (latar), `#b4bdd6` (lorek lembut). Tukar sekali gus guna
**Edit › Edit Colors › Recolor Artwork**.
