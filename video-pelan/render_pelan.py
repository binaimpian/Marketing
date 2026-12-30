"""Video pelan lantai gaya TEMPLATE_PELAN (1920x1080, 30fps).
Jalankan:  python3 render_pelan.py rumah/bangi_5.py            -> video
           python3 render_pelan.py rumah/bangi_5.py 4.0 7.4    -> still pada saat tertentu
Data setiap rumah (ukuran, dinding, pintu, bilik) dalam folder rumah/.
Rumah satu aras: kunci geometri di peringkat atas fail. Rumah dua aras: senarai FLOORS.
"""
import os, sys, subprocess, runpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
SS = 2  # supersample untuk lapisan statik
AUDIO = os.path.join(HERE, "template-audio.m4a")  # audio dari video contoh (9.8 s)

C = runpy.run_path(sys.argv[1])
# susun atur skrin: "landskap" 1920x1080 (asal) atau "tiktok" 1080x1920
LAYOUTS = {
    "landskap": dict(W=1920, H=1080, DIM_Y=68, NAME_Y=112, TAG=(1245, 258), BGC=(1100, 600),
                     CARDS={"ukuran": (1225, 312, 495, 180), "luas": (1225, 517, 495, 188),
                            "susun": (1225, 730, 495, 225)}),
    # TikTok: elak 220 px atas, 420 px bawah (caption) dan 120 px kanan (butang)
    # blok kandungan 250-1670 = berpusat menegak pada y 960, mendatar pada x 540
    "tiktok": dict(W=1080, H=1920, DIM_Y=392, NAME_Y=424, TAG=("center", 250), TAG_SIZE=34, BGC=(540, 960),
                   CARDS={"ukuran": (100, 1318, 430, 160), "luas": (550, 1318, 430, 160),
                          "susun": (100, 1496, 880, 174)}),
}
LY = LAYOUTS[C.get("FORMAT", "landskap")]
W, H = LY["W"], LY["H"]
LOKASI, LEBAR, PANJANG, KELUASAN = C["LOKASI"], C["LEBAR"], C["PANJANG"], C["KELUASAN"]
DUR = C.get("DUR", 9.8)

# ---------------- WARNA ----------------
BG1, BG2 = (15, 31, 79), (8, 19, 50)
FLOOR = (24, 47, 101)
FLOOR_DIM = (46, 61, 93)
WALL = (255, 255, 255)
WIN = (120, 190, 240)
GOLD = (254, 195, 31)
NAVY_TXT = (12, 24, 66)
CARD_FILL = (15, 29, 77)
CARD_BORDER = (36, 72, 210)
SUB = (200, 216, 254)
THINC = (170, 190, 240)
GROUP_COL = {"gold": ((199, 172, 84), (254, 195, 31), (12, 24, 66)),
             "blue": ((52, 132, 190), (66, 160, 220), (255, 255, 255)),
             "green": ((46, 150, 120), (60, 200, 150), (255, 255, 255))}

FD = os.path.join(HERE, "fonts")
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, f"Montserrat-{w}.ttf"), s)
    return _fc[k]

# ---------------- UTIL ----------------
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mk(mode="RGBA", fill=(0, 0, 0, 0)): return Image.new(mode, (W * SS, H * SS), fill)
def down(im): return im.resize((W, H), Image.LANCZOS)
def rgba(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def text_img(s, font, fill):
    b = font.getbbox(s)
    im = rgba(b[2] - b[0] + 4, b[3] - b[1] + 4)
    ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), s, font=font, fill=fill)
    return im

def over(base, layer, a=1.0):
    al = layer[..., 3:4] / 255 * a
    base[..., :3] = base[..., :3] * (1 - al) + layer[..., :3] * al

def tint(base, mask, col, a):
    m = (mask * a)[..., None]
    base[..., :3] = base[..., :3] * (1 - m) + np.array(col, np.float32) * m

def paste(img_np, im, xy, a=1.0, scale=1.0):
    if a <= 0.003: return
    if scale != 1.0:
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        x, y = xy[0] + (im.width - nw) / 2, xy[1] + (im.height - nh) / 2
        im = im.resize((nw, nh), Image.LANCZOS); xy = (x, y)
    x, y = int(round(xy[0])), int(round(xy[1]))
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + im.width), min(H, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    arr = np.asarray(im).astype(np.float32)[y0 - y:y1 - y, x0 - x:x1 - x]
    al = arr[..., 3:4] / 255 * a
    reg = img_np[y0:y1, x0:x1, :3]
    img_np[y0:y1, x0:x1, :3] = reg * (1 - al) + arr[..., :3] * al

def draw_line(img, p0, p1, w, col, a=1.0):
    if a <= 0: return
    x0, y0 = p0; x1, y1 = p1
    xa, xb, ya, yb = int(min(x0, x1) - w), int(max(x0, x1) + w) + 1, int(min(y0, y1) - w), int(max(y0, y1) + w) + 1
    ov = rgba(xb - xa, yb - ya); d = ImageDraw.Draw(ov)
    d.line([(x0 - xa, y0 - ya), (x1 - xa, y1 - ya)], fill=col, width=w)
    paste(img, ov, (xa, ya), a)

def arrow_head(img, p, direction, col):
    x, y = p; s = 11
    ov = rgba(40, 40); d = ImageDraw.Draw(ov); c = 20
    pts = {"l": [(c + s, c - s), (c, c), (c + s, c + s)], "r": [(c - s, c - s), (c, c), (c - s, c + s)],
           "u": [(c - s, c + s), (c, c), (c + s, c + s)], "d": [(c - s, c - s), (c, c), (c + s, c - s)]}[direction]
    d.line(pts, fill=col, width=3)
    paste(img, ov, (x - c, y - c))

def badge(num, col, txt):
    s = 52 * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=col)
    d.text((s / 2, s / 2 + SS), str(num), font=F(900, 30 * SS), fill=txt, anchor="mm")
    return im.resize((52, 52), Image.LANCZOS)

def chip(text, vertical=False, size=36, h=48, fill=GOLD, col=NAVY_TXT):
    f = F(900, size)
    w = int(f.getlength(text)) + 44
    im = rgba(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fill)
    d.text((w / 2, h / 2 + 1), text, font=f, fill=col, anchor="mm")
    return im.rotate(90, expand=True) if vertical else im

def background():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - LY['BGC'][0]) / (W * 0.68)) ** 2 + ((y - LY['BGC'][1]) / (H * 0.83)) ** 2).clip(0, 1)[..., None]
    arr = np.array(BG1) * (1 - d) + np.array(BG2) * d
    im = Image.fromarray(arr.astype(np.uint8))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for gx in range(0, W, 48): gd.line([(gx, 0), (gx, H)], fill=(60, 90, 170, 22))
    for gy in range(0, H, 48): gd.line([(0, gy), (W, gy)], fill=(60, 90, 170, 22))
    im.paste(g, (0, 0), g)
    return np.array(im).astype(np.float32)

X = np.arange(W, dtype=np.float32)[None, :]
Y = np.arange(H, dtype=np.float32)[:, None]

# ---------------- ARAS (FLOOR) ----------------
GROUPS_DEF = C["GROUPS"]
if "FLOORS" in C:
    FLOORS_DEF = C["FLOORS"]
else:  # format lama satu aras: bilik ada dalam GROUPS
    fd = dict(C); fd["ROOMS"] = [(gi, box, n, name) for gi, g in enumerate(GROUPS_DEF) for box, n, name in g[2]]
    FLOORS_DEF = [fd]
    GROUPS_DEF = [(g[0], g[1]) for g in GROUPS_DEF]

class Floor:
    def __init__(s, d):
        s.d = d
        s.PX0, s.PY0, s.PX1, s.PY1 = d["HOUSE"]
        fx, fy, fw, fh = d["FIT"]
        s.S = min(fw / (s.PX1 - s.PX0), fh / d.get("FIT_H_UNITS", s.PY1 - s.PY0))
        s.OX = fx + (fw - (s.PX1 - s.PX0) * s.S) / 2 - s.PX0 * s.S
        s.OY = fy - s.PY0 * s.S
        s.L, s.T = s.P(s.PX0, s.PY0); s.R, s.B = s.P(s.PX1, s.PY1)
        s.name = d.get("NAME")
        s.FM = s.mask_polys(d["FLOOR_POLY"])
        s.LINES = s.lines_layer()
        s.TEXT = s.text_layer()
        s.rooms = []  # (group idx, mask, num, label, badge)
        for gi, box, n, name in d.get("ROOMS", []):
            rc, bc, tc = GROUP_COL[GROUPS_DEF[gi][1]]
            b = badge(n, bc, tc)
            k = d.get("LABEL_SCALE", 1.0)
            if k != 1.0: b = b.resize((int(52 * k), int(52 * k)), Image.LANCZOS)
            s.rooms.append([gi, s.mask_polys([[(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]]),
                            n, name, b, 0.0])
        s.chip_w = chip(d.get("DIM_W", f"{LEBAR} KAKI"))
        s.chip_h = chip(d.get("DIM_H", f"{PANJANG} KAKI"), True)
        s.name_chip = chip(s.name, size=22, h=36, fill=(255, 255, 255), col=NAVY_TXT) if s.name else None

    def P(s, x, y): return (s.OX + x * s.S, s.OY + y * s.S)
    def sP(s, x, y): x, y = s.P(x, y); return (x * SS, y * SS)

    def mask_polys(s, polys):
        m = mk("L", 0); d = ImageDraw.Draw(m)
        for poly in polys: d.polygon([s.sP(*p) for p in poly], fill=255)
        return np.array(down(m)).astype(np.float32) / 255

    def lines_layer(s):
        c = s.d; sP = s.sP
        im = mk(); d = ImageDraw.Draw(im)
        wt = int(c.get("WALL_W", 13) * SS)
        for bx in c.get("LIGHT", []):
            d.rectangle([*sP(bx[0], bx[1]), *sP(bx[2], bx[3])], fill=(255, 255, 255, 14))
        def bar(x0, y0, x1, y1, h, col):
            a, b = sP(x0, y0), sP(x1, y1)
            d.rectangle([min(a[0], b[0]) - h, min(a[1], b[1]) - h, max(a[0], b[0]) + h, max(a[1], b[1]) + h], fill=col)
        for pl in c.get("THIN", []):
            d.line([sP(*p) for p in pl], fill=THINC, width=2 * SS, joint="curve")
        for w_ in c["WALLS"]: bar(*w_, wt / 2, WALL)
        for w_ in c.get("WINDOWS", []): bar(*w_, wt / 2 - 2 * SS, WIN)
        for (x0, y0, x1, y1) in c.get("VENTS", []):  # batu angin
            a, b = sP(x0, y0), sP(x1, y1)
            bar(x0, y0, x1, y1, wt / 2, WALL)
            n = int(abs(b[1] - a[1]) / (8 * SS))
            for k in range(n):
                yy = a[1] + (k + 0.5) * (b[1] - a[1]) / n
                d.rectangle([a[0] - wt / 2 + 2 * SS, yy - 1.5 * SS, a[0] + wt / 2 - 2 * SS, yy + 1.5 * SS], fill=FLOOR)
        for (x0, y0, x1, y1) in c.get("SLIDING", []):  # pintu gelongsor
            a, b = sP(x0, y0), sP(x1, y1)
            if x0 == x1:
                d.rectangle([a[0] - wt / 2, a[1], b[0] + wt / 2, b[1]], fill=FLOOR)
                for off in (-3, 3): d.line([(a[0] + off * SS, a[1]), (b[0] + off * SS, b[1])], fill=WIN, width=2 * SS)
            else:
                d.rectangle([a[0], a[1] - wt / 2, b[0], b[1] + wt / 2], fill=FLOOR)
                for off in (-3, 3): d.line([(a[0], a[1] + off * SS), (b[0], b[1] + off * SS)], fill=WIN, width=2 * SS)
        for (cx, cy, r, a0, a1, le) in c.get("DOORS", []):
            cc = sP(cx, cy); rr = r * s.S * SS
            d.arc([cc[0] - rr, cc[1] - rr, cc[0] + rr, cc[1] + rr], a0, a1, fill=THINC, width=2 * SS)
            d.line([cc, sP(*le)], fill=WALL, width=3 * SS)
        for bx in c.get("SINKS", []):
            d.rounded_rectangle([*sP(bx[0], bx[1]), *sP(bx[2], bx[3])], 4 * SS, outline=THINC, width=2 * SS)
        for bx in c.get("POSTS", []):
            d.rectangle([*sP(bx[0], bx[1]), *sP(bx[2], bx[3])], fill=(200, 210, 240))
        return np.array(down(im)).astype(np.float32)

    def text_layer(s):
        im = mk(); d = ImageDraw.Draw(im)
        for name, (x, y) in s.d["LABELS"].items():
            fs = s.d.get("LABEL_SIZE", {}).get(name, 22 if "\n" in name else 25) * s.d.get("LABEL_SCALE", 1.0)
            txt = name.split("#")[0]  # '#' untuk bezakan label sama
            d.multiline_text(s.sP(x, y), txt, font=F(800, int(fs * SS)), fill=(255, 255, 255), anchor="mm",
                             align="center", spacing=2 * SS)
        return np.array(down(im)).astype(np.float32)

    def draw(s, img, t, t0, sweep=True, intro=True):
        """lukis aras ke img. t0 = masa aras mula muncul."""
        L, T, R, B = s.L, s.T, s.R, s.B
        u = t - t0
        rv = eio((u - 0.15) / 0.7)
        if rv <= 0: return
        diag = (X - L) / (R - L) * 0.55 + (Y - T) / (B - T) * 0.45
        wipe = np.clip((rv * 1.25 - diag) / 0.18, 0, 1)
        fm = s.FM * wipe
        floor = np.zeros((H, W, 3), np.float32) + np.array(FLOOR, np.float32)
        if sweep:
            sw = eio((t - 3.1) / 0.95); sw_out = eio((t - 4.75) / 0.4)
            if sw > 0 and sw_out < 1:
                band = np.clip((sw * 1.15 - (X - L) / (R - L)) / 0.15, 0, 1) * (1 - sw_out)
                floor = floor * (1 - 0.42 * band[..., None]) + np.array(GOLD, np.float32) * 0.42 * band[..., None]
        dim = eio((t - 4.85) / 0.4)
        if dim > 0: floor = floor * (1 - dim) + np.array(FLOOR_DIM, np.float32) * dim
        img[..., :3] = img[..., :3] * (1 - fm[..., None]) + floor * fm[..., None]
        for gi, m, n, name, bimg, tr in s.rooms:
            a = eo((t - tr) / 0.25)
            if a > 0: tint(img, m * wipe, GROUP_COL[GROUPS_DEF[gi][1]][0], a)
        lw = s.LINES.copy(); lw[..., 3] *= wipe
        over(img, lw)
        la = eo((u - (1.0 if intro else 0.6)) / 0.35)
        if la > 0: over(img, s.TEXT, la)
        for gi, m, n, name, bimg, tr in s.rooms:
            a = (t - tr) / 0.25
            if a > 0:
                x, y = s.P(*s.d["LABELS"][name])
                k = s.d.get("LABEL_SCALE", 1.0)
                dx, dy = s.d.get("BADGE_OFFSET", {}).get(name, (0, -82 if "\n" in name else -72))
                bw = bimg.width
                paste(img, bimg, (x - bw / 2 + dx * k, y + dy * k - (52 - bw) * 0.5 * (dy < -40)), eo(a), back(a))
        # nama aras
        if s.name_chip is not None:
            na = eo((u - 0.3) / 0.35)
            paste(img, s.name_chip, ((L + R) / 2 - s.name_chip.width / 2 if C.get('FORMAT') == 'tiktok' else L, LY['NAME_Y']), na)
        # garis dimensi
        tw, th = (1.4, 2.2) if intro else (0.7, 1.0)
        dt = eo((u - tw) / 0.45)
        if dt > 0:
            cx, yy = (L + R) / 2, LY['DIM_Y']
            hw = (R - L) / 2 * dt
            draw_line(img, (cx - hw, yy), (cx + hw, yy), 3, GOLD)
            if dt > 0.95:
                arrow_head(img, (L, yy), "l", GOLD); arrow_head(img, (R, yy), "r", GOLD)
                draw_line(img, (L, yy - 12), (L, yy + 12), 3, GOLD); draw_line(img, (R, yy - 12), (R, yy + 12), 3, GOLD)
            ca = (u - tw - 0.15) / 0.3
            if ca > 0: paste(img, s.chip_w, (cx - s.chip_w.width / 2, yy - 24), eo(ca), back(ca))
        dr = eo((u - th) / 0.45)
        if dr > 0:
            xx, cy = R + s.d.get("DIM_GAP", 95), (T + B) / 2
            hh = (B - T) / 2 * dr
            draw_line(img, (xx, cy - hh), (xx, cy + hh), 3, GOLD)
            if dr > 0.95:
                arrow_head(img, (xx, T), "u", GOLD); arrow_head(img, (xx, B), "d", GOLD)
                draw_line(img, (xx - 12, T), (xx + 12, T), 3, GOLD); draw_line(img, (xx - 12, B), (xx + 12, B), 3, GOLD)
            ca = (u - th - 0.15) / 0.3
            if ca > 0: paste(img, s.chip_h, (xx - 24, cy - s.chip_h.height / 2), eo(ca), back(ca))

print("lapisan statik...", file=sys.stderr)
BGA = background()
FLOORS = [Floor(d) for d in FLOORS_DEF]
SWITCH = C.get("SWITCH", [])          # masa tukar ke aras seterusnya, cth [7.0]
STARTS = [0.0] + list(SWITCH)
# jadual bilik menyala: aras pertama dari 5.3 s, aras lain 0.9 s selepas ia muncul
for fi, fl in enumerate(FLOORS):
    tt = 5.3 if fi == 0 else STARTS[fi] + 1.25
    last = None
    for r in fl.rooms:
        if last is not None and r[0] != last: tt += 0.15
        r[5] = tt; tt += 0.3; last = r[0]
ALL_ROOMS = [(r[0], r[5]) for fl in FLOORS for r in fl.rooms]

# ---------------- ELEMEN PANEL KANAN ----------------
CARDS = LY["CARDS"]
H0 = {"ukuran": 180, "luas": 188, "susun": 225}   # tinggi kad asal (rujukan kedudukan isi)

def card_img(w, h, label):
    im = rgba(w * SS, h * SS); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, w * SS - 3, h * SS - 3], 22 * SS, fill=CARD_FILL + (235,), outline=CARD_BORDER, width=3 * SS)
    d.rounded_rectangle([24 * SS, 22 * SS, 29 * SS, 44 * SS], 3 * SS, fill=GOLD)
    d.text((40 * SS, 33 * SS), label, font=F(700, 21 * SS), fill=SUB, anchor="lm")
    return im.resize((w, h), Image.LANCZOS)
CARD_IMG = {k: card_img(CARDS[k][2], CARDS[k][3], lb) for k, lb in
            (("ukuran", "UKURAN RUMAH"), ("luas", "KELUASAN"), ("susun", "SUSUN ATUR"))}
def cy_(key, v):  # kedudukan menegak isi kad, diskala ikut tinggi kad
    return CARDS[key][1] + v * CARDS[key][3] / H0[key]

def tag_img(fs=21):
    k = fs / 21
    f = F(800, fs)
    w = int(f.getlength("PELAN LANTAI") + 40 * k)
    hh = int(40 * k)
    im = rgba(int(w + 26 * k + f.getlength(LOKASI) + 4), hh); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 2 * k, w, hh - 3 * k], int(18 * k), fill=GOLD)
    d.text((w / 2, hh / 2), "PELAN LANTAI", font=f, fill=NAVY_TXT, anchor="mm")
    d.text((w + 16 * k, hh / 2), LOKASI, font=f, fill=(235, 240, 255), anchor="lm")
    return im
TAG = tag_img(LY.get("TAG_SIZE", 21))
TAG_X = (W - TAG.width) / 2 if LY["TAG"][0] == "center" else LY["TAG"][0]

_bs = 96
while True:  # saiz nombor ukuran supaya muat dalam kad
    N_L, N_X, N_P = (text_img(f"{LEBAR}'", F(900, _bs), GOLD), text_img("×", F(900, int(_bs * 0.875)), (255, 255, 255)),
                     text_img(f"{PANJANG}'", F(900, _bs), GOLD))
    _gap = int(_bs * 0.3)
    if N_L.width + N_X.width + N_P.width + 2 * _gap <= CARDS["ukuran"][2] - 66 or _bs <= 50: break
    _bs -= 2
SUBTXT = text_img(C.get("SUBTXT", "lebar × panjang (kaki)"), F(600, 23), SUB)
KPS = text_img("kaki", F(800, 38), (225, 232, 255)), text_img("persegi", F(800, 38), (225, 232, 255))
GROUP_LBL = [text_img(g[0], F(800, 25 if len(GROUPS_DEF) < 3 else 21), (225, 232, 255)) for g in GROUPS_DEF]
_num_cache = {}
def num_img(s, size, col):
    k = (s, size, col)
    if k not in _num_cache: _num_cache[k] = text_img(s, F(900, size), col)
    return _num_cache[k]
LUAS_FS = 118
while LUAS_FS > 60 and num_img(f"{KELUASAN:,}", LUAS_FS, GOLD).width + 22 + KPS[1].width > CARDS["luas"][2] - 60:
    LUAS_FS -= 2

# ---------------- FRAME ----------------
TR = 0.7  # tempoh peralihan aras

def frame(i):
    t = i / FPS
    img = BGA.copy()

    # --- aras-aras pelan
    for fi, fl in enumerate(FLOORS):
        t0 = STARTS[fi]
        t_end = STARTS[fi + 1] if fi + 1 < len(STARTS) else 1e9
        if t < t0 or t > t_end + TR: continue
        out = eio((t - t_end) / TR)
        if fi == 0 and out <= 0:
            fl.draw(img, t, t0)
            continue
        lay = BGA.copy()
        fl.draw(lay, t, t0 + (0.35 if fi else 0), sweep=(fi == 0), intro=(fi == 0))
        diff = lay[..., :3] - BGA[..., :3]
        if out > 0:
            dx = -int(80 * out)
            diff = np.roll(diff, dx, axis=1); diff[:, dx:] = 0
        img[..., :3] += diff * (1 - out)

    # --- tag
    ta = eo((t - 0.3) / 0.35)
    paste(img, TAG, (TAG_X - 20 * (1 - ta), LY['TAG'][1]), ta)

    def card(key, t0):
        a = eo((t - t0) / 0.3)
        x, y, w, h = CARDS[key]
        paste(img, CARD_IMG[key], (x, y + 14 * (1 - a)), a)
        return a
    # --- kad ukuran
    if card("ukuran", 1.35) > 0:
        x0 = CARDS["ukuran"][0] + 33
        xs = (x0, x0 + N_L.width + _gap, x0 + N_L.width + N_X.width + 2 * _gap)
        for im, x, t0 in ((N_L, xs[0], 1.6), (N_X, xs[1], 2.0), (N_P, xs[2], 2.4)):
            a = (t - t0) / 0.22
            if a > 0:
                yy = cy_("ukuran", 52) + (96 - _bs) * 0.5 + ((N_L.height - N_X.height) / 2 if im is N_X else 0)
                paste(img, im, (x, yy), eo(a), back(a))
        paste(img, SUBTXT, (x0 - 2, cy_("ukuran", 140)), eo((t - 2.75) / 0.3))
    # --- kad keluasan
    if card("luas", 3.0) > 0:
        x0 = CARDS["luas"][0] + 31
        n = int(round(KELUASAN * eo((t - 3.1) / 1.3)))
        ni = num_img(f"{n:,}", LUAS_FS, GOLD)
        nf = num_img(f"{KELUASAN:,}", LUAS_FS, GOLD)
        ny = cy_("luas", 52) + (118 - LUAS_FS) * 0.6 * CARDS["luas"][3] / 188
        paste(img, ni, (x0, ny))
        ka = eo((t - 4.3) / 0.3)
        if ka > 0:
            fx = x0 + nf.width + 22
            ky = ny + nf.height / 2 - (KPS[0].height + KPS[1].height + 4) / 2
            paste(img, KPS[0], (fx, ky - 6 * (1 - ka)), ka)
            paste(img, KPS[1], (fx, ky + KPS[0].height + 4 - 6 * (1 - ka)), ka)
    # --- kad susun atur
    if card("susun", 5.0) > 0:
        PX, y, PW, ch = CARDS["susun"]
        sc = ch / 225
        dv = eo((t - 5.2) / 0.3)
        ng = len(GROUPS_DEF); colw = PW / ng
        for gi, (gl, gc) in enumerate(GROUPS_DEF):
            if gi and dv > 0:
                draw_line(img, (PX + colw * gi, y + 40 * sc), (PX + colw * gi, y + (40 + 165 * dv) * sc), 2, (60, 90, 190))
            times = sorted(tr for g, tr in ALL_ROOMS if g == gi)
            cnt = sum(1 for tr in times if t >= tr)
            if cnt:
                bc = GROUP_COL[gc][1]
                nsz = 110 if sc >= 0.95 else int(110 * sc * 1.1)
                ni = num_img(str(cnt), nsz, bc); cx = PX + colw * (gi + 0.5)
                tl = max(tr for tr in times if t >= tr)     # pop setiap kali nombor naik
                a0 = (t - tl) / 0.25
                paste(img, ni, (cx - ni.width / 2, y + (55 if sc >= 0.95 else 54)), 1, back(a0) if a0 < 1 else 1)
                li = GROUP_LBL[gi]
                paste(img, li, (cx - li.width / 2, y + (172 if sc >= 0.95 else ch - 40)), eo((t - times[0]) / 0.25))

    # --- pudar ke gelap di hujung
    fo = eio((t - (DUR - 0.55)) / 0.5)
    if fo > 0: img[..., :3] *= (1 - 0.8 * fo)
    return Image.fromarray(np.clip(img[..., :3], 0, 255).astype(np.uint8))

def audio_args():
    """audio template 9.8 s; untuk video lebih panjang, ulang bahagian tengah dengan crossfade."""
    if not os.path.exists(AUDIO): return [], []
    if DUR <= 9.8:
        return ["-i", AUDIO], ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    ext = DUR - 9.8
    a_end = 7.0; b0 = a_end - ext - 0.2
    fc = (f"[1:a]atrim=0:{a_end},asetpts=PTS-STARTPTS[a];"
          f"[1:a]atrim={b0}:9.8,asetpts=PTS-STARTPTS[b];"
          f"[a][b]acrossfade=d=0.2:c1=tri:c2=tri[aout]")
    return ["-i", AUDIO], ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-b:a", "192k",
                           "-t", f"{DUR:.3f}"]

if __name__ == "__main__":
    if len(sys.argv) > 2:
        for s in sys.argv[2:]:
            frame(int(float(s) * FPS)).save(os.path.join(HERE, f"still-{s}.png"))
        sys.exit()
    out = os.path.join(HERE, C["OUT"])
    N = int(round(DUR * FPS))
    ain, aopt = audio_args()
    cmd = (["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
            "-r", str(FPS), "-i", "-"] + ain + aopt +
           ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
    ff.stdin.close(); ff.wait()
    print(out, N, "frames")
