"""9 muka depan: kepingan poster + tajuk penuh dari Google Sheet.

Guna:  python3 build_covers.py   (perlu bg/ daripada build.py)
Hasil: covers.html, kemudian render dengan render_covers.js
"""
import html
import pathlib

from build import ORDER, cell_of

HERE = pathlib.Path(__file__).parent
W, H = 1080, 1350
BLUE, BLUE2, YEL = "#0B3A9E", "#072A75", "#FFC72C"

# seorang ahli team setiap muka depan (orang sama tak bersebelahan dalam grid)
AVATAR = {9: "IMG_1736", 8: "IMG_1824", 7: "IMG_1852", 6: "IMG_1960", 5: "IMG_1848",
          4: "IMG_1760", 3: "IMG_1852", 2: "IMG_1736", 1: "IMG_1822"}

# kedudukan tajuk ikut baris grid (elak logo di atas tengah & rumah di baris tengah)
STYLE = {
    0: "top:520px",          # langit, bawah logo
    1: "top:70px",           # langit atas bumbung
    2: "top:auto;bottom:90px",  # kawasan biru bawah
}


def cover(k, title, r, c):
    dark = r == 2
    return f"""<div class="post" id="p{k}" style="background-image:url(bg/r{r}c{c}-1.jpg)">
<div class="t {'dark' if dark else ''}" style="{STYLE[r]}"><span class="n">SIRI {k}/9</span>
<div class="h">{html.escape(title)}</div>
<div class="av {'avb' if r == 1 else ''}"><img src="avatar/{AVATAR[k]}.png" alt=""></div></div><div class="sw">SWIPE ➜</div></div>"""


CSS = f"""
@font-face{{font-family:M;font-weight:100 900;src:url(../fonts/Montserrat-var.woff2) format('woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{background:#111}}
.post{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background-size:cover;font-family:M,sans-serif;margin-bottom:20px}}
.t{{position:absolute;left:90px;width:900px;background:rgba(255,255,255,.88);border-radius:34px;padding:34px 44px 40px;
  box-shadow:0 18px 44px rgba(7,42,117,.25);border-bottom:12px solid {YEL}}}
.t.dark{{background:rgba(7,42,117,.55);box-shadow:none;border-bottom:0;border-left:14px solid {YEL};border-radius:0 30px 30px 0}}
.n{{display:inline-block;background:{BLUE};color:#fff;font-weight:800;font-size:28px;letter-spacing:3px;padding:8px 18px;border-radius:30px}}
.dark .n{{background:{YEL};color:{BLUE2}}}
.h{{margin-top:18px;font-weight:900;font-size:62px;line-height:1.08;color:{BLUE};letter-spacing:-1px}}
.dark .h{{color:#fff}}
.av{{position:absolute;right:-6px;top:-158px;width:220px;height:220px;border-radius:50%;overflow:hidden;
  background:radial-gradient(circle at 50% 35%,#ffffff,#d6e6fb);border:9px solid #fff;outline:7px solid {YEL};
  box-shadow:0 14px 30px rgba(7,42,117,.35)}}
.av.avb{{top:auto;bottom:-170px}}
.av img{{width:100%;height:100%;object-fit:cover}}
.sw{{position:absolute;right:80px;bottom:30px;background:{YEL};color:{BLUE2};font-weight:900;font-size:26px;letter-spacing:2px;
  padding:10px 24px;border-radius:30px}}
"""


def main():
    body = "".join(cover(k, t, *cell_of(k)) for k, t in enumerate(ORDER, 1))
    (HERE / "covers.html").write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>",
                                      encoding="utf-8")
    print("covers.html")


if __name__ == "__main__":
    main()
