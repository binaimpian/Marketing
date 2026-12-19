# BLE – Ilustrasi Tapak Binaan (berlapis)

## Versi A – gambar asal dipotong ikut layer (rupa sama 100%)
- `ble-tapak-binaan-asal-layers.svg` – 26 layer, setiap objek PNG lutsinar (resolusi 2x, 2886×2180)
- `layers_png/` – PNG lutsinar setiap layer + `SEMUA_lutsinar.png` (untuk Photoshop/Canva)
- `build_cutout.py` – penjana (ubah kawasan potongan dalam `REGIONS`)

Nota: ini imej (raster), bukan garisan vektor. Objek boleh dialih/diubah saiz/dipadam/ditukar warna,
tapi bahagian yang dulu terlindung di belakang objek lain akan kosong bila objek dialih.
Nak jadi vektor: pilih layer › **Object › Image Trace**.

## Versi B – lukisan semula vektor penuh (ringkas)

| Fail | Guna |
|---|---|
| `ble-tapak-binaan-layers.svg` | Fail vektor berlapis – buka terus dalam Illustrator |
| `buka_dalam_illustrator.jsx` | Skrip: tukar setiap kumpulan jadi **layer** sebenar + simpan `.ai` |
| `build_svg.py` | Penjana SVG (ubah koordinat/warna di sini kalau nak jana semula) |
| `preview.png` | Pratonton |

## Cara dapat fail .ai
1. Letak `.svg` dan `.jsx` dalam folder yang sama.
2. Illustrator → **File › Scripts › Other Script…** → pilih `buka_dalam_illustrator.jsx`.
3. Pilih SVG (versi A atau B) – fail `.ai` dengan nama sama disimpan dalam folder yang sama.

## Senarai layer (bawah → atas)
00 Rujukan gambar asal (tersembunyi, berkunci – untuk surih) · 01 Latar putih · 02 Gunung · 03 Pokok ·
04/05 Rumah kampung kiri/kanan · 06 Tanah & jalan · 07 Rumah utama (dinding, tingkap, bumbung, anjung, tangga) ·
08 Kekuda bumbung · 09 Perancah · 10 Longgokan pasir · 11 Pekerja (4 orang, setiap satu sublayer) · 12 Jengkaut ·
13 Lori simen · 14 Bahan tengah · 15 Blok simen kiri · 16 Besi tetulang & kayu · 17 Bahan kanan
(peti, guni simen, kereta sorong, baldi, pasir) · 18 Logo BLE (teks boleh edit).

Warna utama: `#2f3d6b` (garisan), `#7d89ad` (latar), `#b4bdd6` (lorek lembut). Tukar sekali gus guna
**Edit › Edit Colors › Recolor Artwork**.
