"""Muka depan 9 posting dari gambar team user (assets/team-grid-asal.webp).
Gambar asal dibelah 3x3 (buang garis putih), dicantum semula jadi mural 3038x4050,
belon cakap lama ditutup dengan belon baharu berisi tajuk dari sheet.
Output: team-mural.png (latar bersih) + team-covers.html (mural + belon)."""
from PIL import Image
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "assets/team-grid-asal.webp"

# kedudukan sel dalam gambar asal (tanpa garis putih)
XS = [(4, 358), (365, 721), (727, 1083)]
YS = [(3, 480), (486, 962), (969, 1445)]
TW = [1013, 1012, 1013]          # lebar jubin dalam mural (jumlah 3038)
TX = [0, 1013, 2025]
TH = 1350


def to_mural(x, y):
    c = 0 if x < 361 else (1 if x < 724 else 2)
    r = 0 if y < 483 else (1 if y < 966 else 2)
    sx = TW[c] / (XS[c][1] - XS[c][0])
    sy = TH / (YS[r][1] - YS[r][0])
    return TX[c] + (x - XS[c][0]) * sx, r * TH + (y - YS[r][0]) * sy, sx, sy


def patch_badge(im):
    """Tutup lencana '6 bulan' (tengah bawah) dengan rumput."""
    import numpy as np
    a = np.asarray(im).astype(float)
    src = a[1190:1350, 613:713]                     # rumput bersih
    def fill(x0, x1, y0, y1):
        for y in range(y0, y1):
            row = src[(y - y0) % 160]
            row = np.concatenate([row, row[::-1]] * 4)  # cermin supaya kurang berulang
            seg = row[(y * 7) % 100:(y * 7) % 100 + (x1 - x0)]
            ref = np.concatenate([a[y, 366:386], a[y, 716:722]])  # cahaya rumput sekeliling
            a[y, x0:x1] = seg * (ref.mean(0) / seg.mean(0))
    fill(388, 716, 990, 1150)
    fill(548, 716, 1150, 1188)
    out = Image.fromarray(a.clip(0, 255).astype("uint8"))
    from PIL import ImageFilter, ImageDraw
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    d.rectangle((392, 994, 712, 1146), fill=255)
    d.rectangle((552, 1146, 712, 1184), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(4))
    return Image.composite(out, im, m)


def build_mural():
    im = patch_badge(Image.open(SRC).convert("RGB"))
    out = Image.new("RGB", (3038, 4050))
    for r, (y0, y1) in enumerate(YS):
        for c, (x0, x1) in enumerate(XS):
            cell = im.crop((x0, y0, x1, y1)).resize((TW[c], TH), Image.LANCZOS)
            out.paste(cell, (TX[c], r * TH))
    out.save(HERE / "team-mural.png")


# k: (tajuk dengan [sorotan], cx, cy, rx, ry, hujung ekor (x,y)) — koordinat gambar asal
BUBBLES = {
    9: ("Kenapa Tangki Septik Perlu Ada [Ruang Akses?]", 226, 200, 122, 80, (186, 300)),
    8: ("Nak Pasang Solar Panel Kemudian? [Apa Kena Bincang Sekarang?]", 512, 176, 116, 78, (486, 272)),
    7: ("Drawing Versi Lama Dengan Versi Baharu, [Team Guna Yang Mana?]", 836, 216, 104, 108, (930, 300)),
    6: ("Dapur Nak Pasang Cooker Hood? [Asap Tu Keluar Ke Mana?]", 164, 630, 100, 90, (140, 735)),
    4: ("Tangki Air Nak Letak Dekat Mana Supaya [Mudah Maintenance?]", 934, 628, 100, 88, (905, 742)),
    3: ("Nak Pasang Gate? Jangan Lupa [Ruang Buka & Laluan Kereta!]", 229, 1090, 124, 88, (165, 1185)),
    2: ("Owner Nak [Tukar Kedudukan Pintu] Masa Rumah Tengah Bina?", 552, 1082, 163, 100, (515, 1195)),
    1: ("Outdoor Unit Aircond Nak Letak Mana Supaya [Senang Servis?]", 855, 1090, 122, 88, (915, 1182)),
}
# posting 5 (tengah): label putih di bawah rumah
CENTER = ("Apa Fungsi [Tanda Aras (Benchmark)] Dekat Tapak Rumah?", 378, 852, 708, 956)


def hl(t):
    return t.replace("[", '<span class="hl">').replace("]", "</span>")


def build_html():
    parts = []
    for k, (txt, cx, cy, rx, ry, tip) in BUBBLES.items():
        X, Y, sx, sy = to_mural(cx, cy)
        RX, RY = rx * sx, ry * sy
        TX_, TY_, _, _ = to_mural(*tip)
        # ekor: segitiga dari dua titik di tepi elips ke hujung
        import math
        ang = math.atan2((TY_ - Y) / RY, (TX_ - X) / RX)
        d = 0.32
        p1 = (X + RX * 0.93 * math.cos(ang - d), Y + RY * 0.93 * math.sin(ang - d))
        p2 = (X + RX * 0.93 * math.cos(ang + d), Y + RY * 0.93 * math.sin(ang + d))
        tail = f"M{p1[0]:.0f},{p1[1]:.0f} Q{(p1[0]+TX_)/2:.0f},{(p1[1]+TY_)/2:.0f} {TX_:.0f},{TY_:.0f} Q{(p2[0]+TX_)/2:.0f},{(p2[1]+TY_)/2:.0f} {p2[0]:.0f},{p2[1]:.0f} Z"
        parts.append(f'''<svg class="b" width="3038" height="4050"><g>
<path d="{tail}" class="st"/><ellipse cx="{X:.0f}" cy="{Y:.0f}" rx="{RX:.0f}" ry="{RY:.0f}" class="st"/>
<path d="{tail}" class="fi"/><ellipse cx="{X:.0f}" cy="{Y:.0f}" rx="{RX:.0f}" ry="{RY:.0f}" class="fi"/></g></svg>
<div class="t fit" style="left:{X-RX*0.79:.0f}px;top:{Y-RY*0.72:.0f}px;width:{RX*1.58:.0f}px;height:{RY*1.44:.0f}px"><p>{hl(txt)}</p></div>''')
    txt, x0, y0, x1, y1 = CENTER
    X0, Y0, _, _ = to_mural(x0, y0)
    X1, Y1, _, _ = to_mural(x1, y1)
    parts.append(f'''<div class="card" style="left:{X0:.0f}px;top:{Y0:.0f}px;width:{X1-X0:.0f}px;height:{Y1-Y0:.0f}px"></div>
<div class="t fit" style="left:{X0+40:.0f}px;top:{Y0+20:.0f}px;width:{X1-X0-80:.0f}px;height:{Y1-Y0-40:.0f}px"><p>{hl(txt)}</p></div>''')

    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Kalam;src:url(../fonts/Kalam-700.woff2);font-weight:700}}
html,body{{margin:0;padding:0}}
#m{{position:relative;width:3038px;height:4050px;background:url(team-mural.png)}}
.b{{position:absolute;left:0;top:0;overflow:visible}}
.st{{fill:#fff;stroke:#16285E;stroke-width:9;stroke-linejoin:round}}
.fi{{fill:#fff}}
.card{{position:absolute;background:#fff;border:9px solid #16285E;border-radius:44px;box-sizing:border-box;
box-shadow:0 10px 0 #FFC72C}}
.t{{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center}}
.t p{{margin:0;font-family:Kalam;font-weight:700;color:#16285E;line-height:1.08;transform:rotate(-4deg)}}
.hl{{background:linear-gradient(transparent 18%,#FFC72C 18%,#FFC72C 88%,transparent 88%);padding:0 .12em;
-webkit-box-decoration-break:clone;box-decoration-break:clone}}
</style></head><body><div id="m">{''.join(parts)}</div>
<script>
document.fonts.ready.then(()=>{{for(const d of document.querySelectorAll('.fit')){{const p=d.firstChild;let s=110;
p.style.fontSize=s+'px';while((p.scrollHeight>d.clientHeight||p.scrollWidth>d.clientWidth)&&s>30){{s-=2;p.style.fontSize=s+'px'}}}}
document.body.dataset.ok=1}});
</script></body></html>'''
    (HERE / "team-covers.html").write_text(html)


if __name__ == "__main__":
    build_mural()
    build_html()
