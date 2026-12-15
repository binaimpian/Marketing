"""Grid IG bersambung (mural) + carousel bersambung, tema binaan BIE.

Prinsip "tepi standard": setiap posting (1080x1350) ada elemen penyambung yang SAMA
pada kedudukan yang SAMA di setiap tepi, jadi apa-apa posting boleh duduk sebelah
apa-apa posting lain dalam grid, dan muka depan carousel juga bersambung dengan slide 2.

  Tepi kiri/kanan : garis ukuran (y=96), pita hazard (y=1110-1170), garis emas (y=1190)
  Tepi atas/bawah : tiang konkrit di tengah (x=540), atas y=0-60, bawah y=1262-1350
  Latar           : grid blueprint sel 33.75px

Grid IG papar 3:4 (potong 33.75px kiri kanan post 4:5). Sel grid & corak hazard
(67.5px) dipilih supaya tetap sejajar sama ada dipotong (grid) atau penuh (swipe).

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
CROP = 33.75  # potongan kiri/kanan dalam grid IG (3:4)
NAVY, NAVY2, GOLD, YEL, PAPER, INK = "#203A68", "#14264A", "#C1925A", "#F5B82E", "#F4F1EA", "#2B3550"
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


# ---------------------------------------------------------------- bingkai standard
DEFS = f"""<svg width="0" height="0" style="position:absolute"><defs>
<pattern id="hz" width="67.5" height="60" patternUnits="userSpaceOnUse">
  <rect width="67.5" height="60" fill="{YEL}"/><path d="M0,60 L33.75,0 L67.5,0 L33.75,60 Z" fill="{NAVY2}"/></pattern>
<linearGradient id="cc" x1="0" x2="1"><stop offset="0" stop-color="#b3b3ad"/><stop offset=".5" stop-color="#deded8"/><stop offset="1" stop-color="#a3a39e"/></linearGradient>
<marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="3" markerHeight="3" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="{GOLD}"/></marker>
</defs></svg>"""


def frame():
    """Elemen penyambung yang sama dalam SETIAP posting dan slide."""
    return (f'<svg class="frame" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            # garis ukuran atas
            f'<line x1="0" y1="96" x2="{W}" y2="96" stroke="{NAVY}" stroke-width="3"/>'
            + "".join(f'<line x1="{x}" y1="80" x2="{x}" y2="112" stroke="{NAVY}" stroke-width="3"/>'
                      f'<line x1="{x-10}" y1="106" x2="{x+10}" y2="86" stroke="{NAVY}" stroke-width="3"/>' for x in (135, 945))
            # tiang tengah atas & bawah (bersambung dengan posting atas/bawah dalam grid)
            + f'<rect x="505" y="-4" width="70" height="64" fill="url(#cc)" stroke="{NAVY}" stroke-width="5"/>'
            f'<rect x="505" y="1262" width="70" height="92" fill="url(#cc)" stroke="{NAVY}" stroke-width="5"/>'
            # pita hazard + garis emas
            f'<rect x="0" y="1110" width="{W}" height="60" fill="url(#hz)"/>'
            f'<line x1="0" y1="1110" x2="{W}" y2="1110" stroke="{NAVY2}" stroke-width="4"/>'
            f'<line x1="0" y1="1170" x2="{W}" y2="1170" stroke="{NAVY2}" stroke-width="4"/>'
            f'<line x1="0" y1="1190" x2="{W}" y2="1190" stroke="{GOLD}" stroke-width="4"/>'
            '</svg>')


def footer(p, swipe=False, label=None):
    lab = label or PILLAR_BM[p["pillar"]]
    s = '<div class="swipe">SWIPE ➜</div>' if swipe else ""
    return f'<div class="foot"><b>BINA IMPIAN EMPIRE</b><span>{e(lab)}</span></div>{s}'


def post(inner, cls=""):
    return f'<div class="post {cls}">{frame()}{inner}</div>'


# ---------------------------------------------------------------- muka depan
def cover_carousel(p):
    c = p["slides"][0]
    f, flip = p["person"]
    big = 96 if len(c["title"]) <= 16 else 80
    return post(
        f'<img class="person{" flip" if flip else ""}" src="{TEAM}{f}" alt="">'
        f'<div class="cv"><div class="tg">{PILLAR_BM[p["pillar"]]}</div>'
        f'<div class="big" style="font-size:{big}px">{e(c["title"])}</div>'
        f'<div class="lab">{e(c["text"])}</div><div class="kick">{e(c["punch"])}</div></div>'
        + footer(p, swipe=True))


def cover_reel(p):
    return post(
        f'<div class="rl"><div class="play">▶</div><div class="tg">REEL · {PILLAR_BM[p["pillar"]]}</div>'
        f'<div class="rt">{e(p["title"])}</div><div class="kick">TONTON DI TAPAK SEBENAR</div></div>'
        + footer(p), "reel")


def cover_poster(p):
    return post(
        f'<div class="ps"><div class="tg">{PILLAR_BM[p["pillar"]]}</div>'
        f'<div class="pt2">{e(p["title"])}</div><div class="lab">Baca caption untuk penerangan penuh</div></div>'
        + footer(p))


def cover_ab(p):
    t = p["title"].rstrip("?")
    parts = re.split(r"\s+Atau\s+", t, maxsplit=1)
    a, b = (parts + ["B"])[:2]
    return post(
        f'<div class="ab"><div class="tg">PILIH A ATAU B?</div><div class="aq">{e(p["title"])}</div>'
        f'<div class="abx"><div><i>A</i><span>{e(a)}</span></div><div><i>B</i><span>{e(b)}</span></div></div>'
        f'<div class="kick">KOMEN A ATAU B ⬇</div></div>' + footer(p))


def cover(p):
    return {"Carousel": cover_carousel, "Reel": cover_reel,
            "Poster": cover_poster, "Poster A/B": cover_ab}[p["fmt"]](p)


# ---------------------------------------------------------------- slide 2-6 carousel
def extras_svg(p):
    """Elemen dalaman carousel (merentas slide 2-6 sahaja; tak kena grid)."""
    X = W  # slide 2 bermula pada x=1080 dalam koordinat 'dunia'
    parts = []
    for seam in (3, 5):  # sempadan slide 2|3 dan 4|5
        x = (seam - 1) * W
        parts.append(f'<rect x="{x-40}" y="300" width="80" height="560" fill="url(#cc)" stroke="{NAVY}" stroke-width="5"/>'
                     f'<line x1="{x-18}" y1="270" x2="{x-18}" y2="320" stroke="{GOLD}" stroke-width="8"/>'
                     f'<line x1="{x+18}" y1="270" x2="{x+18}" y2="320" stroke="{GOLD}" stroke-width="8"/>')
    if "Footing" in p["title"]:
        parts.append(f'<path d="M{X+760},{560} C{X+1500},{520} {X+1700},{950} {X+2600},{900} S{X+3700},{950} {X+4000},{1040}" '
                     f'fill="none" stroke="{GOLD}" stroke-width="34" stroke-linecap="round" marker-end="url(#ar)"/>')
    elif "Panggilan" in p["title"]:
        parts.append(f'<path d="M{X+100},{990} C{X+900},{900} {X+1500},{1040} {X+2300},{960} S{X+3300},{900} {X+3700},{990}" '
                     f'fill="none" stroke="{GOLD}" stroke-width="12" stroke-dasharray="36 26"/>'
                     f'<text x="{X+3790}" y="{1020}" font-size="96" text-anchor="middle">⛑️</text>')
    return f'<svg class="extra" width="{6*W}" height="{H}" viewBox="0 0 {6*W} {H}">{"".join(parts)}</svg>'


def inner_slide(p, i):
    s = p["slides"][i]
    if i < 5:
        top = 190 if i % 2 else 330
        body = (f'<div class="st" style="top:{top}px"><div class="no">LANGKAH 0{i}</div>'
                f'<div class="h">{e(s["title"])}</div><div class="t">{e(s["text"])}</div>'
                f'<div class="p">{e(s["punch"])}</div></div>' + footer(p, swipe=True, label=f"{i+1} / 6"))
    else:
        body = (f'<div class="en"><img src="{LOGO}" alt="Bina Impian Empire"><div class="h2">{e(s["title"])}</div>'
                f'<div class="t">{e(s["text"])}</div><div class="cta">{e(s["punch"])}</div>'
                f'<div class="tb"><span>BINA IMPIAN EMPIRE</span><span>DWG {p["id"]:02d} · {e(p["pillar"].upper())} · REV A</span></div></div>'
                + footer(p, label="6 / 6"))
    return f'<div class="world" style="left:{-i*W}px">{extras_svg(p)}</div>{body}'


# ---------------------------------------------------------------- halaman
CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0d0d0d;color:#fff;font-family:Montserrat,Inter,system-ui,sans-serif;padding:32px}}
h1{{font-size:26px;font-weight:800}} h3{{font-size:19px;font-weight:800;margin:40px 0 6px}}
.sub{{color:#aaa;margin:6px 0 18px;font-size:14px;max-width:1000px;line-height:1.55}}
.sub b{{color:#fff}}
/* posting saiz sebenar */
.post{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{PAPER};
  background-image:linear-gradient(rgba(32,58,104,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(32,58,104,.07) 2px,transparent 2px);
  background-size:33.75px 33.75px;color:{NAVY}}}
.frame,.world,.extra{{position:absolute;left:0;top:0}} .world{{width:{6*W}px;height:{H}px}}
.tg{{font-size:30px;font-weight:800;letter-spacing:5px;color:{GOLD}}}
.kick{{margin-top:26px;font-size:32px;font-weight:800;color:{GOLD};letter-spacing:1px;text-transform:uppercase}}
.lab{{display:inline-block;margin-top:30px;background:{NAVY};color:#fff;font-size:36px;font-weight:600;line-height:1.3;padding:16px 24px;border-left:16px solid {YEL}}}
.foot{{position:absolute;left:70px;top:1215px;display:flex;gap:22px;font-size:26px;font-weight:800;letter-spacing:2px}}
.foot span{{color:{GOLD}}}
.swipe{{position:absolute;right:70px;top:1206px;background:{NAVY};color:{YEL};font-size:28px;font-weight:800;padding:12px 26px;letter-spacing:2px}}
.person{{position:absolute;right:50px;bottom:0;height:930px;max-width:540px;object-fit:contain;object-position:bottom right;
  filter:drop-shadow(0 20px 40px rgba(20,38,74,.35))}} .person.flip{{transform:scaleX(-1)}}
.cv{{position:absolute;left:70px;top:170px;width:580px}}
.cv .big{{margin-top:14px;line-height:.98;font-weight:900;letter-spacing:-3px;text-transform:uppercase}}
.rl,.ps,.ab{{position:absolute;left:70px;right:70px;top:170px}}
.play{{width:150px;height:150px;border-radius:50%;background:{NAVY};color:{YEL};font-size:70px;display:flex;align-items:center;justify-content:center;padding-left:12px;margin-bottom:40px;border:8px solid {YEL}}}
.rt{{margin-top:18px;font-size:76px;font-weight:900;line-height:1.02;letter-spacing:-2px}}
.pt2{{margin-top:22px;font-size:84px;font-weight:900;line-height:1.02;letter-spacing:-2.5px;border-left:22px solid {GOLD};padding-left:30px}}
.aq{{margin-top:18px;font-size:58px;font-weight:900;line-height:1.06;letter-spacing:-1.5px}}
.abx{{display:flex;gap:30px;margin-top:40px}} .abx div{{flex:1;background:#fff;border:6px solid {NAVY};padding:26px;min-height:300px}}
.abx div+div{{background:{NAVY};color:#fff}} .abx i{{display:block;font-style:normal;font-size:110px;font-weight:900;line-height:1;color:{GOLD}}}
.abx span{{display:block;margin-top:14px;font-size:38px;font-weight:700;line-height:1.15}}
.st{{position:absolute;left:110px;width:800px}}
.st .no{{display:inline-block;font:700 30px 'JetBrains Mono',monospace;color:#fff;background:{NAVY};padding:10px 20px;letter-spacing:3px}}
.st .h{{margin-top:26px;font-size:80px;font-weight:900;line-height:1.02;letter-spacing:-2px;border-left:18px solid {GOLD};padding-left:28px}}
.st .t{{margin-top:30px;font-size:42px;line-height:1.38;font-weight:500;color:{INK}}}
.st .p{{margin-top:28px;font-size:34px;font-weight:800;letter-spacing:1.5px;color:{GOLD}}}
.en{{position:absolute;left:110px;top:160px;width:860px}} .en img{{width:300px;display:block;margin-bottom:40px}}
.en .h2{{font-size:76px;font-weight:900;line-height:1.02;letter-spacing:-2px;text-transform:uppercase}}
.en .t{{margin-top:26px;font-size:40px;line-height:1.35;font-weight:500;color:{INK}}}
.en .cta{{display:inline-block;margin-top:34px;background:{YEL};color:{NAVY2};font-size:38px;font-weight:800;padding:18px 32px}}
.en .tb{{margin-top:50px;display:inline-flex;flex-direction:column;border:4px solid {NAVY};font:700 24px 'JetBrains Mono',monospace}}
.en .tb span{{padding:8px 16px}} .en .tb span+span{{border-top:4px solid {NAVY}}}
/* paparan */
.cell{{position:relative;overflow:hidden;flex:none}}
.cell>.post{{position:absolute;top:0;transform-origin:0 0}}
.grid{{display:grid;grid-template-columns:repeat(3,auto);gap:4px;width:max-content;background:#fff;padding:4px}}
.meta{{position:absolute;right:4px;top:4px;background:rgba(13,13,13,.72);font-size:10px;padding:2px 6px;display:flex;gap:5px;border-radius:3px}}
.meta em{{font-style:normal;color:{YEL};font-weight:700}}
.prof{{display:flex;align-items:center;gap:18px;background:#fff;color:#111;padding:18px 22px;width:max-content;min-width:100%}}
.prof .av{{width:74px;height:74px;border-radius:50%;border:2px solid #ddd;display:flex;align-items:center;justify-content:center;background:#fff}}
.prof .av img{{width:60px}} .prof b{{font-size:18px}} .prof small{{display:block;color:#666;margin-top:4px}}
.strip{{display:flex;gap:6px;margin-top:10px}}
.cap{{font-size:15px;font-weight:700;margin-top:26px}} .cap span{{color:#999;font-weight:500;margin-left:10px;font-size:13px}}
.legend{{display:flex;gap:16px;font-size:12px;color:#bbb;margin:8px 0 14px}}
"""

G = 0.30   # skala grid (post 1080 -> 324px; tampak 3:4 = 303.75 x 405)
K = 0.25   # skala strip carousel


def grid_cell(p):
    w, h = (W - 2 * CROP) * G, H * G
    return (f'<div class="cell" style="width:{w}px;height:{h}px">'
            f'<div style="position:absolute;left:{-CROP*G}px;top:0;width:{W*G}px;height:{h}px">'
            f'<div class="post-wrap" style="transform:scale({G});transform-origin:0 0;width:{W}px">{cover(p)}</div></div>'
            f'<div class="meta"><em>{e(p["fmt"])}</em>{e(p["date"][:5])} · {e(p["time"])}</div></div>')


def strip_cell(html_post):
    return (f'<div class="cell" style="width:{W*K}px;height:{H*K}px">'
            f'<div style="transform:scale({K});transform-origin:0 0;width:{W}px">{html_post}</div></div>')


def carousel_strip(p):
    cells = [strip_cell(cover(p))]
    for i in range(1, 6):
        cells.append(strip_cell(f'<div class="post">{frame()}{inner_slide(p, i)}</div>'))
    return (f'<div class="cap">{e(p["title"])}<span>{e(p["date"])} · {e(p["time"])} · {e(p["pillar"])}</span></div>'
            f'<div class="strip">{"".join(cells)}</div>')


def main():
    posts = load()
    newest_first = sorted(posts, key=lambda p: p["dt"], reverse=True)
    grid = "".join(grid_cell(p) for p in newest_first)
    showcase = [p for p in posts if p["fmt"] == "Carousel"]
    strips = "".join(carousel_strip(p) for p in showcase)
    OUT.write_text(f"""<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Grid IG Bersambung — Januari 2027</title><style>{CSS}</style></head><body>{DEFS}
<h1>Grid IG Bersambung · Januari 2027 · Tema Binaan BIE</h1>
<p class="sub">Muka depan setiap posting bersambung dengan posting di <b>kiri, kanan, atas dan bawah</b> dalam grid profile,
dan muka depan carousel juga bersambung dengan <b>slide 2</b> dia sendiri. Caranya: semua posting kongsi tepi yang sama —
<b>garis ukuran</b> dan <b>pita hazard</b> melintang di setiap tepi kiri/kanan, <b>tiang konkrit</b> di tengah setiap tepi atas/bawah,
dan <b>grid blueprint</b> di latar. Sebab tu sambungan kekal walaupun urutan posting berubah atau Reel diselit.</p>
<h3>1 · Rupa grid profile selepas semua 62 posting Januari (terbaru di atas kiri)</h3>
<p class="sub">Grid IG papar 3:4, jadi post 4:5 dipotong sedikit kiri kanan — design dah ambil kira.
Reel: cover 1080x1920, letak design ni di tengah (grid ambil bahagian 3:4 tengah).</p>
<div class="prof"><div class="av"><img src="{LOGO}" alt=""></div><div><b>Bina Impian Empire</b><small>Kontraktor bina rumah atas tanah sendiri</small></div></div>
<div class="grid">{grid}</div>
<h3>2 · Carousel: muka depan → slide 2 hingga 6 (tepi yang sama, jadi bersambung bila swipe)</h3>
{strips}
</body></html>""", encoding="utf-8")
    print(f"{OUT}: {len(posts)} posting, {len(showcase)} carousel")


if __name__ == "__main__":
    main()
