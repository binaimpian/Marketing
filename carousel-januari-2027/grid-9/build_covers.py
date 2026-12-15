"""9 muka depan: kepingan poster + tajuk dari sheet + team berinteraksi antara posting.

Setiap muka depan ada SEORANG ahli team (separuh badan, team/*.png). Mereka disusun
supaya nampak berbual merentas sempadan posting dalam grid (seorang tunjuk ke posting
sebelah, orang di sebelah beri reaksi), dengan belon cakap tulisan tangan.
Kedudukan tajuk dan gaya font berbeza untuk setiap posting.

Guna:  python3 build_covers.py   -> covers.html   (perlu bg/ daripada build.py)
"""
import html
import pathlib

from PIL import Image

from build import ORDER, cell_of

HERE = pathlib.Path(__file__).parent
W, H = 1080, 1350
VIS_L, VIS_R = 34, 1046          # kawasan yang nampak dalam grid IG
BLUE, BLUE2, YEL, WHITE = "#0B3A9E", "#072A75", "#FFC72C", "#FFFFFF"

# k: (gambar, flip, sisi, tinggi orang, belon cakap, gaya tajuk, posisi tajuk)
#   gambar asal: IMG_1960 & IMG_1824 tunjuk ke KIRI; flip=True -> tunjuk ke KANAN
CFG = {
    9: ("IMG_1960", True,  "r", 600, "Psst, dah tengok sebelah?", "bebas",    "left:80px;top:150px;width:560px"),
    8: ("IMG_1848", False, "l", 560, "Wah, tak sangka!",          "playfair", "right:60px;top:300px;width:470px"),
    7: ("IMG_1852", False, "r", 640, "Kan? Penting tu!",          "band",     "left:70px;top:330px;width:580px"),
    6: ("IMG_1760", False, "l", 620, "Patutlah!",                 "marker",   "right:60px;top:60px;width:600px"),
    5: ("IMG_1824", True,  "r", 560, "Nak tahu? Swipe!",          "pill",     "left:70px;top:60px;width:620px"),
    4: ("IMG_1736", False, "l", 620, "Oh, macam tu rupanya!",     "italic",   "right:60px;top:70px;width:560px"),
    3: ("IMG_1852", False, "r", 640, "Dah! Best gila.",           "bebasy",   "left:70px;bottom:110px;width:560px"),
    2: ("IMG_1960", False, "l", 600, "Kau dah baca yang tu?",     "oswald",   "right:70px;bottom:130px;width:540px"),
    1: ("IMG_1822", False, "r", 640, "Siri 1, mula sini!",        "first",    "left:70px;bottom:120px;width:560px"),
}


def e(s):
    return html.escape(s, quote=True)


def head_x(name):
    """Pecahan x tengah kepala dalam gambar separuh badan."""
    im = Image.open(HERE / "team" / f"{name}.png")
    a = im.split()[3]
    band = a.crop((0, 0, im.width, 160))
    cols = [x for x in range(im.width) if band.crop((x, 0, x + 1, 160)).getextrema()[1] > 128]
    return (cols[0] + cols[-1]) / 2 / im.width, im.width / im.height


def person(k):
    name, flip, side, ph, say, _, _ = CFG[k]
    hx, ratio = head_x(name)
    if flip:
        hx = 1 - hx
    pw = ph * ratio
    left = VIS_L + 6 if side == "l" else VIS_R - 6 - pw
    head = left + hx * pw
    bw = 380
    bl = min(max(head - bw / 2, VIS_L + 20), VIS_R - 20 - bw)
    tail = head - bl
    return (f'<img class="ppl{" flip" if flip else ""}" src="team/{name}.png" style="left:{left:.0f}px;height:{ph}px" alt="">'
            f'<div class="say" style="left:{bl:.0f}px;bottom:{ph + 36}px;width:{bw}px">{e(say)}'
            f'<i style="left:{tail - 18:.0f}px"></i></div>')


def title(k, text):
    _, _, side, _, _, style, pos = CFG[k]
    return (f'<div class="tt {style}" style="{pos}"><span class="tag">SIRI {k}/9</span>'
            f'<div class="h">{e(text)}</div></div>')


def cover(k, text):
    r, c = cell_of(k)
    side = CFG[k][2]
    sw = "right:80px" if side == "l" else "left:80px"
    return (f'<div class="post" id="p{k}" style="background-image:url(bg/r{r}c{c}-1.jpg)">'
            f'{person(k)}{title(k, text)}<div class="sw" style="{sw}">SWIPE ➜</div></div>')


F = "../fonts/"
CSS = f"""
@font-face{{font-family:M;font-weight:100 900;src:url({F}Montserrat-var.woff2)}}
@font-face{{font-family:Bebas;src:url({F}BebasNeue-normal.woff2)}}
@font-face{{font-family:Anton;src:url({F}Anton-400.woff2)}}
@font-face{{font-family:Oswald;font-weight:200 700;src:url({F}Oswald-700.woff2)}}
@font-face{{font-family:Play;font-weight:400 900;src:url({F}PlayfairDisplay-normal.woff2)}}
@font-face{{font-family:Play;font-style:italic;font-weight:400 900;src:url({F}PlayfairDisplay-italic.woff2)}}
@font-face{{font-family:Caveat;font-weight:400 700;src:url({F}Caveat-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{background:#111}}
.post{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background-size:cover;font-family:M,sans-serif;margin-bottom:20px}}
.ppl{{position:absolute;bottom:0;filter:drop-shadow(0 16px 28px rgba(7,42,117,.45))}} .ppl.flip{{transform:scaleX(-1)}}
.say{{position:absolute;background:#fff;border-radius:40px;padding:18px 28px;font:700 48px/1.05 Caveat,cursive;color:{BLUE2};
  text-align:center;box-shadow:0 12px 26px rgba(0,0,0,.22);border:4px solid {YEL}}}
.say i{{position:absolute;bottom:-30px;width:0;height:0;border-left:18px solid transparent;border-right:18px solid transparent;border-top:30px solid #fff}}
.tt{{position:absolute}} .tag{{display:inline-block;font:800 26px M;letter-spacing:3px;padding:7px 16px;border-radius:30px;background:{YEL};color:{BLUE2}}}
.h{{margin-top:16px}}
/* 9: Bebas besar putih */
.bebas .h{{font:118px/0.95 Bebas;color:#fff;text-shadow:0 6px 0 {BLUE2},0 12px 30px rgba(7,42,117,.5)}}
/* 8: Playfair atas kad putih */
.playfair{{background:#fff;border-radius:28px;padding:30px 36px;box-shadow:0 18px 40px rgba(7,42,117,.25)}}
.playfair .h{{font:900 56px/1.05 Play;color:{BLUE}}} .playfair .tag{{background:{BLUE};color:#fff}}
/* 7: Oswald dalam jalur biru senget */
.band .h{{font:700 64px/1.12 Oswald;text-transform:uppercase;color:#fff}}
.band{{background:{BLUE};padding:30px 38px 36px;transform:rotate(-3deg);box-shadow:14px 14px 0 {YEL}}}
/* 6: Anton dengan stabilo kuning */
.marker{{text-align:right}} .marker .h{{font:66px/1.25 Anton;color:{BLUE2};text-transform:uppercase}}
.marker .h{{display:inline;background:{YEL};box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:0 14px;line-height:1.42}}
.marker .tag{{background:{BLUE};color:#fff;margin-bottom:14px}}
/* 5: pil Montserrat */
.pill{{background:#fff;border-radius:70px;padding:28px 44px 32px;border:6px solid {BLUE}}}
.pill .h{{font:900 48px/1.08 M;color:{BLUE}}}
/* 4: Playfair italic dalam kad biru */
.italic{{background:rgba(7,42,117,.82);border-radius:0 0 0 60px;padding:30px 36px 38px;border-top:10px solid {YEL}}}
.italic .h{{font:italic 900 58px/1.08 Play;color:#fff}}
/* 3: Bebas kuning atas biru */
.bebasy .h{{font:104px/0.95 Bebas;color:{YEL};text-shadow:0 6px 18px rgba(0,0,0,.35)}} .bebasy .tag{{background:#fff}}
/* 2: Oswald putih bergaris */
.oswald{{border-left:12px solid {YEL};padding-left:28px}} .oswald .h{{font:700 60px/1.1 Oswald;color:#fff;text-transform:uppercase}}
/* 1: nombor besar + Montserrat */
.first .tag{{font-size:30px}}
.first .h{{font:900 56px/1.08 M;color:#fff}}
.first::before{{content:"01";position:absolute;right:-10px;top:-150px;font:900 220px/1 M;color:rgba(255,199,44,.35)}}
.sw{{position:absolute;bottom:34px;background:{YEL};color:{BLUE2};font:900 26px M;letter-spacing:2px;padding:10px 24px;border-radius:30px;
  box-shadow:0 6px 14px rgba(0,0,0,.25)}}
"""


def main():
    body = "".join(cover(k, t) for k, t in enumerate(ORDER, 1))
    (HERE / "covers.html").write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>",
                                      encoding="utf-8")
    print("covers.html")


if __name__ == "__main__":
    main()
