#!/usr/bin/env python3
"""Potong gambar asal (lakaran pensel) jadi layer berasingan, latar putih -> lutsinar.

Hasil: ble-tapak-binaan-asal-layers.svg (setiap objek = satu <g> -> layer Illustrator)
       + folder layers_png/ (PNG lutsinar setiap layer, boleh guna di Photoshop/Canva).
Guna:  python3 build_cutout.py gambar.webp
"""
import base64, io, os, sys
import numpy as np
from PIL import Image, ImageDraw

SCALE = 2            # besarkan 2x untuk cetakan
here = os.path.dirname(os.path.abspath(__file__))

# Kawasan setiap layer, ikut koordinat gambar asal 1443x1090.
# Disusun dari ATAS (keutamaan tinggi) ke BAWAH; piksel diberi kepada kawasan pertama yang padan.
R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
REGIONS = [
    ("18_Logo_BLE",                [R(630, 130, 810, 320)]),
    ("17e_Kereta_Sorong",          [[(1200, 900), (1300, 860), (1440, 870), (1440, 960), (1360, 960), (1345, 1020), (1235, 1025), (1200, 960)]]),
    ("17f_Baldi",                  [R(1355, 950, 1430, 1045)]),
    ("17d_Pasir_Kanan",            [[(1070, 1050), (1150, 990), (1185, 960), (1215, 965), (1280, 1030), (1290, 1055)]]),
    ("17b_Guni_Simen_Pallet",      [[(940, 835), (985, 815), (1105, 815), (1195, 860), (1195, 985), (1110, 985), (940, 985)]]),
    ("17a_Peti_Kayu",              [R(1095, 785, 1405, 980)]),
    ("16b_Kayu_Balak",             [[(330, 1010), (465, 925), (510, 935), (510, 975), (380, 1055), (330, 1045)]]),
    ("16a_Besi_Tetulang",          [[(200, 975), (220, 955), (450, 880), (490, 895), (490, 935), (300, 1060), (205, 1050)]]),
    ("15_Blok_Simen_Kiri",         [R(30, 795, 320, 995)]),
    ("14c_Kayu_Tengah",            [R(795, 720, 1010, 810)]),
    ("14b_Bata_Tengah",            [R(672, 725, 792, 795)]),
    ("14a_Guni_Simen_Tengah",      [R(515, 722, 672, 812)]),
    ("11b_Pekerja_Mencangkung",    [R(540, 650, 605, 732)]),
    ("10_Longgokan_Pasir",         [[(595, 728), (640, 700), (700, 660), (730, 650), (760, 660), (810, 695), (860, 728)]]),
    ("11c_Pekerja_Bongkok",        [R(748, 608, 808, 705)]),
    ("11a_Pekerja_Klipbod",        [R(628, 545, 682, 645)]),
    ("11d_Pekerja_Atas_Dinding",   [R(826, 530, 874, 618)]),
    ("12_Jengkaut",                [R(348, 578, 655, 732)]),
    ("13_Lori_Simen",              [R(838, 562, 1065, 722)]),
    ("09_Perancah",                [[(895, 345), (1065, 345), (1065, 708), (895, 708)]]),
    ("08_Bumbung_Kekuda",          [[(700, 500), (760, 450), (905, 370), (905, 520), (760, 520)]]),
    ("07_Rumah_Utama",             [R(418, 420, 905, 685)]),
    ("05_Rumah_Kampung_Kanan",     [R(1072, 535, 1415, 640)]),
    ("04_Rumah_Kampung_Kiri",      [R(25, 535, 392, 640)]),
    ("03_Gunung_Pokok",            [R(0, 330, 1443, 640)]),
    ("06_Tanah_Jalan",             [R(0, 0, 1443, 1090)]),   # baki semua
]
# Susunan layer dalam Illustrator (bawah -> atas)
STACK = ["03_Gunung_Pokok", "04_Rumah_Kampung_Kiri", "05_Rumah_Kampung_Kanan", "06_Tanah_Jalan",
         "07_Rumah_Utama", "08_Bumbung_Kekuda", "09_Perancah", "10_Longgokan_Pasir", "12_Jengkaut",
         "13_Lori_Simen", "11a_Pekerja_Klipbod", "11b_Pekerja_Mencangkung", "11c_Pekerja_Bongkok",
         "11d_Pekerja_Atas_Dinding", "14a_Guni_Simen_Tengah", "14b_Bata_Tengah", "14c_Kayu_Tengah",
         "15_Blok_Simen_Kiri", "16a_Besi_Tetulang", "16b_Kayu_Balak", "17a_Peti_Kayu",
         "17b_Guni_Simen_Pallet", "17d_Pasir_Kanan", "17e_Kereta_Sorong", "17f_Baldi", "18_Logo_BLE"]

def main(src):
    src_im = Image.open(src).convert("RGBA")
    im = Image.new("RGBA", src_im.size, (255, 255, 255, 255))
    im.alpha_composite(src_im)
    im = im.convert("RGB")
    W, H = im.size
    big = im.resize((W * SCALE, H * SCALE), Image.LANCZOS)
    rgb = np.asarray(big).astype(np.float32)
    lum = rgb.mean(axis=2)
    # kertas putih -> lutsinar; garisan kekal (alfa ikut kegelapan)
    a = np.clip((247.0 - lum) / (247.0 - 70.0), 0, 1)
    a = np.where(a < 0.06, 0, a)
    safe = np.maximum(a, 1e-3)[..., None]
    col = np.clip((rgb - (1 - a[..., None]) * 255.0) / safe, 0, 255)   # buang campuran putih
    rgba = np.dstack([col, a * 255]).astype(np.uint8)

    # peta label
    label = np.full((H * SCALE, W * SCALE), -1, np.int16)
    for idx, (name, polys) in enumerate(REGIONS):
        m = Image.new("L", (W * SCALE, H * SCALE), 0)
        d = ImageDraw.Draw(m)
        for p in polys:
            d.polygon([(x * SCALE, y * SCALE) for x, y in p], fill=255)
        mask = (np.asarray(m) > 0) & (label < 0)
        label[mask] = idx

    outdir = os.path.join(here, "layers_png"); os.makedirs(outdir, exist_ok=True)
    groups = {}
    for idx, (name, _) in enumerate(REGIONS):
        layer = rgba.copy(); layer[label != idx, 3] = 0
        ys, xs = np.nonzero(layer[..., 3])
        if len(xs) == 0:
            continue
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        crop = Image.fromarray(layer[y0:y1, x0:x1], "RGBA")
        crop.save(os.path.join(outdir, f"{name}.png"), optimize=True)
        buf = io.BytesIO(); crop.save(buf, "PNG", optimize=True)
        groups[name] = (x0 / SCALE, y0 / SCALE, (x1 - x0) / SCALE, (y1 - y0) / SCALE,
                        base64.b64encode(buf.getvalue()).decode())
    Image.fromarray(rgba, "RGBA").save(os.path.join(outdir, "SEMUA_lutsinar.png"), optimize=True)

    parts = [f'<g id="01_Latar_Putih" data-name="01_Latar_Putih"><rect width="{W}" height="{H}" fill="#ffffff"/></g>']
    for name in STACK:
        if name in groups:
            x, y, w, h, b = groups[name]
            parts.append(f'<g id="{name}" data-name="{name}"><image x="{x}" y="{y}" width="{w}" height="{h}" '
                         f'href="data:image/png;base64,{b}"/></g>')
    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" '
           f'xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
           + "\n".join(parts) + "\n</svg>\n")
    open(os.path.join(here, "ble-tapak-binaan-asal-layers.svg"), "w").write(svg)
    print(len(groups), "layer")

if __name__ == "__main__":
    main(sys.argv[1])
