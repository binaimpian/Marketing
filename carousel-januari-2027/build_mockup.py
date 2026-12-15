"""Jana mockup carousel bersambung (tajuk sahaja) daripada tajuk-slide.md.

Guna:  python3 build_mockup.py   ->  mockup.html
"""
import html
import pathlib
import re

HERE = pathlib.Path(__file__).parent
SRC = HERE / "tajuk-slide.md"
OUT = HERE / "mockup.html"

S = 360  # saiz satu slide dalam mockup (px); slide sebenar 1080x1080


def parse():
    text = SRC.read_text(encoding="utf-8")
    items = []
    for sec in re.split(r"\n## (?=\d+\. )", text)[1:]:
        head = sec.split("\n")[0]
        m = re.match(r"(\d+)\. (\S+) \((\w+)\) · (.+) · (\w+)$", head)
        num, date, day, topic, pillar = m.groups()
        slides = []
        for line in sec.split("\n"):
            if re.match(r"\| \d \|", line):
                c = [x.strip() for x in line.strip("|").split("|")]
                slides.append({"title": c[1].strip("*"), "text": c[2], "punch": c[3]})
        items.append(dict(num=int(num), date=date, day=day, topic=topic,
                          pillar=pillar, slides=slides))
    return items


def e(s):
    return html.escape(s, quote=True)


def connector_svg(item):
    """Lapisan grafik yang merentas semua 6 slide (W = 6*S)."""
    W, H = 6 * S, S
    n = item["num"]
    parts = []
    # Gelombang merah utama: bergerak naik turun dan melintasi setiap sempadan slide
    import math
    shift = (n % 3) * S * 0.4
    pts = [(x, H * 0.84 + 16 * math.sin(2 * math.pi * (x + shift) / (S * 1.5))) for x in range(0, W + 1, 10)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    parts.append(f'<path d="{d}" fill="none" stroke="#C8102E" stroke-width="3" opacity=".9"/>')

    # Separuh bulatan merah gelap tepat pada sempadan slide (macam rujukan)
    for k, seam in enumerate([2, 4]):
        cy = -S * 0.55 if k == 0 else H + S * 0.55
        parts.append(f'<circle cx="{seam * S}" cy="{cy}" r="{S * 0.75}" fill="none" stroke="#8B0000" stroke-width="5"/>')

    # Blob merah: atas kiri slide 1, bawah kanan slide 6, dan satu merentas slide 3-4
    parts.append(f'<path d="M0,0 L{S*0.55},0 C{S*0.45},{S*0.12} {S*0.2},{S*0.08} {S*0.12},{S*0.22} C{S*0.06},{S*0.3} 0,{S*0.28} 0,{S*0.3} Z" fill="url(#red)"/>')
    parts.append(f'<path d="M{W},{H} L{W-S*0.6},{H} C{W-S*0.5},{H-S*0.1} {W-S*0.25},{H-S*0.08} {W-S*0.15},{H-S*0.25} C{W-S*0.08},{H-S*0.33} {W},{H-S*0.3} {W},{H-S*0.35} Z" fill="url(#red)"/>')

    # Bar merah menegak merentas sempadan slide 4|5
    parts.append(f'<rect x="{4*S - 14}" y="{S*0.30}" width="28" height="{S*0.42}" fill="url(#redv)"/>')

    # Penyambung khas ikut topik
    if "Footing" in item["topic"]:
        # anak panah beban: dari slide 2 turun melintasi slide 3-5
        parts.append(f'<path d="M{S*1.5},{S*0.12} C{S*2.4},{S*0.15} {S*2.6},{S*0.55} {S*3.5},{S*0.5} S{S*4.4},{S*0.75} {S*4.6},{S*0.9}" '
                     f'fill="none" stroke="#C8102E" stroke-width="16" stroke-linecap="round" marker-end="url(#arrow)" opacity=".85"/>')
    elif "Panggilan" in item["topic"]:
        parts.append(f'<path d="M{S*0.75},{S*0.72} C{S*1.6},{S*0.95} {S*2.4},{S*0.45} {S*3.2},{S*0.68} S{S*4.4},{S*0.55} {S*4.7},{S*0.62}" '
                     f'fill="none" stroke="#C8102E" stroke-width="5" stroke-dasharray="14 10"/>')
        parts.append(f'<text x="{S*0.7}" y="{S*0.76}" font-size="44" text-anchor="middle">📞</text>')
        parts.append(f'<text x="{S*4.78}" y="{S*0.68}" font-size="44" text-anchor="middle">⛑️</text>')

    defs = ('<defs>'
            '<linearGradient id="red" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E3122F"/><stop offset="1" stop-color="#7A0010"/></linearGradient>'
            '<linearGradient id="redv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E3122F"/><stop offset="1" stop-color="#7A0010"/></linearGradient>'
            '<marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3" markerHeight="3" orient="auto">'
            '<path d="M0,0 L10,5 L0,10 Z" fill="#C8102E"/></marker></defs>')
    return f'<svg class="layer" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}{"".join(parts)}</svg>'


def photo_block():
    """Tempat gambar yang terbelah antara slide 1 dan 2 (macam model dalam rujukan)."""
    return (f'<div class="photo" style="left:{S*0.62}px;top:{S*0.18}px;width:{S*0.68}px;height:{S*0.82}px">'
            '<span>GAMBAR PROJEK / STAF BIE<br><small>(terbelah slide 1 → 2)</small></span></div>')


def chess_piece():
    """Gambar objek ke-2 merentas sempadan slide 5|6 (macam bidak catur dalam rujukan)."""
    return (f'<div class="photo obj" style="left:{S*4.80}px;top:{S*0.36}px;width:{S*0.34}px;height:{S*0.62}px">'
            '<span>OBJEK<br><small>(slide 5 → 6)</small></span></div>')


def text_layer(item):
    sl = item["slides"]
    out = []
    # Slide 1: cover
    c = sl[0]
    out.append(f'<div class="cover" style="left:{S*0.07}px">'
               f'<div class="big">{e(c["title"])}</div>'
               f'<div class="label">{e(c["text"])}</div>'
               f'<div class="kicker">{e(c["punch"])}</div></div>')
    # Slide 2-5: tajuk masing-masing, kedudukan atas/bawah berselang
    for i in range(1, 5):
        s = sl[i]
        top = 0.14 if i % 2 else 0.50
        left = i * S + (S * 0.40 if i == 1 else S * 0.14)
        width = S * (0.55 if i == 1 else 0.72)
        out.append(f'<div class="pt" style="left:{left}px;top:{S*top}px;width:{width}px">'
                   f'<div class="no">0{i}</div>'
                   f'<div class="h"><i></i>{e(s["title"])}</div>'
                   f'<div class="p">{e(s["punch"])}</div></div>')
    # Slide 6: penutup
    s = sl[5]
    out.append(f'<div class="end" style="left:{5*S + S*0.30}px;width:{S*0.64}px">'
               f'<div class="h2">{e(s["title"])}</div>'
               f'<div class="cta">{e(s["punch"])}</div>'
               f'<div class="logo">BIE</div></div>')
    # Pil "Swipe"
    for i in range(5):
        out.append(f'<div class="swipe" style="left:{i*S + S*0.74}px">Swipe →</div>')
    return "".join(out)


def strip(item):
    full = connector_svg(item) + photo_block() + chess_piece() + text_layer(item)
    tiles = "".join(
        f'<div class="tile"><div class="world" style="left:{-i*S}px">{full}</div><b class="idx">{i+1}/6</b></div>'
        for i in range(6))
    return (f'<section class="car" id="c{item["num"]}">'
            f'<header><span class="tag {item["pillar"].lower()}">{e(item["pillar"])}</span>'
            f'<h2>{item["num"]}. {e(item["topic"])}</h2>'
            f'<span class="date">{e(item["date"])} · {e(item["day"])}</span></header>'
            f'<div class="row">{tiles}</div></section>')


CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0d0d0d;color:#fff;font-family:Poppins,Inter,system-ui,sans-serif;padding:32px}}
h1{{font-size:26px;font-weight:800}} .sub{{color:#aaa;margin:6px 0 24px;font-size:14px;max-width:900px;line-height:1.5}}
.car{{margin-bottom:34px}}
header{{display:flex;align-items:center;gap:12px;margin-bottom:10px}}
header h2{{font-size:17px;font-weight:700}} .date{{color:#999;font-size:13px;margin-left:auto}}
.tag{{font-size:11px;font-weight:700;padding:3px 9px;border-radius:20px;background:#333;text-transform:uppercase;letter-spacing:.5px}}
.education{{background:#1f5fbf}} .trust{{background:#2e8b57}} .portfolio{{background:#a0522d}} .project{{background:#b8860b}} .branding{{background:#6a3fa0}}
.row{{display:flex;gap:6px}}
.tile{{position:relative;width:{S}px;height:{S}px;overflow:hidden;flex:none;
  background:radial-gradient(circle at 30% 20%,#fff 0,#f3f3f3 60%,#ececec 100%)}}
.world{{position:absolute;top:0;width:{6*S}px;height:{S}px}}
.layer{{position:absolute;left:0;top:0}}
.idx{{position:absolute;left:8px;bottom:6px;font-size:10px;color:#bbb;font-weight:600}}
.photo{{position:absolute;border-radius:14px 14px 0 0;background:linear-gradient(160deg,#c9c9c9,#8d8d8d);
  display:flex;align-items:center;justify-content:center;text-align:center;color:#fff;font-size:12px;font-weight:700;letter-spacing:.5px;
  box-shadow:0 10px 30px rgba(0,0,0,.18)}}
.photo small{{font-weight:500;opacity:.85}}
.photo.obj{{border-radius:40% 40% 8px 8px;background:linear-gradient(160deg,#444,#0b0b0b)}}
.cover{{position:absolute;top:{S*0.30}px;width:{S*0.56}px;color:#111}}
.cover .big{{font-size:34px;line-height:1.02;font-weight:900;letter-spacing:-1px}}
.cover .label{{display:inline-block;margin-top:10px;background:#C8102E;color:#fff;font-size:12px;font-weight:600;padding:5px 9px;
  clip-path:polygon(2% 0,100% 6%,98% 100%,0 92%)}}
.cover .kicker{{margin-top:8px;font-size:11px;font-weight:700;color:#8B0000;text-transform:uppercase}}
.pt{{position:absolute;color:#111}}
.pt .no{{font-size:58px;font-weight:900;color:rgba(200,16,46,.12);line-height:.8;margin-bottom:-14px}}
.pt .h{{font-size:24px;font-weight:800;line-height:1.08;letter-spacing:-.5px;display:flex;gap:8px;align-items:flex-start}}
.pt .h i{{flex:none;width:15px;height:15px;border-radius:50%;background:#8B0000;margin-top:4px}}
.pt .p{{margin-top:10px;font-size:11px;font-weight:800;letter-spacing:.4px}}
.end{{position:absolute;top:{S*0.26}px;color:#111}}
.end .h2{{font-size:26px;font-weight:900;line-height:1.02;letter-spacing:-1px}}
.end .cta{{display:inline-block;margin-top:12px;background:#C8102E;color:#fff;font-size:12px;font-weight:600;padding:6px 12px;border-radius:4px}}
.end .logo{{margin-top:18px;width:58px;height:58px;border-radius:50%;border:2px solid #8B0000;display:flex;align-items:center;justify-content:center;font-weight:900;color:#8B0000}}
.swipe{{position:absolute;bottom:{S*0.05}px;background:linear-gradient(#E3122F,#8B0000);color:#fff;font-size:9px;font-weight:600;padding:3px 9px;border-radius:12px}}
nav{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:26px}} nav a{{color:#ddd;font-size:12px;background:#222;padding:4px 9px;border-radius:6px;text-decoration:none}}
"""


def main():
    items = parse()
    nav = "".join(f'<a href="#c{i["num"]}">{i["num"]}. {e(i["topic"][:34])}…</a>' for i in items)
    body = "".join(strip(i) for i in items)
    OUT.write_text(f"""<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mockup Carousel Bersambung — Januari 2027</title><style>{CSS}</style></head><body>
<h1>Mockup Carousel Bersambung · Januari 2027</h1>
<p class="sub">Setiap baris = satu posting (6 slide). Garis merah, separuh bulatan, bar merah dan kotak gambar sengaja melintasi sempadan slide,
jadi bila orang swipe, gambar nampak bersambung. Kotak kelabu = tempat letak gambar sebenar (staf / projek BIE). Tajuk sahaja dulu, isi teks kemudian.</p>
<nav>{nav}</nav>{body}</body></html>""", encoding="utf-8")
    print(f"{OUT} ({len(items)} carousel)")


if __name__ == "__main__":
    main()
