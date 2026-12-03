"""Video pelan lantai gaya TEMPLATE_PELAN (1920x1080, 30fps, 9.8s).
Jalankan:  python3 render_pelan.py rumah/sg_manggis_3.py           -> video
           python3 render_pelan.py rumah/sg_manggis_3.py 4.0 7.4   -> still pada saat tertentu
Data setiap rumah (ukuran, dinding, pintu, bilik) dalam folder rumah/.
"""
import os, sys, subprocess, math, runpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1920, 1080, 30, 9.8
SS = 2  # supersample untuk lapisan statik
AUDIO = os.path.join(HERE, "template-audio.m4a")  # audio dari video contoh

C = runpy.run_path(sys.argv[1])
LOKASI, LEBAR, PANJANG, KELUASAN = C["LOKASI"], C["LEBAR"], C["PANJANG"], C["KELUASAN"]
# ---------------- WARNA ----------------
BG1, BG2 = (15, 31, 79), (8, 19, 50)
FLOOR = (24, 47, 101)
FLOOR_DIM = (46, 61, 93)
WALL = (255, 255, 255)
WIN = (120, 190, 240)
GOLD = (254, 195, 31)
ROOM_GOLD = (199, 172, 84)
BATH_BLUE = (52, 132, 190)
NAVY_TXT = (12, 24, 66)
CARD_FILL = (15, 29, 77)
CARD_BORDER = (36, 72, 210)
SUB = (200, 216, 254)

FD = os.path.join(HERE, "fonts")
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, f"Montserrat-{w}.ttf"), s)
    return _fc[k]

# ---------------- GEOMETRI PELAN (dari fail rumah/) ----------------
PX0, PY0, PX1, PY1 = C["HOUSE"]
fx, fy, fw, fh = C["FIT"]
S = min(fw / (PX1 - PX0), fh / C.get("FIT_H_UNITS", PY1 - PY0))
OX = fx + (fw - (PX1 - PX0) * S) / 2 - PX0 * S
OY = fy - PY0 * S
def P(x, y): return (OX + x * S, OY + y * S)
WALLS, WINDOWS, DOORS, LABELS = C["WALLS"], C["WINDOWS"], C["DOORS"], C["LABELS"]
GROUP_COL = {"gold": ((199, 172, 84), (254, 195, 31), (12, 24, 66)),
             "blue": ((52, 132, 190), (66, 160, 220), (255, 255, 255)),
             "green": ((46, 150, 120), (60, 200, 150), (255, 255, 255))}

# ---------------- LAPISAN STATIK ----------------
def sP(x, y): x, y = P(x, y); return (x * SS, y * SS)

def mk(mode="RGBA", fill=(0, 0, 0, 0)): return Image.new(mode, (W * SS, H * SS), fill)
def down(im): return im.resize((W, H), Image.LANCZOS)

def background():
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - 1100) / 1300) ** 2 + ((y - 600) / 900) ** 2).clip(0, 1)[..., None]
    arr = np.array(BG1) * (1 - d) + np.array(BG2) * d
    im = Image.fromarray(arr.astype(np.uint8))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for gx in range(0, W, 48): gd.line([(gx, 0), (gx, H)], fill=(60, 90, 170, 22))
    for gy in range(0, H, 48): gd.line([(0, gy), (W, gy)], fill=(60, 90, 170, 22))
    im.paste(g, (0, 0), g)
    return np.array(im).astype(np.float32)

def floor_mask():
    m = mk("L", 0); d = ImageDraw.Draw(m)
    for poly in C["FLOOR_POLY"]:
        d.polygon([sP(*p) for p in poly], fill=255)
    return np.array(down(m)).astype(np.float32) / 255

def rect_mask(box):
    m = mk("L", 0); d = ImageDraw.Draw(m)
    d.rectangle([*sP(box[0], box[1]), *sP(box[2], box[3])], fill=255)
    return np.array(down(m)).astype(np.float32) / 255

def lines_layer():
    im = mk(); d = ImageDraw.Draw(im)
    wt = int(C.get("WALL_W", 13) * SS)
    for bx in C.get("LIGHT", []):
        d.rectangle([*sP(bx[0], bx[1]), *sP(bx[2], bx[3])], fill=(255, 255, 255, 14))
    def bar(x0, y0, x1, y1, h, col):
        a, b = sP(x0, y0), sP(x1, y1)
        d.rectangle([min(a[0], b[0]) - h, min(a[1], b[1]) - h, max(a[0], b[0]) + h, max(a[1], b[1]) + h], fill=col)
    thin = (170, 190, 240)
    for pl in C.get("THIN", []):
        d.line([sP(*p) for p in pl], fill=thin, width=2 * SS, joint="curve")
    for w_ in WALLS: bar(*w_, wt / 2, WALL)
    for w_ in WINDOWS: bar(*w_, wt / 2 - 2 * SS, WIN)
    for (x0, y0, x1, y1) in C.get("VENTS", []):  # batu angin: blok kecil berselang
        a, b = sP(x0, y0), sP(x1, y1)
        bar(x0, y0, x1, y1, wt / 2, WALL)
        n = int(abs(b[1] - a[1]) / (8 * SS)) if x0 == x1 else int(abs(b[0] - a[0]) / (8 * SS))
        for k in range(n):
            if x0 == x1:
                yy = a[1] + (k + 0.5) * (b[1] - a[1]) / n
                d.rectangle([a[0] - wt / 2 + 2 * SS, yy - 1.5 * SS, a[0] + wt / 2 - 2 * SS, yy + 1.5 * SS], fill=FLOOR)
    for (x0, y0, x1, y1) in C.get("SLIDING", []):
        a, b = sP(x0, y0), sP(x1, y1)
        d.rectangle([a[0] - wt / 2, a[1], b[0] + wt / 2, b[1]], fill=FLOOR)
        for off in (-3, 3):
            d.line([(a[0] + off * SS, a[1]), (b[0] + off * SS, b[1])], fill=WIN, width=2 * SS)
    for (cx, cy, r, a0, a1, le) in DOORS:
        c = sP(cx, cy); rr = r * S * SS
        d.arc([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], a0, a1, fill=thin, width=2 * SS)
        d.line([c, sP(*le)], fill=WALL, width=3 * SS)
    for bx in C.get("SINKS", []):
        d.rounded_rectangle([*sP(bx[0], bx[1]), *sP(bx[2], bx[3])], 4 * SS, outline=thin, width=2 * SS)
    for bx in C.get("POSTS", []):
        d.rectangle([*sP(bx[0], bx[1]), *sP(bx[2], bx[3])], fill=(200, 210, 240))
    return np.array(down(im)).astype(np.float32)

def text_layer(names=None):
    im = mk(); d = ImageDraw.Draw(im)
    for name, (x, y) in LABELS.items():
        if names is not None and name not in names: continue
        fs = C.get("LABEL_SIZE", {}).get(name, 22 if "\n" in name else 25)
        d.multiline_text(sP(x, y), name, font=F(800, fs * SS), fill=(255, 255, 255), anchor="mm",
                         align="center", spacing=2 * SS)
    return np.array(down(im)).astype(np.float32)

def badge(num, col, txt):
    s = 52 * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=col)
    d.text((s / 2, s / 2 + SS), str(num), font=F(900, 30 * SS), fill=txt, anchor="mm")
    return im.resize((52, 52), Image.LANCZOS)

print("lapisan statik...", file=sys.stderr)
BGA = background()
FM = floor_mask()
LINES = lines_layer()
TEXT = text_layer()
GROUPS = []   # (label, warna bilik, warna lencana, warna teks, [(mask, nombor, label, badge img, masa)])
_t = 5.3
for gl, gc, rooms in C["GROUPS"]:
    rc, bc, tc = GROUP_COL[gc]
    rs = []
    for box, n, name in rooms:
        rs.append((rect_mask(box), n, name, badge(n, bc, tc), _t)); _t += 0.3
    GROUPS.append((gl, rc, bc, rs))
    _t += 0.15
X = np.arange(W, dtype=np.float32)[None, :]
Y = np.arange(H, dtype=np.float32)[:, None]

# ---------------- UTIL ----------------
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):  # sedikit overshoot untuk "pop"
    x = cl(x); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def over(base, layer, a=1.0):
    al = layer[..., 3:4] / 255 * a
    base[..., :3] = base[..., :3] * (1 - al) + layer[..., :3] * al

def tint(base, mask, col, a):
    m = (mask * a)[..., None]
    base[..., :3] = base[..., :3] * (1 - m) + np.array(col, np.float32) * m

def paste(img_np, im, xy, a=1.0, scale=1.0):
    """tampal imej RGBA PIL ke array, dengan alpha & skala dari tengah"""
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

def rgba(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def text_img(s, font, fill):
    b = font.getbbox(s)
    im = rgba(b[2] - b[0] + 4, b[3] - b[1] + 4)
    ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), s, font=font, fill=fill)
    return im

# ---------------- ELEMEN PANEL KANAN ----------------
PX = 1225; PW = 495
CARDS = {"ukuran": (312, 180), "luas": (517, 188), "susun": (730, 225)}

def card_img(h, label):
    im = rgba(PW * SS, h * SS); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, PW * SS - 3, h * SS - 3], 22 * SS, fill=CARD_FILL + (235,), outline=CARD_BORDER, width=3 * SS)
    d.rounded_rectangle([24 * SS, 22 * SS, 29 * SS, 44 * SS], 3 * SS, fill=GOLD)
    d.text((40 * SS, 33 * SS), label, font=F(700, 21 * SS), fill=SUB, anchor="lm")
    return im.resize((PW, h), Image.LANCZOS)
CARD_IMG = {"ukuran": card_img(180, "UKURAN RUMAH"), "luas": card_img(188, "KELUASAN"),
            "susun": card_img(225, "SUSUN ATUR")}

def tag_img():
    f = F(800, 21)
    w = int(f.getlength("PELAN LANTAI")) + 40
    im = rgba(w + 20 + int(F(800, 21).getlength(LOKASI)) + 10, 40); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 2, w, 37], 18, fill=GOLD)
    d.text((w / 2, 20), "PELAN LANTAI", font=f, fill=NAVY_TXT, anchor="mm")
    d.text((w + 16, 20), LOKASI, font=F(800, 21), fill=(235, 240, 255), anchor="lm")
    return im
TAG = tag_img()

def chip(text, vertical=False):
    f = F(900, 36)
    w = int(f.getlength(text)) + 44
    im = rgba(w, 48); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 47], 24, fill=GOLD)
    d.text((w / 2, 25), text, font=f, fill=NAVY_TXT, anchor="mm")
    return im.rotate(90, expand=True) if vertical else im
CHIP_W, CHIP_H = chip(f"{LEBAR} KAKI"), chip(f"{PANJANG} KAKI", True)

BIG = F(900, 96)
N_L, N_X, N_P = text_img(f"{LEBAR}'", BIG, GOLD), text_img("×", F(900, 84), (255, 255, 255)), text_img(f"{PANJANG}'", BIG, GOLD)
SUBTXT = text_img("lebar × panjang (kaki)", F(600, 23), SUB)
KPS = text_img("kaki", F(800, 38), (225, 232, 255)), text_img("persegi", F(800, 38), (225, 232, 255))
GROUP_LBL = [text_img(g[0], F(800, 25 if len(GROUPS) < 3 else 21), (225, 232, 255)) for g in GROUPS]
_num_cache = {}
LUAS_FS = 118  # kecilkan sehingga nombor + 'persegi' muat dalam kad
while LUAS_FS > 60 and text_img(f"{KELUASAN:,}", F(900, LUAS_FS), GOLD).width + 22 + KPS[1].width > PW - 60:
    LUAS_FS -= 2
def num_img(s, size, col):
    k = (s, size, col)
    if k not in _num_cache: _num_cache[k] = text_img(s, F(900, size), col)
    return _num_cache[k]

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

# ---------------- FRAME ----------------
L, T = P(PX0, PY0)
R, B = P(PX1, PY1)

def frame(i):
    t = i / FPS
    img = BGA.copy()

    # --- lantai + dinding muncul (wipe pepenjuru 0.15–0.85s)
    rv = eio((t - 0.15) / 0.7)
    if rv > 0:
        diag = (X - L) / (R - L) * 0.55 + (Y - T) / (B - T) * 0.45
        wipe = np.clip((rv * 1.25 - diag) / 0.18, 0, 1)
        fm = FM * wipe
        # lantai: biasa -> sapuan emas -> pudar kelabu ketika susun atur
        floor = np.zeros((H, W, 3), np.float32) + np.array(FLOOR, np.float32)
        sw = eio((t - 3.1) / 0.95)                # sapuan emas kiri->kanan
        sw_out = eio((t - 4.75) / 0.4)
        if sw > 0 and sw_out < 1:
            band = np.clip((sw * 1.15 - (X - L) / (R - L)) / 0.15, 0, 1)
            gm = band * (1 - sw_out)
            floor = floor * (1 - 0.42 * gm[..., None]) + np.array(GOLD, np.float32) * 0.42 * gm[..., None]
        dim = eio((t - 4.85) / 0.4)
        if dim > 0:
            floor = floor * (1 - dim) + np.array(FLOOR_DIM, np.float32) * dim
        img[..., :3] = img[..., :3] * (1 - fm[..., None]) + floor * fm[..., None]
        # bilik tidur & bilik air menyala satu-satu
        for gl, rc, bc, rs in GROUPS:
            for m, n, name, bimg, t0 in rs:
                a = eo((t - t0) / 0.25)
                if a > 0: tint(img, m * wipe, rc, a)
        lw = LINES.copy(); lw[..., 3] *= wipe
        over(img, lw)

    # --- label bilik
    la = eo((t - 1.0) / 0.35)
    if la > 0: over(img, TEXT, la)

    # --- lencana nombor
    for gl, rc, bc, rs in GROUPS:
        for m, n, name, bimg, t0 in rs:
            a = (t - t0) / 0.25
            if a > 0:
                x, y = P(*LABELS[name])
                dx, dy = C.get("BADGE_OFFSET", {}).get(name, (0, -82 if "\n" in name else -72))
                paste(img, bimg, (x - 26 + dx, y + dy), eo(a), back(a))

    # --- garis dimensi atas (lebar)
    dt = eo((t - 1.4) / 0.45)
    if dt > 0:
        cx, yy = (L + R) / 2, 68
        hw = (R - L) / 2 * dt
        draw_line(img, (cx - hw, yy), (cx + hw, yy), 3, GOLD)
        if dt > 0.95:
            arrow_head(img, (L, yy), "l", GOLD); arrow_head(img, (R, yy), "r", GOLD)
            draw_line(img, (L, yy - 12), (L, yy + 12), 3, GOLD); draw_line(img, (R, yy - 12), (R, yy + 12), 3, GOLD)
        ca = (t - 1.55) / 0.3
        if ca > 0: paste(img, CHIP_W, (cx - CHIP_W.width / 2, yy - 24), eo(ca), back(ca))
    # --- garis dimensi kanan (panjang)
    dr = eo((t - 2.2) / 0.45)
    if dr > 0:
        xx, cy = R + 95, (T + B) / 2
        hh = (B - T) / 2 * dr
        draw_line(img, (xx, cy - hh), (xx, cy + hh), 3, GOLD)
        if dr > 0.95:
            arrow_head(img, (xx, T), "u", GOLD); arrow_head(img, (xx, B), "d", GOLD)
            draw_line(img, (xx - 12, T), (xx + 12, T), 3, GOLD); draw_line(img, (xx - 12, B), (xx + 12, B), 3, GOLD)
        ca = (t - 2.35) / 0.3
        if ca > 0: paste(img, CHIP_H, (xx - 24, cy - CHIP_H.height / 2), eo(ca), back(ca))

    # --- tag
    ta = eo((t - 0.3) / 0.35)
    paste(img, TAG, (1245 - 20 * (1 - ta), 258), ta)

    # --- kad ukuran
    def card(key, t0):
        a = eo((t - t0) / 0.3)
        y, h = CARDS[key]
        paste(img, CARD_IMG[key], (PX, y + 14 * (1 - a)), a)
        return a
    if card("ukuran", 1.35) > 0:
        y = CARDS["ukuran"][0]
        for im, x, t0 in ((N_L, 1258, 1.6), (N_X, 1430, 2.0), (N_P, 1505, 2.4)):
            a = (t - t0) / 0.22
            if a > 0: paste(img, im, (x, y + 52 + (8 if im is N_X else 0)), eo(a), back(a))
        a = eo((t - 2.75) / 0.3)
        paste(img, SUBTXT, (1256, y + 140), a)

    # --- kad keluasan + kiraan naik
    if card("luas", 3.0) > 0:
        y = CARDS["luas"][0]
        c = eo((t - 3.1) / 1.3)
        n = int(round(KELUASAN * c))
        s = f"{n:,}"
        ni = num_img(s, LUAS_FS, GOLD)
        paste(img, ni, (1256, y + 52 + (118 - LUAS_FS) * 0.6))
        ka = eo((t - 4.3) / 0.3)
        if ka > 0:
            fx = 1256 + num_img(f"{KELUASAN:,}", LUAS_FS, GOLD).width + 22
            paste(img, KPS[0], (fx, y + 70 - 6 * (1 - ka)), ka)
            paste(img, KPS[1], (fx, y + 112 - 6 * (1 - ka)), ka)

    # --- kad susun atur
    if card("susun", 5.0) > 0:
        y = CARDS["susun"][0]
        dv = eo((t - 5.2) / 0.3)
        ng = len(GROUPS); colw = PW / ng
        for gi, (gl, rc, bc, rs) in enumerate(GROUPS):
            if gi: draw_line(img, (PX + colw * gi, y + 40), (PX + colw * gi, y + 40 + 165 * dv), 2, (60, 90, 190))
            cnt = sum(1 for r in rs if t >= r[4])
            if cnt:
                ni = num_img(str(cnt), 110, bc); cx = PX + colw * (gi + 0.5)
                a0 = (t - rs[0][4]) / 0.25
                paste(img, ni, (cx - ni.width / 2, y + 55), 1, back(a0) if a0 < 1 else 1)
                li = GROUP_LBL[gi]
                paste(img, li, (cx - li.width / 2, y + 172), eo(a0))

    # --- pudar ke gelap di hujung
    fo = eio((t - 9.25) / 0.5)
    if fo > 0: img[..., :3] *= (1 - 0.8 * fo)
    return Image.fromarray(np.clip(img[..., :3], 0, 255).astype(np.uint8))

if __name__ == "__main__":
    if len(sys.argv) > 2:
        for s in sys.argv[2:]:
            frame(int(float(s) * FPS)).save(os.path.join(HERE, f"still-{s}.png"))
        sys.exit()
    out = os.path.join(HERE, C["OUT"])
    N = int(round(DUR * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"]
    if os.path.exists(AUDIO): cmd += ["-i", AUDIO, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
    ff.stdin.close(); ff.wait()
    print(out, N, "frames")
