"""9 posting IG bersambung (grid 3x3) + slide dalam bersambung dengan muka depan.

Gambar rumah (assets/rumah-asal.webp, nisbah 3:4) dibesarkan jadi satu mural
merentas 9 muka depan. Grid IG papar setiap post 4:5 sebagai 3:4 (potong 33.75px
kiri & kanan), jadi mural diletak tepat pada kawasan yang nampak dalam grid.
Slide 2-6 setiap carousel ialah sambungan pemandangan ke kanan muka depan
(pemandangan sebelah, kemudian cermin), jadi bila di-swipe ia bersambung.

Guna:  python3 build.py        -> bg/*.jpg + index.html
"""
import html
import pathlib
import re

from PIL import Image, ImageFilter, ImageOps

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
W, H = 1080, 1350
TW = W - 2 * 33.75            # lebar yang nampak dalam grid (1012.5)
MW, MH = 3038, 4050            # mural = 3 x 3 petak yang nampak
PAD = 34                       # pad kiri (cermin) untuk tepi tersembunyi petak kiri

# 9 carousel ikut urutan POSTING (1 = posting pertama, jatuh ke bawah kanan grid)
ORDER = [
    "Outdoor Unit Aircond Nak Letak Mana Supaya Senang Servis?",
    "Owner Nak Tukar Kedudukan Pintu Masa Rumah Tengah Bina?",
    "Nak Pasang Gate? Jangan Lupa Ruang Buka & Laluan Kereta!",
    "Tangki Air Nak Letak Dekat Mana Supaya Mudah Maintenance?",
    "Apa Fungsi Tanda Aras (Benchmark) Dekat Tapak Rumah?",
    "Dapur Nak Pasang Cooker Hood? Asap Tu Keluar Ke Mana?",
    "Drawing Versi Lama Dengan Versi Baharu, Team Guna Yang Mana?",
    "Nak Pasang Solar Panel Kemudian? Apa Kena Bincang Sekarang?",
    "Kenapa Tangki Septik Perlu Ada Ruang Akses?",
]
# kedudukan kad tajuk muka depan ikut baris mural (elak tutup rumah)
CARD_TOP = {0: 560, 1: 60, 2: 830}


def e(s):
    return html.escape(s, quote=True)


def load_slides():
    md = (ROOT / "tajuk-slide.md").read_text(encoding="utf-8")
    out = {}
    for sec in re.split(r"\n## (?=\d+\. )", md)[1:]:
        m = re.match(r"\d+\. (\S+) \((\w+)\) · (.+) · (\w+)$", sec.split("\n")[0])
        date, day, topic, pillar = m.groups()
        rows = []
        for line in sec.split("\n"):
            if re.match(r"\| \d \|", line):
                c = [x.strip() for x in line.strip("|").split("|")]
                rows.append({"title": c[1].strip("*"), "text": c[2], "punch": c[3]})
        out[topic] = dict(date=date, day=day, pillar=pillar, slides=rows)
    return out


def remove_logo(m):
    """Tutup logo di langit dengan warna langit sekeliling (interpolasi menegak + blur)."""
    out = m.copy()
    x0, y0, x1, y1 = 900, 70, 2140, 330          # kotak logo dalam koordinat mural
    top = m.crop((x0, y0 - 6, x1, y0 - 4)).resize((x1 - x0, 1))
    bot = m.crop((x0, y1 + 4, x1, y1 + 6)).resize((x1 - x0, 1))
    patch = Image.new("RGB", (x1 - x0, y1 - y0))
    for y in range(y1 - y0):
        t = y / (y1 - y0 - 1)
        patch.paste(Image.blend(top, bot, t), (0, y))
    patch = patch.filter(ImageFilter.GaussianBlur(18))
    mask = Image.new("L", patch.size, 0)
    mask.paste(255, (30, 20, patch.width - 30, patch.height - 20))
    out.paste(patch, (x0, y0), mask.filter(ImageFilter.GaussianBlur(14)))
    return out


def build_backgrounds():
    """Potong latar setiap slide daripada satu jalur mural panjang (bersambung)."""
    src = Image.open(HERE / "assets" / "rumah-asal.webp").convert("RGB")
    h = round(src.height * MW / src.width)
    m = src.resize((MW, h), Image.LANCZOS).crop((0, 0, MW, MH))
    clean = remove_logo(m)          # salinan sambungan tanpa logo (elak logo berulang/terbalik)
    cf = ImageOps.mirror(clean)
    ext = Image.new("RGB", (PAD + 4 * MW, MH))
    ext.paste(cf.crop((MW - PAD, 0, MW, MH)), (0, 0))
    for k in range(4):
        ext.paste(m if k == 0 else (clean if k % 2 == 0 else cf), (PAD + k * MW, 0))
    (HERE / "bg").mkdir(exist_ok=True)
    for r in range(3):
        for c in range(3):
            x0 = round(PAD + c * TW - 33.75)
            for i in range(6):
                tile = ext.crop((x0 + i * W, r * H, x0 + (i + 1) * W, (r + 1) * H))
                tile.save(HERE / "bg" / f"r{r}c{c}-{i+1}.jpg", quality=88)


def cell_of(k):
    """Posting ke-k (1..9) -> (baris, lajur) dalam grid selepas semua 9 dipost."""
    pos = 9 - k
    return pos // 3, pos % 3


LOGO = "../../poster-open-day/brand/logo-primary.svg"
FONT = "../fonts/Montserrat-var.woff2"
BLUE, BLUE2, YEL, INK = "#0B3A9E", "#072A75", "#FFC72C", "#16223F"

CSS = f"""
@font-face{{font-family:M;font-weight:100 900;src:url({FONT}) format('woff2')}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0d0d0d;color:#fff;font-family:M,Inter,sans-serif;padding:32px}}
h1{{font-size:28px;font-weight:900}} h3{{font-size:20px;font-weight:800;margin:38px 0 8px}}
.sub{{color:#aaa;margin:6px 0 18px;font-size:14px;max-width:1000px;line-height:1.6}} .sub b{{color:#fff}}
.post{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background-size:cover;font-family:M,sans-serif}}
.card{{position:absolute;left:90px;width:800px;background:rgba(9,46,130,.86);border-left:16px solid {YEL};
  border-radius:0 30px 30px 0;padding:34px 42px;color:#fff;box-shadow:0 20px 50px rgba(0,0,0,.28);backdrop-filter:blur(6px)}}
.num{{display:inline-block;background:{YEL};color:{BLUE2};font-weight:900;font-size:28px;letter-spacing:2px;padding:6px 16px;border-radius:30px}}
.ct{{margin-top:16px;font-weight:900;font-size:66px;line-height:1.02;text-transform:uppercase;letter-spacing:-1px}}
.cq{{margin-top:14px;font-weight:600;font-size:34px;line-height:1.25;opacity:.95}}
.swipe{{position:absolute;right:80px;bottom:64px;background:{YEL};color:{BLUE2};font-weight:900;font-size:30px;
  letter-spacing:2px;padding:14px 30px;border-radius:40px;box-shadow:0 10px 24px rgba(0,0,0,.25)}}
.wave{{position:absolute;left:0;top:0}}
.box{{position:absolute;left:90px;top:150px;width:900px;background:rgba(255,255,255,.94);border-radius:40px;padding:56px 60px;
  box-shadow:0 24px 60px rgba(0,0,0,.22);color:{INK}}}
.step{{display:inline-block;background:{BLUE};color:#fff;font-weight:800;font-size:28px;letter-spacing:3px;padding:10px 22px;border-radius:30px}}
.bt{{margin-top:24px;font-weight:900;font-size:78px;line-height:1.04;color:{BLUE};letter-spacing:-1.5px}}
.bx{{margin-top:26px;font-weight:500;font-size:42px;line-height:1.4}}
.bp{{display:inline-block;margin-top:30px;background:{YEL};color:{BLUE2};font-weight:900;font-size:32px;letter-spacing:1px;padding:12px 24px;border-radius:12px}}
.box img{{width:320px;display:block;margin-bottom:30px}}
.cta{{display:inline-block;margin-top:32px;background:{BLUE};color:#fff;font-weight:800;font-size:38px;padding:18px 34px;border-radius:50px}}
.foot{{position:absolute;left:90px;bottom:52px;color:#fff;font-weight:800;font-size:28px;letter-spacing:4px}}
.foot span{{color:{YEL};margin-left:16px}} .foot.r{{left:auto;right:90px}}
/* paparan */
.cell{{position:relative;overflow:hidden;flex:none}}
.grid{{display:grid;grid-template-columns:repeat(3,auto);gap:4px;width:max-content;background:#fff;padding:4px}}
.meta{{position:absolute;right:6px;top:6px;background:rgba(13,13,13,.72);font-size:11px;padding:3px 7px;border-radius:4px}}
.meta em{{font-style:normal;color:{YEL};font-weight:800}}
.prof{{display:flex;align-items:center;gap:18px;background:#fff;color:#111;padding:18px 22px;width:max-content;min-width:100%}}
.prof .av{{width:74px;height:74px;border-radius:50%;border:2px solid #ddd;display:flex;align-items:center;justify-content:center}}
.prof .av img{{width:60px}} .prof b{{font-size:18px}} .prof small{{display:block;color:#666;margin-top:4px}}
.strip{{display:flex;gap:6px;margin-top:10px}}
.cap{{font-size:15px;font-weight:800;margin-top:26px}} .cap span{{color:#999;font-weight:500;margin-left:10px;font-size:13px}}
table{{border-collapse:collapse;font-size:13px;margin-top:8px}} td,th{{border:1px solid #333;padding:6px 10px;text-align:left}}
th{{background:#1b1b1b}}
"""


def wave_svg(i):
    """Gelombang biru+kuning merentas slide 2-6 (mula dari 0 di tepi kiri slide 2)."""
    X = (i - 1) * W
    L = 5 * W
    d = (f"M0,{H} C{W*0.25},{H-30} {W*0.4},{H-190} {W*0.9},{H-195} "
         f"S{W*3},{H-150} {W*3.6},{H-210} S{W*4.6},{H-180} {L},{H-200} L{L},{H} Z")
    return (f'<svg class="wave" width="{W}" height="{H}" viewBox="{X} 0 {W} {H}">'
            f'<path d="{d}" fill="{BLUE}"/>'
            f'<path d="{d.split(" L")[0]}" fill="none" stroke="#fff" stroke-width="10" transform="translate(0,-14)"/>'
            f'<path d="{d.split(" L")[0]}" fill="none" stroke="{YEL}" stroke-width="8" transform="translate(0,-2)"/></svg>')


def cover_html(k, info, r, c):
    s = info["slides"][0]
    return (f'<div class="post" style="background-image:url(bg/r{r}c{c}-1.jpg)">'
            f'<div class="card" style="top:{CARD_TOP[r]}px"><span class="num">SIRI {k}/9</span>'
            f'<div class="ct">{e(s["title"])}</div><div class="cq">{e(s["text"])}</div></div>'
            '<div class="swipe">SWIPE ➜</div></div>')


def inner_html(k, info, r, c, i):
    s = info["slides"][i]
    if i < 5:
        body = (f'<div class="box"><span class="step">LANGKAH 0{i}</span><div class="bt">{e(s["title"])}</div>'
                f'<div class="bx">{e(s["text"])}</div><div class="bp">{e(s["punch"])}</div></div>'
                f'<div class="foot{" r" if i == 1 else ""}">BINA IMPIAN EMPIRE<span>{i+1}/6</span></div>')
    else:
        body = (f'<div class="box"><img src="{LOGO}" alt="Bina Impian Empire"><div class="bt">{e(s["title"])}</div>'
                f'<div class="bx">{e(s["text"])}</div><div class="cta">{e(s["punch"])}</div></div>'
                f'<div class="foot">BINA IMPIAN EMPIRE<span>6/6</span></div>')
    return f'<div class="post" style="background-image:url(bg/r{r}c{c}-{i+1}.jpg)">{wave_svg(i)}{body}</div>'


def scaled(inner, s, crop=0.0):
    w = (W - 2 * crop) * s
    return (f'<div class="cell" style="width:{w}px;height:{H*s}px">'
            f'<div style="position:absolute;left:{-crop*s}px;transform:scale({s});transform-origin:0 0;width:{W}px">{inner}</div>')


def main():
    build_backgrounds()
    data = load_slides()
    posts = []
    for k, title in enumerate(ORDER, 1):
        r, c = cell_of(k)
        posts.append((k, title, data[title], r, c))

    G = 0.32
    cells = sorted(posts, key=lambda p: (p[3], p[4]))
    grid = "".join(scaled(cover_html(k, inf, r, c), G, 33.75)
                   + f'<div class="meta"><em>#{k}</em> {e(inf["date"][:5])}</div></div>'
                   for k, t, inf, r, c in cells)
    rows = "".join(f"<tr><td>{k}</td><td>{e(inf['date'])} ({e(inf['day'])})</td><td>{e(t)}</td>"
                   f"<td>baris {r+1}, lajur {c+1}</td></tr>" for k, t, inf, r, c in posts)
    K = 0.25
    strips = "".join(
        f'<div class="cap">#{k} · {e(t)}<span>{e(inf["date"])} · {e(inf["pillar"])}</span></div><div class="strip">'
        + scaled(cover_html(k, inf, r, c), K) + "</div>"
        + "".join(scaled(inner_html(k, inf, r, c, i), K) + "</div>" for i in range(1, 6)) + "</div>"
        for k, t, inf, r, c in posts)
    (HERE / "index.html").write_text(f"""<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>9 Posting Bersambung — Rumah Impian</title>
<style>{CSS}</style></head><body>
<h1>9 POSTING BERSAMBUNG · RUMAH IMPIAN BIE</h1>
<p class="sub">9 muka depan jadi <b>satu gambar rumah besar</b> dalam grid profile. Setiap carousel pula
<b>bersambung dari muka depan ke slide 2–6</b>: pemandangan rumah diteruskan ke kanan, dan gelombang biru-kuning
naik dari sempadan slide 1|2 hingga slide 6.</p>
<h3>1 · Rupa grid profile selepas 9 posting</h3>
<div class="prof"><div class="av"><img src="{LOGO}" alt=""></div><div><b>Bina Impian Empire</b><small>Kontraktor bina rumah atas tanah sendiri</small></div></div>
<div class="grid">{grid}</div>
<h3>2 · Urutan posting (WAJIB ikut urutan, posting #1 dulu)</h3>
<table><tr><th>#</th><th>Tarikh asal</th><th>Tajuk</th><th>Jatuh di grid</th></tr>{rows}</table>
<h3>3 · Setiap carousel: muka depan → slide 2 hingga 6</h3>{strips}
</body></html>""", encoding="utf-8")
    print("siap:", HERE / "index.html")


if __name__ == "__main__":
    main()
