"""Infografik pelan lantai JALAN KEBUN 19 untuk ruang kosong 10:30:03-10:53:24
dalam "HT YT JALAN KEBUN 19.mp4" (711 frame @30fps, 1920x1080).

Gaya ikut contoh CTH (infografik Bukit Kuching 8): latar navy + grid, pelan
dinding putih, pill dimensi kuning, kad maklumat di kanan.

Guna:
  python3 jalan_kebun_19.py <video_sumber.mp4> <output.mp4> [--fonts DIR] [--preview t1,t2,...]
Perlu: ffmpeg, numpy, pillow, fon Poppins (p500/p600/p700/p800/p900.ttf) dalam --fonts.
"""
import argparse, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--fonts', default=os.path.join(os.path.dirname(__file__), 'fonts'))
ap.add_argument('--preview', default=None)
A = ap.parse_args()

W, H, FPS = 1920, 1080, 30
F0, NF = 18903, 711            # frame pertama skrin hitam, bilangan frame
T0 = F0 / FPS                  # 630.1s
SS = 2                         # supersample utk lukisan pelan

# ---------- warna ----------
NAVY0 = (8, 19, 50); NAVY1 = (16, 32, 80)
ROOM = (44, 58, 96); ROOM2 = (38, 50, 86)
WALL = (255, 255, 255); WIN = (120, 196, 240)
YEL = (255, 199, 44); YELD = (176, 152, 78)
BLUE = (62, 143, 189); CARD = (15, 29, 77); CARDB = (44, 78, 214)
TXT = (235, 240, 255); NAVYTXT = (14, 26, 66); GREY = (150, 162, 190)

def font(w, s): return ImageFont.truetype(os.path.join(A.fonts, f'p{w}.ttf'), s)

# ---------- easing ----------
def cl(x, a=0., b=1.): return max(a, min(b, x))
def prog(t, a, d): return cl((t - a) / d)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return 3 * x * x - 2 * x * x * x
def back(x, s=1.7):
    x = cl(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

# ---------- data pelan (kaki) ----------
S = 20                                   # px per kaki
GF_O = (300, 150); FF_O = (300, 625)     # asal (kiri-atas) setiap pelan
GF = dict(
    outline=[(0, 0), (33, 0), (33, 13), (30, 13), (30, 20), (0, 20)],
    rooms=[  # (label, x, y, w, h, jenis)
        ('DAPUR', 0, 0, 14, 6, 'r'), ('BILIK\nAIR 3', 0, 6, 4.5, 4, 'b'),
        ('', 4.5, 6, 5.5, 4, 'r2'), ('BILIK\nTETAMU', 0, 10, 10, 10, 'r'),
        ('STOR', 10, 8.5, 4, 5, 'r2'), ('', 10, 13.5, 8, 6.5, 'st'), ('', 14, 8.5, 4, 5, 'st'),
        ('RUANG MAKAN', 14, 0, 12, 10, 'r'), ('RUANG TAMU', 18, 10, 12, 10, 'r'),
        ('TERES', 26, 0, 7, 13, 'r2')],
    walls=[((14, 0), (14, 6)), ((26, 0), (26, 10)), ((0, 6), (4.5, 6)), ((4.5, 6), (4.5, 10)),
           ((0, 10), (10, 10)), ((10, 10), (10, 20)), ((10, 8.5), (18, 8.5)), ((18, 8.5), (18, 20))],
    windows=[((3, 0), (5.5, 0)), ((18, 0), (22, 0)), ((3, 20), (7, 20)), ((19, 20), (21, 20)),
             ((26.5, 20), (28.5, 20)), ((0, 7.2), (0, 8.8))],
    doors=[((26, 10.4), 2.4, 'v', 1), ((6.2, 10), 2.4, 'h', -1)],
    labels={'TANGGA': (16, 16.5)})
FF = dict(
    outline=[(0, 0), (30, 0), (30, 9.5), (27, 9.5), (27, 20), (7, 20), (7, 8.5), (0, 8.5)],
    rooms=[
        ('BILIK 3', 0, 0, 11, 8.5, 'r'), ('BILIK\nAIR 1', 11, 0, 4, 5.5, 'b'),
        ('BILIK UTAMA', 15, 0, 12, 9.5, 'r'), ('BALKONI', 27, 0, 3, 9.5, 'r2'),
        ('', 11, 5.5, 8, 7.5, 'r2'), ('', 11, 13, 4, 7, 'r2'), ('', 7, 8.5, 4, 11.5, 'st'),
        ('BILIK\nAIR 2', 15, 13, 4, 7, 'b'), ('BILIK 2', 19, 9.5, 8, 10.5, 'r')],
    walls=[((11, 0), (11, 8.5)), ((15, 0), (15, 5.5)), ((11, 5.5), (15, 5.5)), ((27, 0), (27, 9.5)),
           ((17, 9.5), (27, 9.5)), ((15, 13), (19, 13)), ((15, 13), (15, 20)), ((19, 9.5), (19, 20)),
           ((11, 8.5), (11, 20))],
    windows=[((3, 0), (6, 0)), ((12.5, 0), (13.5, 0)), ((27, 1.5), (27, 7.5)), ((27, 12), (27, 15)),
             ((16, 20), (17, 20))],
    doors=[((19, 10), 2.3, 'v', 1), ((11, 6), 2.3, 'v', -1)],
    labels={})

def P(o, x, y, ss=1): return ((o[0] + x * S) * ss, (o[1] + y * S) * ss)

def draw_plan(d, o, rooms_fill=True):
    """Lukis pelan (RGBA penuh skrin, supersample)."""
    im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    poly = [P(o, x, y, SS) for x, y in d['outline']]
    dr.polygon(poly, fill=ROOM2 + (255,))
    for lab, x, y, w, h, k in d['rooms']:
        a = P(o, x, y, SS); b = P(o, x + w, y + h, SS)
        col = {'r': ROOM, 'r2': ROOM2, 'b': (52, 92, 140), 'st': ROOM2}[k]
        dr.rectangle([a, b], fill=col + (255,))
        if k == 'st':   # garis anak tangga
            n = int(max(w, h) / 1.1)
            for i in range(1, n):
                if h >= w:
                    yy = a[1] + (b[1] - a[1]) * i / n; dr.line([(a[0], yy), (b[0], yy)], fill=(90, 104, 150, 255), width=2 * SS)
                else:
                    xx = a[0] + (b[0] - a[0]) * i / n; dr.line([(xx, a[1]), (xx, b[1])], fill=(90, 104, 150, 255), width=2 * SS)
    for p, q in d['walls']:
        dr.line([P(o, *p, SS), P(o, *q, SS)], fill=WALL + (255,), width=6 * SS)
    dr.line(poly + [poly[0]], fill=WALL + (255,), width=11 * SS, joint='curve')
    for p, q in d['windows']:
        dr.line([P(o, *p, SS), P(o, *q, SS)], fill=WIN + (255,), width=7 * SS)
    for (x, y), r, ori, sgn in d['doors']:
        c = P(o, x, y, SS); R = r * S * SS
        if ori == 'v':
            dr.arc([c[0] - R, c[1] - 0, c[0] + R, c[1] + 2 * R], 270 if sgn > 0 else 180, 360 if sgn > 0 else 270, fill=WALL + (230,), width=2 * SS)
        else:
            dr.arc([c[0], c[1] - R, c[0] + 2 * R, c[1] + R], 90, 180, fill=WALL + (230,), width=2 * SS)
    return im.resize((W, H), Image.LANCZOS)

def draw_labels(d, o):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    f = font(700, 17); fs = font(700, 14)
    for lab, x, y, w, h, k in d['rooms']:
        if not lab: continue
        c = P(o, x + w / 2, y + h / 2)
        ff = fs if w < 5 else f
        dr.multiline_text(c, lab, font=ff, fill=TXT + (235,), anchor='mm', align='center', spacing=2)
    for lab, (x, y) in d['labels'].items():
        dr.text(P(o, x, y), lab, font=fs, fill=GREY + (220,), anchor='mm')
    return im

# ---------- latar ----------
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.42) / W) ** 2 + ((yy - H * 0.5) / H) ** 2)
    k = np.clip(r / 0.75, 0, 1)[..., None]
    img = (np.array(NAVY1, np.float32) * (1 - k) + np.array(NAVY0, np.float32) * k)
    g = ((xx % 48) < 1.2) | ((yy % 48) < 1.2)
    img[g] = img[g] * 0.85 + np.array([40, 70, 140], np.float32) * 0.15
    return Image.fromarray(img.astype(np.uint8)).convert('RGBA')

BG = make_bg()
GF_IMG, FF_IMG = draw_plan(GF, GF_O), draw_plan(FF, FF_O)
GF_LAB, FF_LAB = draw_labels(GF, GF_O), draw_labels(FF, FF_O)

def bbox_of(o, d):
    xs = [x for x, _ in d['outline']]; ys = [y for _, y in d['outline']]
    return P(o, min(xs), min(ys)), P(o, max(xs), max(ys))

GF_BB, FF_BB = bbox_of(GF_O, GF), bbox_of(FF_O, FF)

# ---------- kaki lima & longkang (lapisan) ----------
def ring(d, o, off_in, off_out, col):
    """Jalur di luar dinding (off dalam kaki) -> RGBA."""
    m_out = Image.new('L', (W * SS, H * SS), 0); m_in = Image.new('L', (W * SS, H * SS), 0)
    def poly_off(off):
        xs = [x for x, _ in d['outline']]; ys = [y for _, y in d['outline']]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        # offset ortogon ringkas (bentuk semua sudut tegak)
        pts = d['outline']; n = len(pts); res = []
        for i in range(n):
            px, py = pts[i - 1]; x, y = pts[i]; nx, ny = pts[(i + 1) % n]
            e1 = (x - px, y - py); e2 = (nx - x, ny - y)
            def nrm(e):
                l = math.hypot(*e); return (e[1] / l, -e[0] / l)   # normal luar (ikut arah jam)
            n1, n2 = nrm(e1), nrm(e2)
            res.append((x + (n1[0] + n2[0]) * off if n1 != n2 else x + n1[0] * off,
                        y + (n1[1] + n2[1]) * off if n1 != n2 else y + n1[1] * off))
        return res
    ImageDraw.Draw(m_out).polygon([P(o, x, y, SS) for x, y in poly_off(off_out)], fill=255)
    ImageDraw.Draw(m_in).polygon([P(o, x, y, SS) for x, y in poly_off(off_in)], fill=255)
    m = np.clip(np.array(m_out, np.int16) - np.array(m_in, np.int16), 0, 255).astype(np.uint8)
    m = Image.fromarray(m).resize((W, H), Image.LANCZOS)
    im = Image.new('RGBA', (W, H), col + (0,)); im.putalpha(m); return im

KAKI5 = ring(GF, GF_O, 0.25, 2.25, (205, 210, 222))      # kaki lima 2'
LONGK = ring(GF, GF_O, 2.25, 3.25, (62, 143, 189))       # longkang + bibir 1'
# corak kaki lima (garis jubin)
def hatch(im, step=14, col=(170, 178, 196)):
    a = np.array(im); al = a[..., 3] > 0
    yy, xx = np.mgrid[0:H, 0:W]; g = ((xx + yy) % step) < 2
    a[al & g, :3] = col; return Image.fromarray(a)
KAKI5 = hatch(KAKI5)

def sweep_mask(frac, bb, direction='cw'):
    """Topeng sapuan sudut mengelilingi pusat bb (0..1)."""
    (x0, y0), (x1, y1) = bb; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    yy, xx = np.mgrid[0:H, 0:W]
    ang = (np.degrees(np.arctan2(yy - cy, xx - cx)) + 90) % 360 / 360
    return Image.fromarray(((ang <= frac) * 255).astype(np.uint8))

# ---------- komponen UI ----------
def pill(text, f, fg, bg, pad=(22, 8)):
    tw = f.getbbox(text); w = tw[2] - tw[0] + pad[0] * 2; h = f.size + pad[1] * 2 + 4
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=h * SS // 2, fill=bg + (255,))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2 + 1), text, font=f, fill=fg, anchor='mm'); return im

def card(w, h, label, accent=YEL, border=CARDB):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([2 * SS, 2 * SS, (w - 2) * SS, (h - 2) * SS], radius=26 * SS, fill=CARD + (240,), outline=border + (255,), width=3 * SS)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 20, 29, 44], radius=2, fill=accent)
    d.text((40, 32), label, font=font(600, 19), fill=TXT, anchor='lm'); return im

def text_sprite(text, f, fill, stroke=0, sc=None):
    bb = f.getbbox(text, stroke_width=stroke)
    im = Image.new('RGBA', (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc)
    return im

def paste_scaled(dst, spr, center, scale=1.0, alpha=1.0, anchor='mm'):
    if alpha <= 0.003 or scale <= 0.01: return
    s = spr
    if abs(scale - 1) > 0.01:
        s = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        s = s.copy(); a = np.array(s.getchannel('A'), np.float32) * alpha; s.putalpha(Image.fromarray(a.astype(np.uint8)))
    x, y = center
    if anchor == 'mm': x -= s.width / 2; y -= s.height / 2
    elif anchor == 'lm': y -= s.height / 2
    elif anchor == 'lt': pass
    dst.alpha_composite(s, (int(round(x)), int(round(y))))

def fade(im, a):
    if a >= 0.999: return im
    im = im.copy(); al = np.array(im.getchannel('A'), np.float32) * a; im.putalpha(Image.fromarray(al.astype(np.uint8))); return im

def wipe(im, frac, bb, vertical=False):
    if frac >= 0.999: return im
    (x0, y0), (x1, y1) = bb; m = np.zeros((H, W), np.uint8)
    if vertical: m[:, :] = 0; m[:int(y0 - 30 + (y1 - y0 + 60) * frac), :] = 255
    else:
        cut = int(x0 - 30 + (x1 - x0 + 60) * frac); m[:, :max(0, cut)] = 255
        soft = 40; xs = np.arange(W)
        ramp = np.clip((cut - xs) / soft, 0, 1); m = (ramp[None, :] * 255).astype(np.uint8).repeat(H, 0)
    out = im.copy(); a = np.minimum(np.array(im.getchannel('A')), m); out.putalpha(Image.fromarray(a)); return out

def dim_bar_h(dst, x0, x1, y, label, p):
    """Bar dimensi mendatar dengan pill tengah, p=0..1"""
    if p <= 0: return
    d = ImageDraw.Draw(dst); cx = (x0 + x1) / 2; half = (x1 - x0) / 2 * eo(p)
    d.line([(cx - half, y), (cx + half, y)], fill=YEL, width=4)
    if p > 0.95:
        for xe, s in ((x0, 1), (x1, -1)):
            d.line([(xe, y - 12), (xe, y + 12)], fill=YEL, width=4)
            d.line([(xe, y), (xe + 16 * s, y - 9)], fill=YEL, width=4); d.line([(xe, y), (xe + 16 * s, y + 9)], fill=YEL, width=4)
    paste_scaled(dst, pill(label, font(800, 30), NAVYTXT, YEL), (cx, y), back(prog(p, 0.3, 0.7)))

def dim_bar_v(dst, x, y0, y1, label, p):
    if p <= 0: return
    d = ImageDraw.Draw(dst); cy = (y0 + y1) / 2; half = (y1 - y0) / 2 * eo(p)
    d.line([(x, cy - half), (x, cy + half)], fill=YEL, width=4)
    if p > 0.95:
        for ye, s in ((y0, 1), (y1, -1)):
            d.line([(x - 12, ye), (x + 12, ye)], fill=YEL, width=4)
            d.line([(x, ye), (x - 9, ye + 16 * s)], fill=YEL, width=4); d.line([(x, ye), (x + 9, ye + 16 * s)], fill=YEL, width=4)
    pl = pill(label, font(800, 30), NAVYTXT, YEL).rotate(90, expand=True, resample=Image.BICUBIC)
    paste_scaled(dst, pl, (x, cy), back(prog(p, 0.3, 0.7)))

def tap_icon(r=26):
    im = Image.new('RGBA', (r * 2 * SS, r * 2 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = r * SS
    d.ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=(90, 175, 230, 255), outline=(255, 255, 255, 255), width=3 * SS)
    # kepala paip ringkas
    d.rounded_rectangle([R * 0.55, R * 0.55, R * 1.45, R * 0.85], radius=R * 0.12, fill=(255, 255, 255, 255))
    d.rectangle([R * 0.9, R * 0.35, R * 1.1, R * 0.6], fill=(255, 255, 255, 255))
    d.rounded_rectangle([R * 1.2, R * 0.6, R * 1.45, R * 1.15], radius=R * 0.1, fill=(255, 255, 255, 255))
    # titisan air
    d.ellipse([R * 1.2, R * 1.32, R * 1.46, R * 1.6], fill=(255, 255, 255, 255))
    d.polygon([(R * 1.33, R * 1.18), (R * 1.21, R * 1.42), (R * 1.45, R * 1.42)], fill=(255, 255, 255, 255))
    return im.resize((r * 2, r * 2), Image.LANCZOS)

TAP = tap_icon()

# ---------- teks statik ----------
CX0, CW = 1225, 520                       # panel kad
HEAD_Y = 242
C1 = (268, 165); C2 = (447, 140); C3 = (601, 200); C4 = (815, 165)   # (y, h)
CARD1 = card(CW, C1[1], 'UKURAN RUMAH'); CARD2 = card(CW, C2[1], 'KELUASAN')
CARD3 = card(CW, C3[1], 'FREE GIFT', accent=(120, 220, 140)); CARD4 = card(CW, C4[1], 'HARGA BINAAN')
CHIP1 = pill('PELAN LANTAI', font(800, 21), NAVYTXT, YEL, pad=(18, 6))
CHIP2 = text_sprite('JALAN KEBUN 19', font(800, 22), TXT)
FLOOR_GF = pill('TINGKAT BAWAH', font(700, 16), TXT, (44, 78, 214), pad=(14, 5))
FLOOR_FF = pill('TINGKAT ATAS', font(700, 16), TXT, (44, 78, 214), pad=(14, 5))
BIG = font(900, 74); BIG2 = font(900, 76)

def big_num(text, col=YEL, f=BIG): return text_sprite(text, f, col)

# ---------- garis masa (saat relatif segmen; t=0 -> 10:30:03) ----------
def A_(abs_t): return abs_t - T0
TL = dict(
    gf_in=0.0, ff_in=0.45, head=0.25,
    v20=A_(631.10), u20=A_(631.14), h33=A_(631.62), u33=A_(631.70), ucap=A_(632.2),
    area=A_(632.55), area_end=A_(633.70), kps=A_(633.75),
    gift=A_(634.75), k5=A_(636.55), lk=A_(637.20), k5c=A_(639.84), lkc=A_(641.55),
    tap1=A_(644.40), tap2=A_(646.05), tap2n=A_(647.15),
    harga=A_(648.30), rm0=A_(649.62), rm1=A_(651.10), sahaja=A_(651.45), tunai=A_(652.50),
    out=NF / FPS - 0.27)

def frame_at(t):
    im = BG.copy()
    # pelan: wipe masuk; tingkat atas malap ketika babak free gift
    pg = eio(prog(t, TL['gf_in'], 0.9)); pf = eio(prog(t, TL['ff_in'], 0.9))
    gift_on = prog(t, TL['gift'] - 0.2, 0.5); gift_off = prog(t, TL['harga'] - 0.1, 0.6)
    ff_dim = 1 - 0.7 * gift_on * (1 - gift_off)
    # kaki lima / longkang (di bawah pelan)
    pk = eio(prog(t, TL['k5'], 1.0)); pl = eio(prog(t, TL['lk'], 0.9))
    if pl > 0: im.alpha_composite(Image.composite(LONGK, Image.new('RGBA', (W, H), (0, 0, 0, 0)), sweep_mask(pl, GF_BB)))
    if pk > 0: im.alpha_composite(Image.composite(KAKI5, Image.new('RGBA', (W, H), (0, 0, 0, 0)), sweep_mask(pk, GF_BB)))
    im.alpha_composite(wipe(GF_IMG, pg, GF_BB))
    im.alpha_composite(fade(wipe(FF_IMG, pf, FF_BB), ff_dim))
    im.alpha_composite(fade(GF_LAB, prog(t, 0.6, 0.5)))
    im.alpha_composite(fade(FF_LAB, prog(t, 1.0, 0.5) * ff_dim))
    paste_scaled(im, FLOOR_GF, (GF_BB[1][0] + 84, GF_BB[0][1] + 4), back(prog(t, 0.7, 0.35)), anchor='lt')
    paste_scaled(im, FLOOR_FF, (GF_BB[1][0] + 84, FF_BB[0][1] + 4), back(prog(t, 1.1, 0.35)), alpha=ff_dim, anchor='lt')

    # sapuan keluasan (kuning) atas kedua-dua pelan
    pa = prog(t, TL['area'], TL['area_end'] - TL['area']); pa_out = prog(t, TL['gift'] - 0.5, 0.5)
    if pa > 0 and pa_out < 1:
        for img, bb, dimk in ((GF_IMG, GF_BB, 1), (FF_IMG, FF_BB, ff_dim)):
            (x0, y0), (x1, y1) = bb
            ov = Image.new('RGBA', (W, H), YELD + (0,)); m = np.array(img.getchannel('A'), np.float32)
            cut = x0 + (x1 - x0) * eio(pa); xs = np.arange(W)[None, :]
            m = m * np.clip((cut - xs) / 30, 0, 1) * 0.55 * (1 - pa_out) * dimk
            ov.putalpha(Image.fromarray(m.astype(np.uint8))); im.alpha_composite(ov)
        im.alpha_composite(fade(GF_LAB, 0.9 * (1 - pa_out))); im.alpha_composite(fade(FF_LAB, 0.9 * (1 - pa_out) * ff_dim))

    # bar dimensi (hilang semasa babak kaki lima)
    dim_a = 1 - prog(t, TL['gift'] - 0.3, 0.4)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    (gx0, gy0), (gx1, gy1) = GF_BB
    dim_bar_v(lay, gx0 - 56, gy0, gy1, '20 KAKI', prog(t, TL['v20'], 0.55))
    dim_bar_h(lay, gx0, gx1, gy0 - 52, '33 KAKI', prog(t, TL['h33'], 0.55))
    im.alpha_composite(fade(lay, cl(dim_a)))

    # callout kaki lima / longkang
    if t > TL['k5c'] - 0.1:
        a = 1 - prog(t, TL['harga'] - 0.1, 0.5)
        paste_scaled(im, pill("KAKI LIMA 2'", font(800, 22), NAVYTXT, (225, 230, 240)), ((gx0 + gx1) / 2 - 140, gy1 + 22), back(prog(t, TL['k5c'], 0.35)), a)
    if t > TL['lkc'] - 0.1:
        a = 1 - prog(t, TL['harga'] - 0.1, 0.5)
        paste_scaled(im, pill("LONGKANG 1'", font(800, 22), (255, 255, 255), BLUE), ((gx0 + gx1) / 2 + 140, gy1 + 22), back(prog(t, TL['lkc'], 0.35)), a)
    # paip luar: depan (teres, kanan) & belakang (dapur, kiri)
    for key, pos in (('tap1', (gx1 + 36, gy0 + 4 * S)), ('tap2', (gx0 - 36, gy0 + 2.5 * S))):
        if t > TL[key] - 0.1:
            a = 1 - prog(t, TL['harga'] - 0.1, 0.5); p = prog(t, TL[key], 0.4)
            ph = (t - TL[key]) % 1.2 / 1.2       # denyut
            if a > 0 and p > 0.6:
                d = ImageDraw.Draw(im); rr = 26 + 26 * ph
                d.ellipse([pos[0] - rr, pos[1] - rr, pos[0] + rr, pos[1] + rr], outline=(120, 200, 245, int(200 * (1 - ph) * a)), width=3)
            paste_scaled(im, TAP, pos, back(p), a)
            lab = 'DEPAN' if key == 'tap1' else 'BELAKANG'
            paste_scaled(im, text_sprite(lab, font(700, 15), TXT, 3, NAVY0), (pos[0], pos[1] + 42), 1, a * prog(t, TL[key] + 0.2, 0.3))

    # ---------- panel kanan ----------
    ph = eo(prog(t, TL['head'], 0.5))
    paste_scaled(im, CHIP1, (CX0 + 18 - 30 * (1 - ph), HEAD_Y), 1, ph, anchor='lm')
    paste_scaled(im, CHIP2, (CX0 + 18 + CHIP1.width + 12 - 30 * (1 - ph), HEAD_Y), 1, ph, anchor='lm')

    def show_card(spr, y, t0):
        p = eo(prog(t, t0, 0.45))
        if p > 0: paste_scaled(im, spr, (CX0 + 40 * (1 - p), y), 1, p, anchor='lt')
        return p
    # kad 1: ukuran
    if show_card(CARD1, C1[0], TL['u20'] - 0.15) > 0:
        y = C1[0] + 94
        paste_scaled(im, big_num("20'"), (CX0 + 34, y), back(prog(t, TL['u20'], 0.35)), anchor='lm')
        paste_scaled(im, big_num('×', (255, 255, 255), font(800, 56)), (CX0 + 222, y + 2), back(prog(t, TL['u33'] - 0.12, 0.3)))
        paste_scaled(im, big_num("33'"), (CX0 + 270, y), back(prog(t, TL['u33'], 0.35)), anchor='lm')
        paste_scaled(im, text_sprite('lebar × panjang (kaki)', font(500, 19), TXT), (CX0 + 36, C1[0] + 140), 1, prog(t, TL['ucap'], 0.4), anchor='lm')
    # kad 2: keluasan (kiraan)
    if show_card(CARD2, C2[0], TL['area'] - 0.2) > 0:
        n = int(round(1200 * eo(prog(t, TL['area'], TL['area_end'] - TL['area'])) / 10) * 10)
        y = C2[0] + 90
        paste_scaled(im, big_num(f'{n:,}'), (CX0 + 34, y), 1, anchor='lm')
        paste_scaled(im, text_sprite('kaki persegi', font(700, 26), TXT), (CX0 + 268, y + 6), back(prog(t, TL['kps'], 0.35)), anchor='lm')
    # kad 3: free gift
    if show_card(CARD3, C3[0], TL['gift'] - 0.1) > 0:
        rows = [("Kaki lima 2'", 'k5c', (225, 230, 240)), ("Longkang 1' (termasuk bibir)", 'lkc', BLUE), ('2 paip luar (depan & belakang)', 'tap2n', (90, 175, 230))]
        for i, (txt, key, col) in enumerate(rows):
            p = prog(t, TL[key] - 0.05, 0.35)
            if p <= 0: continue
            y = C3[0] + 80 + i * 50
            d = ImageDraw.Draw(im)
            paste_scaled(im, text_sprite('✓' if False else '•', font(900, 30), col), (CX0 + 46, y), back(p))
            paste_scaled(im, text_sprite(txt, font(700, 25), TXT), (CX0 + 70 + 20 * (1 - eo(p)), y), 1, p, anchor='lm')
        # pratanda awal sebelum baris pertama
        if t < TL['k5c'] - 0.05:
            paste_scaled(im, text_sprite('Kaki lima + longkang', font(700, 25), GREY), (CX0 + 34, C3[0] + 80), 1, prog(t, TL['gift'] + 0.2, 0.4) * (1 - prog(t, TL['k5c'] - 0.3, 0.25)), anchor='lm')
    # kad 4: harga
    if show_card(CARD4, C4[0], TL['harga'] - 0.1) > 0:
        k = eo(prog(t, TL['rm0'], TL['rm1'] - TL['rm0']))
        y = C4[0] + 92
        spr = big_num(f'RM{int(round(223 * k))}K', YEL, BIG2); full = big_num('RM223K', YEL, BIG2)
        paste_scaled(im, spr, (CX0 + 34, y), 1 + 0.06 * math.sin(math.pi * prog(t, TL['rm1'], 0.3)), prog(t, TL['rm0'] - 0.15, 0.2), anchor='lm')
        sp = pill('SAHAJA', font(800, 22), NAVYTXT, YEL, pad=(14, 5))
        paste_scaled(im, sp, (CX0 + CW - 26 - sp.width / 2, y + 4), back(prog(t, TL['sahaja'], 0.35)))
        paste_scaled(im, text_sprite('Bayaran tunai ikut progres binaan', font(500, 19), TXT), (CX0 + 36, C4[0] + 140), 1, prog(t, TL['tunai'], 0.4), anchor='lm')
        # kilauan
        ps = prog(t, TL['sahaja'], 0.9)
        if 0 < ps < 1:
            d = ImageDraw.Draw(im); rng = np.random.default_rng(7)
            for _ in range(14):
                ax, ay = CX0 + rng.uniform(40, 500), C4[0] + rng.uniform(30, 150); ss = (1 - ps) * rng.uniform(4, 10) * math.sin(math.pi * ps)
                d.line([(ax - ss, ay), (ax + ss, ay)], fill=(255, 240, 180, 230), width=2); d.line([(ax, ay - ss), (ax, ay + ss)], fill=(255, 240, 180, 230), width=2)
    # fade keluar
    fo = prog(t, TL['out'], 0.27)
    out = im.convert('RGB')
    if fo > 0: out = Image.blend(out, Image.new('RGB', (W, H), (0, 0, 0)), fo)
    return out

# ---------- SFX ----------
SR = 48000
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def whoosh(dur=0.7, f0=300, f1=2400, g=0.25):
    n = int(dur * SR); x = np.random.default_rng(1).normal(0, 1, n)
    out = np.zeros(n); fc = np.geomspace(f0, f1, n); y = 0
    for i in range(n):           # LPF satu kutub berubah
        a = 1 - math.exp(-2 * math.pi * fc[i] / SR); y += a * (x[i] - y); out[i] = y
    w = np.sin(np.pi * np.arange(n) / n) ** 2
    return out / np.abs(out).max() * w * g
def pop(f=900, dur=0.12, g=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; fr = f * (1 + 0.8 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, 0.03) * g
def tick(g=0.25): return pop(2200, 0.05, g)
def riser(dur=1.2, g=0.18):
    n = int(dur * SR); t = np.arange(n) / SR; fr = np.geomspace(200, 1400, n)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * 0.5 + np.random.default_rng(2).normal(0, 0.3, n)
    return s * (t / dur) ** 2 * g
def ding(f=1320, dur=1.4, g=0.28):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dd) for k, a, dd in ((1, 1, 3), (2.76, .4, 5), (5.4, .2, 8)))
    return s * env(n, 0.003, 10) * g
def drip(g=0.3):
    n = int(0.16 * SR); t = np.arange(n) / SR; fr = 600 + 2200 * t / 0.16
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.004, 0.05) * g
def sparkle(dur=0.9, g=0.12):
    n = int(dur * SR); out = np.zeros(n); rng = np.random.default_rng(3)
    for _ in range(16):
        st = int(rng.uniform(0, dur - 0.15) * SR); f = rng.uniform(2500, 5200); m = int(0.15 * SR); tt = np.arange(m) / SR
        out[st:st + m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 30)
    return out * g
def cash(g=0.3): return ding(1760, 0.9, g * 0.6) + np.concatenate([pop(2600, 0.06, g * 0.5), np.zeros(int(0.84 * SR))])[:int(0.9 * SR)]

def build_sfx(total):
    buf = np.zeros(int(total * SR) + SR)
    def at(t, s):
        i = int(t * SR); buf[i:i + len(s)] += s[:len(buf) - i]
    at(0.0, whoosh(0.8)); at(0.45, whoosh(0.7, 250, 1800, 0.16))
    at(TL['v20'], tick()); at(TL['u20'], pop(800)); at(TL['h33'], tick()); at(TL['u33'], pop(950))
    at(TL['area'] - 0.2, riser(TL['area_end'] - TL['area'] + 0.2)); at(TL['kps'], ding())
    at(TL['gift'], pop(1200, 0.14, 0.3)); at(TL['gift'] + 0.08, sparkle(0.6, 0.08))
    at(TL['k5'], whoosh(1.0, 200, 1200, 0.16)); at(TL['lk'], whoosh(0.9, 400, 3000, 0.12))
    at(TL['k5c'], pop(900)); at(TL['lkc'], pop(1000))
    at(TL['tap1'], drip()); at(TL['tap1'] + 0.18, drip(0.2)); at(TL['tap2'], drip()); at(TL['tap2'] + 0.18, drip(0.2)); at(TL['tap2n'], pop(1100))
    at(TL['harga'], whoosh(0.6, 300, 2000, 0.16)); at(TL['rm0'] - 0.1, riser(TL['rm1'] - TL['rm0'] + 0.1, 0.14))
    at(TL['sahaja'], cash()); at(TL['sahaja'] + 0.05, sparkle()); at(TL['tunai'], pop(700, 0.1, 0.2))
    return buf

# ---------- render ----------
if A.preview:
    for s in A.preview.split(','):
        frame_at(float(s)).save(f'{A.out}_{s}.png')
    sys.exit()

tmp = A.out + '.sfx.wav'
sfx = build_sfx(NF / FPS)
pcm = (np.clip(sfx * 0.7, -1, 1) * 32767).astype(np.int16)
import wave
with wave.open(tmp, 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-ss', f'{T0:.4f}', '-t', f'{NF / FPS:.4f}', '-i', A.src, '-i', tmp,
                        '-filter_complex', '[1:a]aresample=48000,pan=stereo|c0=c0|c1=c1[vo];[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0[fx];[vo][fx]amix=inputs=2:normalize=0:duration=first[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
for i in range(NF):
    enc.stdin.write(frame_at(i / FPS).tobytes())
enc.stdin.close(); enc.wait(); os.remove(tmp)
print('siap', A.out)
