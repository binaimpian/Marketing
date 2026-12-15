"""Grid IG bersambung, konsep RANGKA BANGUNAN SEDANG DIBINA (BIE).

Setiap posting (1080x1350) ialah satu "petak" rangka bangunan:
  - Kekuda keluli kuning merentas atas (y 30-150)      -> bersambung KIRI/KANAN
  - Lantai konkrit + pita hazard merentas bawah (y 1180+) -> bersambung KIRI/KANAN
  - Tiang keluli kuning penuh tinggi (x 70-150)           -> bersambung ATAS/BAWAH
  - Papan tanda tapak putih tergantung pada kekuda: tempat tajuk
Bila disusun dalam grid profile, semua posting jadi satu bangunan besar.
Muka depan carousel bersambung dengan slide 2 melalui kekuda & lantai yang sama.

Grid IG papar 3:4 (potong 33.75px kiri kanan post 4:5). Corak kekuda, hazard dan
grid latar guna tempoh 67.5/33.75px supaya tetap sejajar dalam grid dan semasa swipe.

Guna:  python3 build_mural.py   ->  mural.html
"""
import html
import pathlib
import re
from datetime import datetime

HERE = pathlib.Path(__file__).parent
OUT = HERE / "mural.html"
TEAM = "../poster-open-day/team-cut/"
LOGO = "../poster-open-day/brand/logo-primary.svg"

W, H = 1080, 1350
CROP = 33.75
NAVY, NAVY2, GOLD = "#203A68", "#14264A", "#C1925A"
YEL, YEL2, ORANGE, BOARD, INK = "#F5B82E", "#C98F0A", "#E8590C", "#FBFAF6", "#1B2238"
PEOPLE = [("IMG_1960.png", True), ("IMG_1824.png", True), ("IMG_1736.png", False),
          ("IMG_1848.png", False), ("IMG_1760.png", False), ("IMG_1852.png", False),
          ("IMG_1822.png", False)]
PILLAR_BM = {"Education": "TIPS BINA", "Project": "DI TAPAK", "Engagement": "PILIH A / B",
             "Trust": "TELUS & JELAS", "Portfolio": "PROJEK BIE", "Branding": "BTS TEAM BIE"}


def e(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- data
def load():
    md = (HERE / "tajuk-slide.md").read_text(encoding="utf-8")
    slides = {}
    for sec in re.split(r"\n## (?=\d+\. )", md)[1:]:
        topic = re.match(r"\d+\. \S+ \(\w+\) · (.+) · \w+$", sec.split("\n")[0]).group(1)
        rows = []
        for line in sec.split("\n"):
            if re.match(r"\| \d \|", line):
                c = [x.strip() for x in line.strip("|").split("|")]
                rows.append({"title": c[1].strip("*"), "text": c[2], "punch": c[3]})
        slides[topic] = rows
    posts = []
    for i, line in enumerate((HERE / "posts-januari-2027.tsv").read_text(encoding="utf-8").splitlines()):
        d, t, title, pillar, fmt = line.split("\t")
        posts.append(dict(id=i + 1, date=d, time=t, title=title, pillar=pillar, fmt=fmt,
                          dt=datetime.strptime(f"{d} {t}", "%d/%m/%Y %I:%M %p"),
                          slides=slides.get(title)))
    n = 0
    for p in posts:
        if p["fmt"] == "Carousel":
            p["person"] = PEOPLE[n % len(PEOPLE)]
            n += 1
    return posts


# ---------------------------------------------------------------- rangka standard
DEFS = f"""<svg width="0" height="0" style="position:absolute"><defs>
<pattern id="truss" width="67.5" height="120" patternUnits="userSpaceOnUse">
  <path d="M0,98 L33.75,22 L67.5,98" fill="none" stroke="{YEL2}" stroke-width="13"/>
  <path d="M0,98 L33.75,22 L67.5,98" fill="none" stroke="{YEL}" stroke-width="8"/>
  <line x1="33.75" y1="22" x2="33.75" y2="98" stroke="{YEL2}" stroke-width="5"/></pattern>
<pattern id="hz" width="67.5" height="45" patternUnits="userSpaceOnUse">
  <rect width="67.5" height="45" fill="{YEL}"/><path d="M0,45 L33.75,0 L67.5,0 L33.75,45 Z" fill="{INK}"/></pattern>
<pattern id="bolt" width="67.5" height="22" patternUnits="userSpaceOnUse">
  <circle cx="33.75" cy="11" r="4.5" fill="{YEL2}"/></pattern>
<linearGradient id="conc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9b8b2"/><stop offset="1" stop-color="#8c8b86"/></linearGradient>
<linearGradient id="col" x1="0" x2="1"><stop offset="0" stop-color="{YEL2}"/><stop offset=".18" stop-color="{YEL}"/>
  <stop offset=".82" stop-color="{YEL}"/><stop offset="1" stop-color="{YEL2}"/></linearGradient>
<filter id="spk"><feTurbulence baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .35 0"/>
  <feComposite in2="SourceGraphic" operator="in"/></filter>
<marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3" markerHeight="3" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{ORANGE}"/></marker>
</defs></svg>"""


def frame_back():
    """Lapisan belakang: kekuda atas, lantai konkrit bawah."""
    return (f'<svg class="frame" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            # kekuda: chord atas & bawah + corak segi tiga
            f'<rect x="0" y="30" width="{W}" height="120" fill="url(#truss)"/>'
            f'<rect x="0" y="30" width="{W}" height="22" fill="{YEL}" stroke="{YEL2}" stroke-width="4"/>'
            f'<rect x="0" y="30" width="{W}" height="22" fill="url(#bolt)"/>'
            f'<rect x="0" y="128" width="{W}" height="22" fill="{YEL}" stroke="{YEL2}" stroke-width="4"/>'
            f'<rect x="0" y="128" width="{W}" height="22" fill="url(#bolt)"/>'
            # lantai konkrit + tepi hazard
            f'<rect x="0" y="1225" width="{W}" height="125" fill="url(#conc)"/>'
            f'<rect x="0" y="1225" width="{W}" height="125" fill="#000" filter="url(#spk)" opacity=".5"/>'
            f'<rect x="0" y="1180" width="{W}" height="45" fill="url(#hz)"/>'
            f'<line x1="0" y1="1180" x2="{W}" y2="1180" stroke="{INK}" stroke-width="5"/>'
            f'<line x1="0" y1="1225" x2="{W}" y2="1225" stroke="{INK}" stroke-width="5"/>'
            '</svg>')


def frame_front():
    """Lapisan depan: tiang keluli penuh tinggi + rod penggantung papan."""
    rods = "".join(
        f'<line x1="{x}" y1="150" x2="{x}" y2="206" stroke="#5b6170" stroke-width="7"/>'
        f'<circle cx="{x}" cy="160" r="11" fill="none" stroke="#5b6170" stroke-width="6"/>' for x in (330, 880))
    return (f'<svg class="frame" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{rods}'
            f'<rect x="70" y="-5" width="80" height="{H+10}" fill="url(#col)"/>'
            f'<rect x="70" y="-5" width="14" height="{H+10}" fill="{YEL2}"/><rect x="136" y="-5" width="14" height="{H+10}" fill="{YEL2}"/>'
            # plat sambungan + bolt pada kekuda & lantai
            + "".join(f'<rect x="58" y="{y}" width="104" height="{h}" fill="{YEL}" stroke="{YEL2}" stroke-width="4"/>'
                      + "".join(f'<circle cx="{cx}" cy="{y+h/2}" r="6" fill="{INK}" opacity=".55"/>' for cx in (78, 142))
                      for y, h in ((22, 136), (1170, 64)))
            + '</svg>')


def concrete_text(p, brand_only=False):
    lab = "" if brand_only else f'<span>{e(PILLAR_BM[p["pillar"]])}</span>'
    return f'<div class="stencil"><b>BINA IMPIAN EMPIRE</b>{lab}</div>'


def post(board, p, extra_front="", cls="", brand_only=False):
    return (f'<div class="post {cls}">{frame_back()}'
            f'<div class="board">{board}</div>{extra_front}{frame_front()}{concrete_text(p, brand_only)}</div>')


def head(left, right="BIE"):
    return f'<div class="bh"><span>{left}</span><i>{right}</i></div>'


# ---------------------------------------------------------------- muka depan
def cover_carousel(p):
    c = p["slides"][0]
    f, flip = p["person"]
    big = 118 if len(c["title"]) <= 16 else 100
    board = (head(f'{PILLAR_BM[p["pillar"]]} · CAROUSEL', "1/6")
             + f'<div class="cv"><div class="big" style="font-size:{big}px">{e(c["title"])}</div>'
             f'<div class="q">{e(c["text"])}</div><div class="hl">{e(c["punch"])}</div></div>'
             '<div class="swipe sl">SWIPE ➜</div>')
    person = f'<img class="person{" flip" if flip else ""}" src="{TEAM}{f}" alt="">'
    return post(board, p, person, brand_only=True)


def cover_reel(p):
    board = (head(f'▶ REEL · {PILLAR_BM[p["pillar"]]}', "VIDEO")
             + f'<div class="rl"><div class="play">▶</div><div class="rt">{e(p["title"])}</div>'
             '<div class="hl">TONTON DI TAPAK SEBENAR</div></div>')
    return post(board, p)


def cover_poster(p):
    board = (head(f'NOTIS · {PILLAR_BM[p["pillar"]]}')
             + f'<div class="ps"><div class="rt">{e(p["title"])}</div>'
             '<div class="hl">BACA CAPTION UNTUK PENERANGAN PENUH</div></div>')
    return post(board, p)


def cover_ab(p):
    t = p["title"].rstrip("?")
    parts = re.split(r"\s+Atau\s+", t, maxsplit=1)
    a, b = (parts + ["B"])[:2]
    board = (head("PILIH A ATAU B?", "UNDI")
             + f'<div class="ab"><div class="aq">{e(p["title"])}</div>'
             f'<div class="abx"><div><i>A</i><span>{e(a)}</span></div><div><i>B</i><span>{e(b)}</span></div></div>'
             '<div class="hl">KOMEN A ATAU B ⬇</div></div>')
    return post(board, p)


def cover(p):
    return {"Carousel": cover_carousel, "Reel": cover_reel,
            "Poster": cover_poster, "Poster A/B": cover_ab}[p["fmt"]](p)


# ---------------------------------------------------------------- slide 2-6
def extras_svg(p, i):
    X = W
    parts = []
    if "Footing" in p["title"]:
        parts.append(f'<path d="M{X+700},{640} C{X+1450},{600} {X+1700},{1010} {X+2600},{960} S{X+3650},{980} {X+3950},{1080}" '
                     f'fill="none" stroke="{ORANGE}" stroke-width="30" stroke-linecap="round" marker-end="url(#ar)" opacity=".9"/>')
    elif "Panggilan" in p["title"]:
        parts.append(f'<path d="M{X+250},{1080} C{X+900},{1010} {X+1500},{1110} {X+2300},{1050} S{X+3300},{1000} {X+3700},{1070}" '
                     f'fill="none" stroke="{ORANGE}" stroke-width="12" stroke-dasharray="36 26"/>'
                     f'<text x="{X+3790}" y="{1100}" font-size="90" text-anchor="middle">⛑️</text>')
    if not parts:
        return ""
    return (f'<div class="world" style="left:{-i*W}px"><svg width="{6*W}" height="{H}" viewBox="0 0 {6*W} {H}">'
            f'{"".join(parts)}</svg></div>')


def inner_slide(p, i):
    s = p["slides"][i]
    if i < 5:
        board = (head(f'LANGKAH 0{i}', f'{i+1}/6')
                 + f'<div class="st"><div class="h">{e(s["title"])}</div><div class="t">{e(s["text"])}</div>'
                 f'<div class="hl">{e(s["punch"])}</div></div><div class="swipe">SWIPE ➜</div>')
    else:
        board = (head("RUMUSAN", "6/6")
                 + f'<div class="en"><img src="{LOGO}" alt="Bina Impian Empire"><div class="h">{e(s["title"])}</div>'
                 f'<div class="t">{e(s["text"])}</div><div class="cta">{e(s["punch"])}</div></div>')
    return post(board, p, extras_svg(p, i))


# ---------------------------------------------------------------- halaman
CSS = f"""
@font-face{{font-family:Anton;src:url(fonts/Anton-400.woff2) format('woff2')}}
@font-face{{font-family:Oswald;font-weight:200 700;src:url(fonts/Oswald-700.woff2) format('woff2')}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0d0d0d;color:#fff;font-family:Inter,system-ui,sans-serif;padding:32px}}
h1{{font:700 34px Oswald;letter-spacing:1px}} h3{{font:700 22px Oswald;margin:40px 0 6px;letter-spacing:.5px}}
.sub{{color:#aaa;margin:6px 0 18px;font-size:14px;max-width:1000px;line-height:1.55}} .sub b{{color:#fff}}
.post{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{NAVY2};
  background-image:linear-gradient(rgba(255,255,255,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.07) 2px,transparent 2px);
  background-size:33.75px 33.75px;color:{INK};font-family:Oswald,sans-serif}}
.frame,.world{{position:absolute;left:0;top:0}}
.board{{position:absolute;left:190px;top:206px;width:820px;height:940px;display:flex;flex-direction:column;background:{BOARD};border:8px solid {INK};
  box-shadow:0 24px 50px rgba(0,0,0,.45)}}
.board::before,.board::after{{content:"";position:absolute;top:96px;width:18px;height:18px;border-radius:50%;background:#7b8190}}
.board::before{{left:14px}} .board::after{{right:14px}}
.bh{{height:88px;background:{INK};color:{YEL};display:flex;align-items:center;justify-content:space-between;padding:0 30px;
  font:700 36px Oswald;letter-spacing:3px}} .bh i{{font-style:normal;background:{YEL};color:{INK};padding:4px 16px;font-size:30px}}
.hl{{display:inline-block;margin-top:30px;background:{YEL};color:{INK};font:700 34px Oswald;letter-spacing:1.5px;padding:8px 18px;text-transform:uppercase}}
.swipe{{position:absolute;right:26px;bottom:24px;background:{INK};color:{YEL};font:700 30px Oswald;letter-spacing:3px;padding:10px 24px}}
.stencil{{position:absolute;left:190px;top:1258px;font:700 40px Oswald;letter-spacing:6px;color:rgba(27,34,56,.78);display:flex;gap:28px}}
.stencil span{{color:{NAVY}}}
.person{{position:absolute;right:40px;bottom:0;height:830px;max-width:400px;object-fit:contain;object-position:bottom right;
  filter:drop-shadow(0 20px 40px rgba(0,0,0,.5))}} .person.flip{{transform:scaleX(-1)}}
.cv{{padding:44px 40px;width:520px}} .cv .hl{{font-size:30px}} .swipe.sl{{right:auto;left:26px}}
.cv .big{{font-family:Anton;line-height:1.02;text-transform:uppercase;color:{INK}}}
.q{{margin-top:26px;font:500 40px Oswald;line-height:1.25;color:{NAVY};border-left:12px solid {ORANGE};padding-left:20px}}
.rl,.ps,.ab,.st,.en{{padding:44px 44px 100px;flex:1;display:flex;flex-direction:column;justify-content:center;align-items:flex-start}} .bh{{flex:none}}
.play{{width:130px;height:130px;border-radius:50%;background:{YEL};color:{INK};font-size:60px;display:flex;align-items:center;justify-content:center;padding-left:10px;border:8px solid {INK};margin-bottom:34px}}
.rt{{font-family:Anton;font-size:96px;line-height:1.06;text-transform:uppercase;color:{INK}}}
.ps .rt{{font-size:104px;border-left:20px solid {ORANGE};padding-left:30px}}
.aq{{font-family:Anton;font-size:72px;line-height:1.08;text-transform:uppercase}}
.abx{{display:flex;gap:26px;margin-top:36px}} .abx div{{flex:1;border:7px solid {INK};padding:22px 24px;min-height:290px;background:#fff}}
.abx div+div{{background:{INK};color:#fff}} .abx i{{display:block;font:normal 130px Anton;line-height:1;color:{ORANGE}}}
.abx div+div i{{color:{YEL}}} .abx span{{display:block;margin-top:12px;font:700 38px Oswald;line-height:1.15;text-transform:uppercase}}
.st .h{{font-family:Anton;font-size:116px;line-height:1.04;text-transform:uppercase}}
.st .t{{margin-top:34px;font:500 50px Oswald;line-height:1.3;color:{NAVY};border-left:12px solid {ORANGE};padding-left:22px}}
.en img{{width:280px;display:block;margin-bottom:30px}}
.en .h{{font-family:Anton;font-size:88px;line-height:1.04;text-transform:uppercase}}
.en .t{{margin-top:26px;font:500 42px Oswald;line-height:1.3;color:{NAVY}}}
.en .cta{{display:inline-block;margin-top:34px;background:{ORANGE};color:#fff;font:700 40px Oswald;letter-spacing:1px;padding:14px 30px}}
/* paparan */
.cell{{position:relative;overflow:hidden;flex:none}}
.grid{{display:grid;grid-template-columns:repeat(3,auto);gap:4px;width:max-content;background:#fff;padding:4px}}
.meta{{position:absolute;right:4px;top:4px;background:rgba(13,13,13,.72);font-size:10px;padding:2px 6px;display:flex;gap:5px;border-radius:3px}}
.meta em{{font-style:normal;color:{YEL};font-weight:700}}
.prof{{display:flex;align-items:center;gap:18px;background:#fff;color:#111;padding:18px 22px;width:max-content;min-width:100%}}
.prof .av{{width:74px;height:74px;border-radius:50%;border:2px solid #ddd;display:flex;align-items:center;justify-content:center;background:#fff}}
.prof .av img{{width:60px}} .prof b{{font-size:18px}} .prof small{{display:block;color:#666;margin-top:4px}}
.strip{{display:flex;gap:6px;margin-top:10px}}
.cap{{font-size:15px;font-weight:700;margin-top:26px}} .cap span{{color:#999;font-weight:500;margin-left:10px;font-size:13px}}
"""

G = 0.30
K = 0.25


def grid_cell(p):
    w, h = (W - 2 * CROP) * G, H * G
    return (f'<div class="cell" style="width:{w}px;height:{h}px">'
            f'<div style="position:absolute;left:{-CROP*G}px;top:0;width:{W*G}px;height:{h}px">'
            f'<div style="transform:scale({G});transform-origin:0 0;width:{W}px">{cover(p)}</div></div>'
            f'<div class="meta"><em>{e(p["fmt"])}</em>{e(p["date"][:5])} · {e(p["time"])}</div></div>')


def strip_cell(html_post):
    return (f'<div class="cell" style="width:{W*K}px;height:{H*K}px">'
            f'<div style="transform:scale({K});transform-origin:0 0;width:{W}px">{html_post}</div></div>')


def carousel_strip(p):
    cells = [strip_cell(cover(p))] + [strip_cell(inner_slide(p, i)) for i in range(1, 6)]
    return (f'<div class="cap">{e(p["title"])}<span>{e(p["date"])} · {e(p["time"])} · {e(p["pillar"])}</span></div>'
            f'<div class="strip">{"".join(cells)}</div>')


def main():
    posts = load()
    newest_first = sorted(posts, key=lambda p: p["dt"], reverse=True)
    grid = "".join(grid_cell(p) for p in newest_first)
    carousels = [p for p in posts if p["fmt"] == "Carousel"]
    strips = "".join(carousel_strip(p) for p in carousels)
    OUT.write_text(f"""<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Grid IG Bersambung — Januari 2027</title><style>{CSS}</style></head><body>{DEFS}
<h1>GRID IG BERSAMBUNG · JANUARI 2027 · RANGKA BANGUNAN BIE</h1>
<p class="sub">Setiap posting ialah satu petak rangka bangunan. <b>Kekuda keluli</b> dan <b>lantai konkrit + pita hazard</b>
bersambung kiri-kanan, <b>tiang keluli</b> bersambung atas-bawah. Bila semua posting tersusun dalam profile, ia jadi satu
bangunan besar yang sedang dibina. Muka depan carousel bersambung dengan slide 2 melalui kekuda &amp; lantai yang sama.</p>
<h3>1 · Rupa grid profile selepas 62 posting Januari (terbaru di atas kiri)</h3>
<div class="prof"><div class="av"><img src="{LOGO}" alt=""></div><div><b>Bina Impian Empire</b><small>Kontraktor bina rumah atas tanah sendiri</small></div></div>
<div class="grid">{grid}</div>
<h3>2 · Carousel: muka depan → slide 2 hingga 6</h3>
{strips}
</body></html>""", encoding="utf-8")
    print(f"{OUT}: {len(posts)} posting, {len(carousels)} carousel")


if __name__ == "__main__":
    main()
