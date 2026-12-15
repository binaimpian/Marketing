"""Jana mockup carousel bersambung (tajuk sahaja), tema binaan/kontraktor.

Guna:  python3 build_mockup.py   ->  mockup.html
Aset: logo & gambar team dari ../poster-open-day/
"""
import html
import math
import pathlib
import re

HERE = pathlib.Path(__file__).parent
SRC = HERE / "tajuk-slide.md"
OUT = HERE / "mockup.html"
TEAM = "../poster-open-day/team-cut/"
LOGO = "../poster-open-day/brand/logo-primary.svg"

S = 360  # saiz satu slide dalam mockup (px); slide sebenar 1080x1080
NAVY, NAVY2, GOLD, YEL, PAPER = "#203A68", "#14264A", "#C1925A", "#F5B82E", "#F4F1EA"

# (fail, perlu flip supaya tangan tunjuk ke kanan / slide 2)
PEOPLE = [("IMG_1960.png", True), ("IMG_1824.png", True), ("IMG_1736.png", False),
          ("IMG_1848.png", False), ("IMG_1760.png", False), ("IMG_1852.png", False),
          ("IMG_1822.png", False)]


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


def dim_line(x1, x2, y, label):
    """Garis ukuran (dimension line) macam dalam lukisan pelan."""
    return (f'<g stroke="{NAVY}" stroke-width="1.6" fill="none">'
            f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" marker-start="url(#tick)" marker-end="url(#tick)"/>'
            f'<line x1="{x1}" y1="{y-14}" x2="{x1}" y2="{y+14}"/><line x1="{x2}" y1="{y-14}" x2="{x2}" y2="{y+14}"/></g>'
            f'<rect x="{(x1+x2)/2-44}" y="{y-10}" width="88" height="20" fill="{PAPER}"/>'
            f'<text x="{(x1+x2)/2}" y="{y+5}" font-size="12" font-weight="700" fill="{NAVY}" text-anchor="middle" '
            f'font-family="JetBrains Mono,monospace">{label}</text>')


def hazard_tape(W, H, n):
    """Pita hazard kuning-navy yang senget dan melintasi semua sempadan slide."""
    y0, y1 = H * (0.80 if n % 2 else 0.76), H * (0.90 if n % 2 else 0.94)
    ang = math.degrees(math.atan2(y1 - y0, W))
    return (f'<g transform="translate(0,{y0}) rotate({ang:.2f})">'
            f'<rect x="-20" y="0" width="{W+60}" height="30" fill="url(#hazard)"/>'
            f'<rect x="-20" y="0" width="{W+60}" height="30" fill="none" stroke="{NAVY2}" stroke-width="2"/></g>')


def connector_svg(item):
    W, H = 6 * S, S
    n = item["num"]
    p = []
    # 1) Grid blueprint penuh (bersambung)
    p.append(f'<rect width="{W}" height="{H}" fill="url(#grid)"/>')
    # 2) Garis ukuran merentas sempadan 1|2 dan 3|4 (atas) serta 4|5 (bawah)
    p.append(dim_line(S * 0.72, S * 1.70, S * 0.075, f'{(n*137)%4000+2400:,} mm'.replace(",", " ")))
    p.append(dim_line(S * 2.55, S * 3.30, S * 0.075, f'{(n*211)%3000+3000:,} mm'.replace(",", " ")))
    # 3) Tiang konkrit + besi tetulang tepat pada sempadan 2|3 dan 4|5
    for seam, top in ((2, 0.0), (4, 0.18)):
        x = seam * S
        p.append(f'<rect x="{x-17}" y="{H*top}" width="34" height="{H*(0.62-top)}" fill="url(#concrete)" stroke="{NAVY}" stroke-width="2"/>')
        for dx in (-9, 9):
            p.append(f'<line x1="{x+dx}" y1="{H*top-6}" x2="{x+dx}" y2="{H*top+18}" stroke="{GOLD}" stroke-width="3"/>' if top else '')
    # 4) Pita hazard
    p.append(hazard_tape(W, H, n))
    # 5) Sudut navy (atas kiri slide 1, bawah kanan slide 6)
    p.append(f'<path d="M0,0 L{S*0.22},0 L0,{S*0.22} Z" fill="{NAVY}"/>'
             f'<path d="M{S*0.28},0 L0,{S*0.28}" stroke="{GOLD}" stroke-width="3"/>')
    p.append(f'<path d="M{W},{H} L{W-S*0.32},{H} L{W},{H-S*0.32} Z" fill="{NAVY}"/>')
    # 6) Penyambung khas ikut topik
    if "Footing" in item["topic"]:
        p.append(f'<path d="M{S*1.45},{S*0.30} C{S*2.4},{S*0.25} {S*2.5},{S*0.62} {S*3.4},{S*0.56} S{S*4.3},{S*0.62} {S*4.55},{S*0.70}" '
                 f'fill="none" stroke="{GOLD}" stroke-width="14" stroke-linecap="round" marker-end="url(#arrow)"/>')
    elif "Panggilan" in item["topic"]:
        p.append(f'<path d="M{S*1.35},{S*0.70} C{S*2.0},{S*0.55} {S*2.6},{S*0.72} {S*3.2},{S*0.62} S{S*4.3},{S*0.55} {S*4.55},{S*0.66}" '
                 f'fill="none" stroke="{GOLD}" stroke-width="5" stroke-dasharray="14 10"/>')
        p.append(f'<text x="{S*4.62}" y="{S*0.71}" font-size="40" text-anchor="middle">⛑️</text>')

    defs = (
        '<defs>'
        f'<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<path d="M24,0 L0,0 0,24" fill="none" stroke="{NAVY}" stroke-opacity=".08" stroke-width="1"/></pattern>'
        f'<pattern id="hazard" width="36" height="30" patternUnits="userSpaceOnUse" patternTransform="skewX(-35)">'
        f'<rect width="36" height="30" fill="{YEL}"/><rect width="18" height="30" fill="{NAVY2}"/></pattern>'
        f'<linearGradient id="concrete" x1="0" x2="1"><stop offset="0" stop-color="#b9b9b4"/><stop offset=".5" stop-color="#dcdcd6"/><stop offset="1" stop-color="#a5a5a0"/></linearGradient>'
        f'<marker id="tick" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
        f'<line x1="2" y1="8" x2="8" y2="2" stroke="{NAVY}" stroke-width="1.6"/></marker>'
        f'<marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3" markerHeight="3" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 Z" fill="{GOLD}"/></marker></defs>')
    return f'<svg class="layer" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}{"".join(p)}</svg>'


def person(item):
    f, flip = PEOPLE[(item["num"] - 1) % len(PEOPLE)]
    return (f'<img class="person{" flip" if flip else ""}" src="{TEAM}{f}" '
            f'style="left:{S*0.68}px;height:{S*0.94}px" alt="">')


def text_layer(item):
    sl = item["slides"]
    out = []
    c = sl[0]
    out.append(f'<div class="cover" style="left:{S*0.07}px">'
               f'<div class="tagline">BINA IMPIAN EMPIRE · TIPS BINA</div>'
               f'<div class="big" style="font-size:{33 if len(c["title"]) <= 16 else 28}px">{e(c["title"])}</div>'
               f'<div class="label">{e(c["text"])}</div>'
               f'<div class="kicker">{e(c["punch"])}</div></div>')
    for i in range(1, 5):
        s = sl[i]
        top = 0.13 if i % 2 else 0.27
        left = i * S + (S * 0.22 if i == 1 else S * 0.10)
        width = S * (0.56 if i == 1 else 0.66)
        out.append(f'<div class="pt" style="left:{left}px;top:{S*top}px;width:{width}px">'
                   f'<div class="no">LANGKAH 0{i}</div>'
                   f'<div class="h">{e(s["title"])}</div>'
                   f'<div class="t">{e(s["text"])}</div>'
                   f'<div class="p">{e(s["punch"])}</div></div>')
    s = sl[5]
    out.append(f'<div class="end" style="left:{5*S + S*0.12}px;width:{S*0.70}px">'
               f'<img class="logo" src="{LOGO}" alt="Bina Impian Empire">'
               f'<div class="h2">{e(s["title"])}</div>'
               f'<div class="t">{e(s["text"])}</div>'
               f'<div class="cta">{e(s["punch"])}</div></div>')
    out.append(f'<div class="tblock" style="left:{5*S + S*0.40}px">'
               f'<span>BINA IMPIAN EMPIRE</span><span>DWG {item["num"]:02d} · {e(item["pillar"].upper())} · REV A</span></div>')
    for i in range(5):
        out.append(f'<div class="swipe" style="left:{i*S + S*0.79}px">SWIPE ➜</div>')
    return "".join(out)


def strip(item):
    full = connector_svg(item) + person(item) + text_layer(item)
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
body{{background:#0d0d0d;color:#fff;font-family:Montserrat,Inter,system-ui,sans-serif;padding:32px}}
h1{{font-size:26px;font-weight:800}} .sub{{color:#aaa;margin:6px 0 24px;font-size:14px;max-width:960px;line-height:1.5}}
.car{{margin-bottom:34px}}
header{{display:flex;align-items:center;gap:12px;margin-bottom:10px}}
header h2{{font-size:17px;font-weight:700}} .date{{color:#999;font-size:13px;margin-left:auto}}
.tag{{font-size:11px;font-weight:700;padding:3px 9px;border-radius:20px;background:#333;text-transform:uppercase;letter-spacing:.5px}}
.education{{background:#1f5fbf}} .trust{{background:#2e8b57}} .portfolio{{background:#a0522d}} .project{{background:#b8860b}} .branding{{background:#6a3fa0}}
.row{{display:flex;gap:6px}}
.tile{{position:relative;width:{S}px;height:{S}px;overflow:hidden;flex:none;background:{PAPER}}}
.world{{position:absolute;top:0;width:{6*S}px;height:{S}px}}
.layer{{position:absolute;left:0;top:0}}
.idx{{position:absolute;right:8px;top:6px;font-size:10px;color:#9aa;font-weight:600}}
.person{{position:absolute;bottom:0;filter:drop-shadow(0 8px 14px rgba(20,38,74,.35))}}
.person.flip{{transform:scaleX(-1)}}
.cover{{position:absolute;top:{S*0.20}px;width:{S*0.60}px;color:{NAVY}}}
.cover .tagline{{font-size:8.5px;font-weight:800;letter-spacing:1.4px;color:{GOLD};margin-bottom:6px}}
.cover .big{{font-size:33px;line-height:1;font-weight:900;letter-spacing:-1px;text-transform:uppercase}}
.cover .label{{display:inline-block;margin-top:10px;background:{NAVY};color:#fff;font-size:11.5px;font-weight:600;padding:6px 9px;border-left:5px solid {YEL}}}
.cover .kicker{{margin-top:8px;font-size:10.5px;font-weight:800;color:{GOLD};text-transform:uppercase}}
.pt{{position:absolute;color:{NAVY}}}
.pt .no{{display:inline-block;font:700 10px 'JetBrains Mono',monospace;color:#fff;background:{NAVY};padding:3px 7px;letter-spacing:1px}}
.pt .h{{margin-top:8px;font-size:23px;font-weight:900;line-height:1.04;letter-spacing:-.5px;border-left:5px solid {GOLD};padding-left:9px}}
.pt .t{{margin-top:9px;font-size:12.5px;line-height:1.38;font-weight:500;color:#2b3550}}
.pt .p{{margin-top:9px;font-size:10.5px;font-weight:800;letter-spacing:.5px;color:{GOLD}}}
.end{{position:absolute;top:{S*0.07}px;color:{NAVY}}}
.end .logo{{width:96px;display:block;margin-bottom:10px}}
.end .h2{{font-size:22px;font-weight:900;line-height:1.04;letter-spacing:-.5px;text-transform:uppercase}}
.end .t{{margin-top:8px;font-size:11.5px;line-height:1.35;font-weight:500;color:#2b3550}}
.end .cta{{display:inline-block;margin-top:12px;background:{YEL};color:{NAVY2};font-size:11.5px;font-weight:800;padding:6px 12px}}
.tblock{{position:absolute;top:{S*0.70}px;border:1.5px solid {NAVY};background:{PAPER};display:flex;flex-direction:column;
  font:700 8px 'JetBrains Mono',monospace;color:{NAVY}}} .tblock span{{padding:3px 6px}} .tblock span+span{{border-top:1.5px solid {NAVY}}}
.swipe{{position:absolute;top:{S*0.70}px;background:{NAVY};color:{YEL};font-size:9px;font-weight:800;padding:4px 9px;letter-spacing:.8px}}
nav{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:26px}} nav a{{color:#ddd;font-size:12px;background:#222;padding:4px 9px;border-radius:6px;text-decoration:none}}
"""


def main():
    items = parse()
    nav = "".join(f'<a href="#c{i["num"]}">{i["num"]}. {e(i["topic"][:34])}…</a>' for i in items)
    body = "".join(strip(i) for i in items)
    OUT.write_text(f"""<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mockup Carousel Bersambung — Januari 2027</title><style>{CSS}</style></head><body>
<h1>Mockup Carousel Bersambung · Januari 2027 · Tema Binaan</h1>
<p class="sub">Setiap baris = satu posting (6 slide). Grid blueprint, garis ukuran, tiang konkrit, pita hazard dan gambar team sengaja melintasi
sempadan slide supaya nampak bersambung bila di-swipe. Warna ikut brand BIE (navy, emas, kuning). Setiap slide: tajuk, teks isi dan ayat tegas.</p>
<nav>{nav}</nav>{body}</body></html>""", encoding="utf-8")
    print(f"{OUT} ({len(items)} carousel)")


if __name__ == "__main__":
    main()
