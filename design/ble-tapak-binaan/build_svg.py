#!/usr/bin/env python3
"""Jana SVG berlapis (layer) untuk ilustrasi tapak binaan BLE.

Setiap kumpulan <g> paling atas = satu layer dalam Adobe Illustrator
(guna buka_dalam_illustrator.jsx untuk tukar terus jadi layer + simpan .ai).
Jalankan:  python3 build_svg.py  [laluan_gambar_rujukan]
"""
import base64, io, math, random, sys, os

W, H = 1443, 1090
INK = "#2f3d6b"      # biru pensel utama
INK2 = "#7d89ad"     # biru lembut (latar belakang)
INK3 = "#b4bdd6"     # sangat lembut (gunung / bayang)
LOGO = "#1f2f63"
rnd = random.Random(7)

def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")

def pts(p):
    return " ".join(f"{f(x)},{f(y)}" for x, y in p)

class G:
    def __init__(self, gid, **attrs):
        self.gid, self.attrs, self.items = gid, attrs, []
    def add(self, s):
        self.items.append(s if isinstance(s, str) else s.render()); return self
    def sub(self, gid, **attrs):
        g = G(gid, **attrs); self.items.append(g); return g
    def render(self):
        a = "".join(f' {k.replace("_","-")}="{v}"' for k, v in self.attrs.items())
        body = "\n".join(i if isinstance(i, str) else i.render() for i in self.items)
        return f'<g id="{self.gid}" data-name="{self.gid}"{a}>\n{body}\n</g>'

def line(x1, y1, x2, y2, c=INK, w=1.5):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def poly(p, c=INK, w=1.6, fill="#fff"):
    return f'<polygon points="{pts(p)}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'
def pline(p, c=INK, w=1.5):
    return f'<polyline points="{pts(p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def rect(x, y, w_, h_, c=INK, w=1.6, fill="#fff", rx=0):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w_)}" height="{f(h_)}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>'
def circ(cx, cy, r, c=INK, w=1.6, fill="#fff"):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>'
def ell(cx, cy, rx, ry, c=INK, w=1.6, fill="#fff", rot=0):
    t = f' transform="rotate({rot} {f(cx)} {f(cy)})"' if rot else ""
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{c}" stroke-width="{w}"{t}/>'
def path(d, c=INK, w=1.6, fill="#fff"):
    return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'

def box(g, x, y, w_, h_, dx=10, dy=-7, c=INK, sw=1.5, fill="#fff"):
    """Kotak isometrik ringkas: muka depan (x,y,w,h) + atas + sisi kanan."""
    g.add(poly([(x, y), (x + dx, y + dy), (x + w_ + dx, y + dy), (x + w_, y)], c, sw, fill))
    g.add(poly([(x + w_, y), (x + w_ + dx, y + dy), (x + w_ + dx, y + h_ + dy), (x + w_, y + h_)], c, sw, fill))
    g.add(rect(x, y, w_, h_, c, sw, fill))

def hatch(g, x0, y0, x1, y1, step=6, c=INK3, w=0.8, slope=1.0):
    """Garis lorek pendek dalam kotak (untuk bayang)."""
    x = x0
    while x < x1:
        g.add(line(x, y1, min(x + (y1 - y0) / slope, x1), y0 if x + (y1 - y0) / slope <= x1 else y1 - (x1 - x) * slope, c, w))
        x += step

# ---------------------------------------------------------------- latar
def background():
    return G("01_Latar_Putih").add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')

def mountains():
    g = G("02_Gunung")
    g.add(path("M0,505 C60,480 110,455 165,438 C205,428 240,450 270,462 C300,448 330,452 365,470 C395,485 430,500 470,505",
               INK3, 1.4, "none"))
    g.add(path("M1010,500 C1060,480 1120,455 1185,436 C1220,428 1250,445 1280,462 C1310,452 1350,458 1390,478 C1415,490 1430,495 1443,498",
               INK3, 1.4, "none"))
    for (x, y, l) in [(150, 452, 60), (1180, 450, 70), (290, 470, 40), (1320, 474, 45)]:
        for i in range(5):
            g.add(line(x + i * 7, y + i * 2, x + i * 7 - l * 0.3, y + l * 0.5, INK3, 0.7))
    return g

def tree(g, cx, base, h, r, c=INK2, tall=False):
    top = base - h
    g.add(line(cx, base, cx, top + r * 0.6, c, 1.3))
    g.add(line(cx, top + r * 1.1, cx - r * 0.45, top + r * 0.5, c, 1.0))
    g.add(line(cx, top + r * 1.2, cx + r * 0.5, top + r * 0.6, c, 1.0))
    blobs = [(-0.55, 0.1, .55), (0.5, 0.15, .55), (0, -0.35, .62), (-0.2, 0.45, .5), (0.3, 0.45, .5)]
    if tall:
        blobs += [(0, -0.9, .5)]
    for bx, by, br in blobs:
        x, y, rr = cx + bx * r, top + by * r, br * r
        n = 9
        d = ""
        for k in range(n + 1):
            a = 2 * math.pi * k / n
            px, py = x + rr * math.cos(a), y + rr * 0.85 * math.sin(a)
            if k == 0:
                d = f"M{f(px)},{f(py)}"
            else:
                a0 = 2 * math.pi * (k - 0.5) / n
                qx, qy = x + rr * 1.25 * math.cos(a0), y + rr * 1.05 * math.sin(a0)
                d += f" Q{f(qx)},{f(qy)} {f(px)},{f(py)}"
        g.add(path(d + "Z", c, 1.0, "#fff"))
    for _ in range(int(r * 0.9)):   # tekstur daun
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, r * 0.8)
        x, y = cx + d * math.cos(a), top + 0.05 * r + d * 0.8 * math.sin(a)
        g.add(line(x, y, x + 2.5, y + 1.5, INK3, 0.8))

def trees():
    g = G("03_Pokok")
    back = g.sub("Pokok_Belakang")
    for cx, base, h, r in [(25, 560, 80, 26), (70, 545, 95, 28), (300, 560, 110, 26), (350, 550, 90, 24),
                           (390, 560, 120, 28), (430, 540, 130, 28), (1080, 545, 130, 28), (1115, 555, 110, 26),
                           (1350, 545, 120, 30), (1410, 555, 100, 28), (1200, 560, 85, 24)]:
        tree(back, cx, base, h, r, INK2, tall=h > 105)
    behind = g.sub("Pokok_Belakang_Rumah")
    for cx, base, h, r in [(475, 520, 110, 32), (545, 505, 100, 30), (790, 470, 90, 30), (1040, 520, 100, 26)]:
        tree(behind, cx, base, h, r, INK2, tall=True)
    front = g.sub("Pokok_Depan")
    for cx, base, h, r in [(125, 600, 95, 30), (195, 575, 80, 24), (260, 600, 105, 30), (395, 615, 75, 24),
                           (1060, 620, 80, 24), (1255, 590, 100, 30), (1300, 600, 85, 26), (1395, 610, 90, 30)]:
        tree(front, cx, base, h, r, INK2, tall=h > 95)
    return g

def stilt_house(g, x, floor, w, wall_h=30, roof_h=26, stilt=22, c=INK2, depth=0):
    # tiang
    for i in range(5):
        sx = x + 6 + i * (w - 12) / 4
        g.add(line(sx, floor, sx, floor + stilt, c, 1.2))
    g.add(line(x + 6, floor + stilt * 0.6, x + w - 6, floor + stilt * 0.6, INK3, 0.8))
    # tangga
    g.add(line(x + w * 0.55, floor, x + w * 0.62, floor + stilt, c, 1.0))
    g.add(line(x + w * 0.63, floor, x + w * 0.70, floor + stilt, c, 1.0))
    for k in range(1, 4):
        t = k / 4
        g.add(line(x + w * (0.55 + 0.07 * t), floor + stilt * t, x + w * (0.63 + 0.07 * t), floor + stilt * t, c, 0.8))
    # dinding + lantai
    g.add(rect(x, floor - wall_h, w, wall_h, c, 1.2))
    g.add(line(x - 3, floor, x + w + 3, floor, c, 1.6))
    for k in range(1, int(w / 6)):
        g.add(line(x + k * 6, floor - wall_h + 2, x + k * 6, floor - 1, INK3, 0.6))
    nwin = max(2, int(w / 38))
    for k in range(nwin):
        wx = x + 8 + k * (w - 16) / nwin
        g.add(rect(wx, floor - wall_h + 7, 13, 14, c, 1.0))
        g.add(line(wx + 6.5, floor - wall_h + 7, wx + 6.5, floor - wall_h + 21, c, 0.8))
    # bumbung
    ov = 10
    g.add(poly([(x - ov, floor - wall_h), (x + w * 0.22, floor - wall_h - roof_h), (x + w * 0.78, floor - wall_h - roof_h),
                (x + w + ov, floor - wall_h)], c, 1.3))
    for k in range(1, 7):
        t = k / 7
        xa, xb = x - ov + (w * 0.22 + ov) * t, x + w + ov - (w * 0.22 + ov) * t
        yy = floor - wall_h - roof_h * t
        g.add(line(xa, yy, xb, yy, INK3, 0.7))

def kampung_left():
    g = G("04_Rumah_Kampung_Kiri")
    stilt_house(g.sub("Rumah_Kiri_Besar"), 42, 600, 140, 34, 30, 26)
    stilt_house(g.sub("Rumah_Kiri_Belakang"), 250, 585, 95, 24, 20, 20)
    stilt_house(g.sub("Rumah_Kiri_Tengah"), 215, 603, 120, 30, 26, 22)
    stilt_house(g.sub("Rumah_Kiri_Kecil"), 320, 600, 65, 26, 22, 22)
    return g

def kampung_right():
    g = G("05_Rumah_Kampung_Kanan")
    stilt_house(g.sub("Rumah_Kanan_Belakang"), 1140, 588, 85, 24, 20, 20)
    stilt_house(g.sub("Rumah_Kanan_Kecil"), 1082, 605, 70, 26, 22, 20)
    stilt_house(g.sub("Rumah_Kanan_Besar"), 1250, 600, 150, 36, 32, 26)
    return g

def ground():
    g = G("06_Tanah_Jalan")
    for (x1, x2, y) in [(0, 420, 640), (900, 1443, 640), (60, 360, 700), (1080, 1400, 720), (0, 250, 760),
                        (1200, 1443, 780)]:
        g.add(line(x1, y, x2, y, INK3, 0.8))
    tr = g.sub("Kesan_Tayar")
    tr.add(path("M845,760 C800,820 720,880 640,960 C600,1000 590,1050 600,1090", INK3, 1.4, "none"))
    tr.add(path("M880,760 C850,830 780,900 720,970 C690,1010 690,1050 700,1090", INK3, 1.4, "none"))
    tr.add(path("M780,790 C860,840 930,900 960,1000 C970,1040 975,1070 980,1090", INK3, 1.2, "none"))
    tr.add(path("M830,780 C920,830 1000,900 1040,980 C1060,1020 1070,1060 1080,1090", INK3, 1.2, "none"))
    tr.add(path("M300,800 C420,800 520,790 620,770", INK3, 1.0, "none"))
    pb = g.sub("Batu_Kerikil")
    for (x, y) in [(640, 920), (660, 975), (705, 960), (705, 1030), (740, 1060), (690, 1010), (770, 990), (810, 1045),
                   (785, 935), (650, 1050), (720, 905), (830, 990)]:
        pb.add(path(f"M{x-4},{y+2} Q{x},{y-4} {x+4},{y+2} Z", INK, 1.0, "#dfe4f0"))
    return g

# ---------------------------------------------------------------- rumah utama
def bricks(g, x0, y0, x1, y1, bh=9, bw=22, c=INK3):
    y, row = y0, 0
    while y < y1:
        g.add(line(x0, y, x1, y, c, 0.7))
        off = (bw / 2) if row % 2 else 0
        x = x0 + off
        while x < x1:
            g.add(line(x, y, x, min(y + bh, y1), c, 0.6))
            x += bw
        y += bh; row += 1

def main_house():
    g = G("07_Rumah_Utama")
    walls = g.sub("Dinding_Bata")
    walls.add(rect(445, 518, 290, 142))
    bricks(walls, 446, 520, 734, 659)
    walls.add(poly([(735, 518), (900, 505), (900, 650), (735, 660)]))
    bricks(walls, 737, 512, 899, 655)
    walls.add(line(735, 518, 735, 660, INK, 1.6))
    win = g.sub("Tingkap")
    for wx in (470, 545):
        win.add(rect(wx, 540, 55, 62, INK, 1.8))
        win.add(line(wx + 27.5, 540, wx + 27.5, 602, INK, 1.2))
        win.add(line(wx, 562, wx + 55, 562, INK, 1.2))
        win.add(rect(wx - 4, 602, 63, 5, INK, 1.2))
    win.add(rect(790, 540, 50, 55, INK, 1.8))
    win.add(line(815, 540, 815, 595, INK, 1.2))
    win.add(line(790, 560, 840, 560, INK, 1.2))
    roof = g.sub("Bumbung_Genting")
    roof.add(poly([(425, 522), (548, 432), (652, 432), (742, 520)], INK, 1.8))
    for k in range(1, 11):
        t = k / 11
        roof.add(line(425 + 123 * t, 522 - 90 * t, 742 - 90 * t, 520 - 88 * t, INK2, 0.9))
    for k in range(0, 26):
        xb = 440 + k * 12
        roof.add(line(xb, 520, xb + (595 - xb) * 0.18, 520 - 16, INK3, 0.6))
    roof.add(line(548, 432, 652, 432, INK, 2.2))
    roof.add(rect(420, 518, 328, 5, INK, 1.4))
    porch = g.sub("Anjung_Porch")
    porch.add(poly([(622, 492), (735, 452), (848, 492)], INK, 1.8))
    for k in range(1, 6):
        t = k / 6
        porch.add(line(622 + 113 * t * 0.0 + 113 * t, 492 - 40 * t, 848 - 113 * t, 492 - 40 * t, INK3, 0.6)) if False else None
        porch.add(line(735 - 113 * (1 - t), 492 - 40 * t, 735 + 113 * (1 - t), 492 - 40 * t, INK3, 0.6))
    porch.add(rect(618, 492, 234, 14, INK, 1.8))
    porch.add(rect(660, 520, 70, 4, INK2, 1.0))
    porch.add(rect(672, 530, 46, 110, INK, 1.6))       # pintu
    porch.add(rect(678, 538, 34, 42, INK2, 1.0))
    porch.add(rect(678, 588, 34, 46, INK2, 1.0))
    porch.add(circ(712, 590, 2, INK, 1.0, INK))
    for cx in (640, 808):                              # tiang
        porch.add(rect(cx - 9, 506, 18, 134, INK, 1.8))
        porch.add(rect(cx - 12, 506, 24, 7, INK, 1.4))
        porch.add(rect(cx - 12, 633, 24, 8, INK, 1.4))
        porch.add(line(cx + 4, 513, cx + 4, 632, INK3, 0.8))
    steps = g.sub("Tangga_Depan")
    for i, (x, y, w_) in enumerate([(640, 640, 150), (650, 652, 132), (660, 664, 114)]):
        steps.add(rect(x - (i * -0), y, w_, 12, INK, 1.4))
    steps.add(poly([(600, 640), (640, 640), (640, 676), (608, 676)], INK, 1.2))
    bricks(steps, 641, 641, 789, 651, bh=5, bw=14)
    return g

def roof_truss():
    g = G("08_Bumbung_Kekuda")
    n = 5
    for i in reversed(range(n)):
        ox, oy = i * 16, -i * 9
        bx0, bx1, by = 738 + ox, 925 + ox * 0.2, 508 + oy
        ax, ay = 832 + ox, 405 + oy
        c = INK if i == 0 else INK2
        w = 2.2 if i == 0 else 1.4
        g.add(pline([(bx0, by), (ax, ay), (bx1, by)], c, w))
        g.add(line(bx0, by, bx1, by, c, w * 0.8))
        g.add(line(ax, ay, ax, by, c, w * 0.6))
        g.add(line((bx0 + ax) / 2, (by + ay) / 2, ax, by, c, w * 0.5))
        g.add(line((bx1 + ax) / 2, (by + ay) / 2, ax, by, c, w * 0.5))
    for t in (0.0, 0.33, 0.66, 1.0):   # gulung (purlin)
        x0 = 738 + (832 - 738) * t; y0 = 508 + (405 - 508) * t
        g.add(line(x0, y0, x0 + 16 * (n - 1), y0 - 9 * (n - 1), INK, 1.4))
    g.add(line(832, 405, 832 + 16 * (n - 1), 405 - 9 * (n - 1), INK, 2.4))
    return g

def scaffolding():
    g = G("09_Perancah")
    xs = [905, 945, 985, 1025, 1060]
    top, bot = 352, 700
    for i, x in enumerate(xs):
        g.add(line(x, top - (0 if i % 2 else 6), x, bot - i * 2, INK, 2.0))
        g.add(rect(x - 6, bot - i * 2, 12, 4, INK, 1.2))
    levels = [370, 430, 490, 550, 610, 670]
    for y in levels:
        g.add(line(xs[0] - 6, y, xs[-1] + 6, y, INK, 1.8))
        g.add(line(xs[0], y + 6, xs[-1], y + 6, INK2, 1.0))
    for a, b in zip(levels, levels[1:]):
        for i in range(len(xs) - 1):
            if (i + levels.index(a)) % 2 == 0:
                g.add(line(xs[i], b, xs[i + 1], a, INK2, 1.2))
            else:
                g.add(line(xs[i], a, xs[i + 1], b, INK2, 1.2))
    for y in (550, 610):          # papan pijak
        g.add(rect(xs[0] - 4, y - 5, xs[-1] - xs[0] + 8, 5, INK, 1.2))
    return g

# ---------------------------------------------------------------- pekerja
def worker(g, x, y, s=1.0, pose="stand", face=1):
    """x,y = kaki (tengah bawah). face=1 hadap kanan."""
    def P(dx, dy):
        return (x + dx * s * face, y + dy * s)
    if pose == "stand":
        hip, sh, head = P(0, -42), P(0, -78), P(0, -92)
        legs = [(P(-5, -42), P(-8, 0)), (P(5, -42), P(6, 0))]
        arms = [(P(-8, -74), P(-12, -50)), (P(8, -74), P(18, -60))]
    elif pose == "crouch":
        hip, sh, head = P(-4, -22), P(4, -50), P(10, -64)
        legs = [(P(-4, -22), P(12, -18)), (P(12, -18), P(10, 0)), (P(-4, -22), P(-14, -4)), (P(-14, -4), P(-6, 0))]
        arms = [(P(4, -46), P(22, -30)), (P(8, -46), P(26, -24))]
    elif pose == "bend":
        hip, sh, head = P(-6, -42), P(14, -66), P(24, -74)
        legs = [(P(-8, -42), P(-14, 0)), (P(-2, -42), P(4, 0))]
        arms = [(P(12, -62), P(30, -40)), (P(16, -64), P(34, -46))]
    else:  # reach (kerja di dinding)
        hip, sh, head = P(0, -42), P(2, -78), P(4, -92)
        legs = [(P(-6, -42), P(-10, 0)), (P(5, -42), P(8, 0))]
        arms = [(P(4, -74), P(26, -92)), (P(-2, -74), P(14, -60))]
    for a, b in legs:
        g.add(line(*a, *b, INK, 7 * s)); g.add(line(*a, *b, "#fff", 4 * s))
    tor = [(sh[0] - 11 * s, sh[1]), (sh[0] + 11 * s, sh[1]), (hip[0] + 10 * s, hip[1]), (hip[0] - 10 * s, hip[1])]
    g.add(poly(tor, INK, 1.6))
    g.add(line(sh[0], sh[1] + 4, hip[0], hip[1] - 2, INK3, 0.8))
    for a, b in arms:
        g.add(line(*a, *b, INK, 6 * s)); g.add(line(*a, *b, "#fff", 3 * s))
    g.add(circ(head[0], head[1], 8 * s, INK, 1.4))
    g.add(path(f"M{f(head[0]-10*s)},{f(head[1]-2*s)} Q{f(head[0])},{f(head[1]-17*s)} {f(head[0]+10*s)},{f(head[1]-2*s)} Z",
               INK, 1.5, "#fff"))
    g.add(line(head[0] - 12 * s, head[1] - 2 * s, head[0] + 12 * s, head[1] - 2 * s, INK, 1.6))

def workers():
    g = G("11_Pekerja")
    a = g.sub("Pekerja_1_Tangga_Klipbod"); worker(a, 655, 640, 0.75, "stand")
    a.add(rect(664, 578, 12, 15, INK, 1.2))
    b = g.sub("Pekerja_2_Mencangkung"); worker(b, 572, 728, 0.75, "crouch")
    c = g.sub("Pekerja_3_Bongkok"); worker(c, 770, 690, 0.75, "bend")
    c.add(rect(792, 656, 16, 10, INK, 1.2))
    d = g.sub("Pekerja_4_Atas_Dinding"); worker(d, 840, 612, 0.75, "reach")
    return g

# ---------------------------------------------------------------- jentera
def excavator():
    g = G("12_Jengkaut")
    tr = g.sub("Rantai_Track")
    tr.add(path("M372,694 H520 A16,16 0 0 1 520,728 H372 A16,16 0 0 1 372,694 Z", INK, 2.0))
    for i in range(30):
        tr.add(line(368 + i * 5.3, 724, 370 + i * 5.3, 729, INK2, 0.8))
    for cx in (376, 410, 446, 482, 516):
        tr.add(circ(cx, 711, 9 if cx in (376, 516) else 6, INK, 1.4))
    bd = g.sub("Badan")
    bd.add(rect(392, 684, 120, 10, INK, 1.6))
    bd.add(poly([(362, 640), (470, 640), (478, 684), (360, 684)], INK, 1.8))
    for k in range(4):
        bd.add(line(368, 652 + k * 7, 400, 652 + k * 7, INK3, 1.0))
    cab = g.sub("Kabin")
    cab.add(path("M402,640 V604 Q404,596 412,596 H452 Q462,596 466,606 L478,640 Z", INK, 1.8))
    cab.add(path("M410,636 V608 Q411,603 416,603 H448 Q455,603 458,610 L468,636 Z", INK2, 1.2, "#f4f6fb"))
    cab.add(circ(434, 620, 7, INK2, 1.0))
    arm = g.sub("Lengan_Boom")
    arm.add(poly([(470, 668), (548, 598), (566, 606), (572, 620), (488, 682)], INK, 1.8))
    arm.add(line(500, 664, 552, 612, INK2, 1.0))
    arm.add(poly([(556, 600), (576, 604), (626, 676), (610, 684)], INK, 1.8))
    arm.add(circ(560, 606, 5, INK, 1.4))
    arm.add(line(520, 650, 590, 640, INK, 3.0))
    bk = g.sub("Baldi_Bucket")
    bk.add(path("M604,676 Q628,668 640,682 L646,712 Q620,724 602,712 Z", INK, 1.8))
    for i in range(4):
        bk.add(poly([(604 + i * 10, 712 + i * 1.5), (608 + i * 10, 722 + i * 1.5), (612 + i * 10, 714 + i * 1.5)], INK, 1.0))
    bk.add(circ(618, 678, 4, INK, 1.2))
    return g

def mixer_truck():
    g = G("13_Lori_Simen")
    ch = g.sub("Casis")
    ch.add(rect(846, 676, 214, 14, INK, 1.6))
    ch.add(rect(944, 664, 116, 12, INK, 1.4))
    dr = g.sub("Dram_Pengadun", transform="translate(928 640) scale(0.85) translate(-928 -640)")
    dr.add(path("M928,622 C930,580 990,560 1040,570 L1062,598 C1066,636 1030,664 990,668 Z", INK, 2.0))
    for t in (0.25, 0.45, 0.65, 0.85):
        x1, y1 = 928 + (1040 - 928) * t, 622 + (570 - 622) * t - 18 * math.sin(t * math.pi)
        dr.add(path(f"M{f(x1)},{f(y1)} Q{f(x1+30)},{f(y1+40)} {f(x1+10)},{f(y1+70 - t*20)}", INK2, 1.1, "none"))
    dr.add(ell(1052, 584, 10, 18, INK, 1.6, "#fff", rot=-30))
    dr.add(pline([(1058, 600), (1078, 612), (1074, 640)], INK, 2.0))
    dr.add(pline([(948, 664), (948, 636), (1005, 664)], INK, 1.6))
    cb = g.sub("Kabin_Lori")
    cb.add(path("M848,676 V626 Q850,612 864,612 H912 Q924,612 926,626 V676 Z", INK, 2.0))
    cb.add(path("M856,646 V626 Q857,620 864,620 H904 Q912,620 914,628 V646 Z", INK2, 1.2, "#f4f6fb"))
    cb.add(rect(852, 652, 36, 18, INK, 1.2))
    for k in range(4):
        cb.add(line(856, 656 + k * 4, 884, 656 + k * 4, INK2, 0.8))
    cb.add(rect(890, 650, 12, 5, INK, 1.0))
    cb.add(rect(840, 664, 10, 18, INK, 1.4))
    rd = g.sub("Tayar")
    for cx in (882, 990, 1036):
        rd.add(circ(cx, 694, 18, INK, 2.0))
        rd.add(circ(cx, 694, 8, INK, 1.4))
        rd.add(path(f"M{cx-24},{690} Q{cx},{664} {cx+24},{690}", INK, 1.4, "none"))
    return g

def sand(g, pts_d, x0, x1, y0, y1, n=260, c=INK2):
    g.add(path(pts_d, INK, 1.6, "#fff"))
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
        g.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="0.9" fill="{c}"/>')

def sand_piles():
    g = G("10_Longgokan_Pasir")
    m = g.sub("Pasir_Tengah")
    m.add(path("M600,722 C640,700 680,668 712,652 C730,646 744,650 760,664 C790,690 830,712 850,722 Z", INK, 1.6))
    for _ in range(330):
        x = rnd.uniform(612, 842); top = 722 - max(0, 70 - abs(x - 725) * 0.6)
        y = rnd.uniform(top + 3, 720)
        m.add(f'<circle cx="{f(x)}" cy="{f(y)}" r="0.9" fill="{INK2}"/>')
    return g

# ---------------------------------------------------------------- bahan
def cement_bag(g, x, y, w_=40, h_=18):
    d = (f"M{x},{y+3} Q{x+w_/2},{y-3} {x+w_},{y+3} Q{x+w_+4},{y+h_/2} {x+w_},{y+h_-2} "
         f"Q{x+w_/2},{y+h_+3} {x},{y+h_-2} Q{x-4},{y+h_/2} {x},{y+3} Z")
    g.add(path(d, INK, 1.5))
    g.add(path(f"M{x+6},{y+h_/2} Q{x+w_/2},{y+h_/2+3} {x+w_-6},{y+h_/2}", INK3, 0.9, "none"))

def middle_materials():
    g = G("14_Bahan_Tengah")
    cb = g.sub("Guni_Simen_Tengah")
    for row, n in enumerate([3, 3, 3]):
        for i in range(n):
            cement_bag(cb, 530 + i * 42 + row * 3, 782 - row * 18, 40, 20)
    cb.add(path("M652,800 Q660,794 668,800 Z", INK, 1.0, "#dfe4f0"))
    br = g.sub("Bata_Tengah")
    for row, xs in enumerate([[680, 705, 730, 755], [692, 717, 742], [704, 729]]):
        for x in xs:
            box(br, x, 770 - row * 13, 24, 13, 8, -6)
    tb = g.sub("Kayu_Tengah")
    for row in range(3):
        for i in range(2 if row < 2 else 1):
            box(tb, 800 + i * 6 + row * 4, 785 - row * 16 + i * 0, 190 - row * 10, 15, 14, -10)
    return g

def blocks_left():
    g = G("15_Blok_Simen_Kiri")
    pl = g.sub("Palet")
    pl.add(poly([(40, 960), (78, 930), (288, 930), (250, 960)], INK, 1.6))
    pl.add(rect(40, 960, 210, 22, INK, 1.6))
    pl.add(poly([(250, 960), (288, 930), (288, 952), (250, 982)], INK, 1.6))
    for x in (46, 140, 236):
        pl.add(rect(x, 966, 12, 16, INK2, 1.0))
    bl = g.sub("Blok_Simen")
    bw, bh = 48, 36
    rows = [(55, 925, 4), (75, 889, 3), (95, 853, 2)]
    # baris belakang (offset)
    for (x0, y0, n) in rows:
        for i in range(n):
            x = x0 + i * bw + 24; y = y0 - 18
            box(bl, x, y, bw, bh, 18, -14, INK2, 1.1)
        for i in range(n):
            x = x0 + i * bw; y = y0
            box(bl, x, y, bw, bh, 18, -14)
    for (x0, y0, n) in rows[-1:]:
        for i in range(n):
            x = x0 + i * bw
            for hx in (8, 26):
                bl.add(poly([(x + hx + 2, y0 - 3), (x + hx + 8, y0 - 11), (x + hx + 18, y0 - 11), (x + hx + 12, y0 - 3)], INK, 1.2, "#e6e9f2"))
    return g

def rebar_timber():
    g = G("16_Besi_Tetulang_Kayu")
    kb = g.sub("Kayu_Balak")
    kb.add(poly([(340, 1010), (470, 932), (500, 944), (372, 1024)], INK, 1.6))
    kb.add(poly([(340, 1010), (372, 1024), (372, 1044), (340, 1030)], INK, 1.6))
    kb.add(poly([(372, 1024), (500, 944), (500, 964), (372, 1044)], INK, 1.6))
    for k in range(4):
        kb.add(line(390 + k * 25, 1022 - k * 16, 440 + k * 25, 992 - k * 16, INK3, 0.8))
    rb = g.sub("Besi_Tetulang")
    ends = []
    for r in range(6):
        for c in range(7 - (r % 2)):
            ends.append((228 + c * 11 + (r % 2) * 5.5, 975 + r * 10 - c * 1))
    for (ex, ey) in sorted(ends, key=lambda p: -p[1]):
        rb.add(line(ex, ey, ex + 245, ey - 120, INK, 6.0))
        rb.add(line(ex, ey, ex + 245, ey - 120, "#fff", 3.4))
    for (ex, ey) in ends:
        rb.add(circ(ex, ey, 4.6, INK, 1.2))
    for t in (0.3, 0.72):
        cx = 258 + 245 * t; cy = 1000 - 120 * t
        rb.add(ell(cx, cy, 9, 36, INK, 2.4, "none", rot=-26))
    return g

def right_materials():
    g = G("17_Bahan_Kanan")
    cr = g.sub("Peti_Kayu")
    cr.add(poly([(1105, 832), (1150, 798), (1398, 798), (1360, 832)], INK, 1.8))
    cr.add(rect(1105, 832, 255, 128, INK, 1.8))
    cr.add(poly([(1360, 832), (1398, 798), (1398, 925), (1360, 960)], INK, 1.8))
    for k in range(1, 7):
        cr.add(line(1105, 832 + k * 18.3, 1360, 832 + k * 18.3, INK2, 1.0))
    for k in range(1, 6):
        cr.add(line(1360, 832 + k * 21, 1398, 798 + k * 21, INK2, 1.0))
    for sx in (1150, 1310):
        cr.add(rect(sx, 832, 12, 128, INK, 1.4, "#eef0f6"))
        cr.add(poly([(sx, 832), (sx + 45, 798), (sx + 57, 798), (sx + 12, 832)], INK, 1.4, "#eef0f6"))
    pl = g.sub("Palet_Guni_Simen")
    pl.add(poly([(945, 948), (970, 930), (1190, 930), (1165, 948)], INK, 1.6))
    pl.add(rect(945, 948, 220, 20, INK, 1.6))
    for x in (952, 1050, 1150):
        pl.add(rect(x, 953, 10, 15, INK2, 1.0))
    bags = g.sub("Guni_Simen_Kanan")
    for row in range(5):
        n = 4 if row < 3 else 3
        for i in range(n):
            cement_bag(bags, 968 + i * 50 + row * 6 + (12 if row >= 3 else 0), 912 - row * 21, 50, 24)
    wb = g.sub("Kereta_Sorong")
    wb.add(pline([(1250, 950), (1404, 900), (1428, 886)], INK, 3.2))
    wb.add(pline([(1258, 962), (1410, 912), (1432, 900)], INK, 3.2))
    wb.add(path("M1216,930 L1356,892 Q1366,925 1340,960 L1262,980 Q1226,965 1216,930 Z", INK, 2.0))
    wb.add(path("M1226,932 L1350,899", INK2, 1.0, "none"))
    wb.add(circ(1252, 990, 24, INK, 2.2))
    wb.add(circ(1252, 990, 6, INK, 1.4))
    wb.add(line(1252, 990, 1290, 972, INK, 2.0))
    wb.add(line(1320, 966, 1330, 1010, INK, 2.2))
    bu = g.sub("Baldi")
    bu.add(path("M1366,972 L1374,1030 Q1392,1036 1410,1030 L1418,972 Z", INK, 1.8))
    bu.add(ell(1392, 972, 26, 7, INK, 1.8))
    bu.add(path("M1368,976 Q1392,950 1416,976", INK, 1.2, "none"))
    sd = g.sub("Pasir_Kanan")
    sd.add(path("M1080,1040 C1120,1020 1150,990 1175,975 C1190,968 1205,975 1218,985 C1236,1000 1255,1025 1275,1040 Z", INK, 1.6))
    for _ in range(220):
        x = rnd.uniform(1090, 1265); top = 1040 - max(0, 62 - abs(x - 1180) * 0.65)
        sd.add(f'<circle cx="{f(x)}" cy="{f(rnd.uniform(top + 3, 1038))}" r="0.9" fill="{INK2}"/>')
    return g

# ---------------------------------------------------------------- logo
def logo():
    g = G("18_Logo_BLE")
    style = f'font-family="Bodoni 72, Didot, Times New Roman, serif" fill="none" stroke="{LOGO}" stroke-width="1.6"'
    g.add(f'<text id="Huruf_B" data-name="Huruf_B" x="652" y="250" font-size="128" {style}>B</text>')
    g.add(f'<text id="Huruf_L" data-name="Huruf_L" x="690" y="288" font-size="128" {style}>L</text>')
    g.add(f'<text id="Huruf_E" data-name="Huruf_E" x="722" y="306" font-size="112" {style}>E</text>')
    return g

def reference(img_path):
    g = G("00_Rujukan_Gambar_Asal")
    if img_path and os.path.exists(img_path):
        from PIL import Image
        im = Image.open(img_path).convert("RGB").resize((W, H))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=80)
        b64 = base64.b64encode(buf.getvalue()).decode()
        g.add(f'<image x="0" y="0" width="{W}" height="{H}" opacity="0.5" href="data:image/jpeg;base64,{b64}"/>')
    return g

def build(img_path=None, with_ref=True):
    layers = [background(), mountains(), trees(), kampung_left(), kampung_right(), ground(),
              main_house(), roof_truss(), scaffolding(), sand_piles(), workers(), excavator(), mixer_truck(),
              middle_materials(), blocks_left(), rebar_timber(), right_materials(), logo()]
    if with_ref:
        layers.insert(0, reference(img_path))
    body = "\n".join(l.render() for l in layers)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n<title>BLE Tapak Binaan - berlapis</title>\n{body}\n</svg>\n')

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    img = sys.argv[1] if len(sys.argv) > 1 else None
    open(os.path.join(here, "ble-tapak-binaan-layers.svg"), "w").write(build(img, with_ref=True))
    print("ok")
