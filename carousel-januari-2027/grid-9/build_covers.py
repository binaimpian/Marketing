"""9 muka depan meriah: kepingan poster + tajuk dari sheet + confetti bersambung.

Confetti, reben dan bintang dijana dalam koordinat MURAL (satu kanvas besar), jadi
kepingan yang jatuh pada sempadan petak bersambung ke posting sebelah dalam grid.
Setiap kad tajuk guna gaya berbeza supaya grid tak nampak berulang.

Guna:  python3 build_covers.py   -> covers.html   (perlu bg/ daripada build.py)
"""
import html
import math
import pathlib
import random

from build import ORDER, cell_of

HERE = pathlib.Path(__file__).parent
W, H = 1080, 1350
TW = 1012.5
BLUE, BLUE2, YEL, RED, WHITE = "#0B3A9E", "#072A75", "#FFC72C", "#E63946", "#FFFFFF"
CONF = [YEL, BLUE, RED, WHITE, "#2EC4B6", "#FF8FAB", YEL, BLUE]

ICON = {1: "❄️", 2: "🚪", 3: "🚗", 4: "💧", 5: "📏", 6: "🍳", 7: "📐", 8: "☀️", 9: "🛠️"}
SHORT = {1: "AIRCOND", 2: "PINTU", 3: "GATE", 4: "TANGKI AIR", 5: "TANDA ARAS",
         6: "DAPUR", 7: "DRAWING", 8: "SOLAR", 9: "SEPTIK"}

# gaya kad + kedudukan (atas) ikut nombor siri
LAYOUT = {
    9: ("sticker", "top:430px;left:80px;transform:rotate(-4deg)"),
    8: ("ribbon", "top:470px;left:60px;transform:rotate(2deg)"),
    7: ("bubble", "top:420px;left:110px;transform:rotate(-1.5deg)"),
    6: ("ribbon2", "top:70px;left:60px;transform:rotate(-2deg)"),
    5: ("pill", "top:60px;left:150px;transform:rotate(2.5deg)"),
    4: ("bubble", "top:70px;left:90px;transform:rotate(1.5deg)"),
    3: ("glass", "bottom:110px;left:70px;transform:rotate(-2deg)"),
    2: ("ribbon", "bottom:120px;left:60px;transform:rotate(-1.5deg)"),
    1: ("sticker", "bottom:110px;left:80px;transform:rotate(2.5deg)"),
}
EXTRA = {1: "MULA DI SINI!", 5: "WAJIB TAHU", 8: "BARU!", 3: "TIPS!", 7: "PRO TIP"}


def e(s):
    return html.escape(s, quote=True)


def star(cx, cy, r1, r2, n=12, rot=0):
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n + rot
        pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
    return " ".join(pts)


def confetti_layer():
    """Satu lapisan confetti untuk seluruh mural 3038x4050."""
    rnd = random.Random(21)
    parts = []
    # reben berlingkar merentas sempadan petak (baris atas & bawah)
    for y0, col, ph in ((300, YEL, 0), (1180, RED, 1.3), (3020, WHITE, .6), (3200, YEL, 2.1)):
        pts = [(x, y0 + 60 * math.sin(x / 140 + ph) + 25 * math.sin(x / 47)) for x in range(-40, 3100, 12)]
        d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="9" stroke-linecap="round" opacity=".9"/>')
    # kepingan confetti
    for _ in range(700):
        x, y = rnd.uniform(-40, 3080), rnd.uniform(0, 4050)
        if 200 < x < 2900 and 1700 < y < 2760 and rnd.random() < .85:
            continue  # kurangkan atas rumah
        col = rnd.choice(CONF)
        rot = rnd.uniform(0, 360)
        kind = rnd.random()
        if kind < .5:
            w, h = rnd.uniform(20, 38), rnd.uniform(9, 16)
            parts.append(f'<rect x="{x-w/2:.0f}" y="{y-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="2" fill="{col}" '
                         f'transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
        elif kind < .75:
            parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(7,13):.0f}" fill="{col}"/>')
        elif kind < .92:
            s = rnd.uniform(14, 24)
            parts.append(f'<path d="M{x-s:.0f},{y:.0f} q{s/2:.0f},{-s:.0f} {s:.0f},0 t{s:.0f},0" fill="none" stroke="{col}" '
                         f'stroke-width="5" stroke-linecap="round" transform="rotate({rot:.0f} {x:.0f} {y:.0f})"/>')
        else:
            parts.append(f'<polygon points="{star(x, y, 22, 9, 5, rot)}" fill="{YEL}"/>')
    # kilauan berhampiran cahaya matahari
    for x, y, r in ((1400, 900, 40), (1700, 1180, 28), (1150, 1250, 22), (1900, 760, 24), (520, 980, 20), (2600, 1050, 30)):
        parts.append(f'<path d="M{x},{y-r} Q{x},{y} {x+r},{y} Q{x},{y} {x},{y+r} Q{x},{y} {x-r},{y} Q{x},{y} {x},{y-r} Z" fill="#fff" opacity=".95"/>')
    return "".join(parts)


CONFETTI = confetti_layer()


def cover(k, title):
    r, c = cell_of(k)
    vx, vy = c * TW - 33.75, r * H
    style, pos = LAYOUT[k]
    extra = (f'<div class="burst"><svg viewBox="-100 -100 200 200"><polygon points="{star(0,0,98,78,16)}" fill="{RED}"/></svg>'
             f'<span>{e(EXTRA[k])}</span></div>') if k in EXTRA else ""
    low = " low" if r == 2 else ""
    card = (f'<div class="card {style}{low}" style="{pos}">'
            f'<div class="ic">{ICON[k]}</div>'
            f'<div class="tag"><i class="ti">{ICON[k]}</i><b>SIRI {k}/9</b> · {e(SHORT[k])}</div>'
            f'<div class="h">{e(title)}</div>{extra}</div>')
    return (f'<div class="post" id="p{k}" style="background-image:url(bg/r{r}c{c}-1.jpg)">'
            f'<svg class="conf" width="{W}" height="{H}" viewBox="{vx} {vy} {W} {H}">{CONFETTI}</svg>'
            f'{card}<div class="sw">SWIPE ➜</div></div>')


CSS = f"""
@font-face{{font-family:M;font-weight:100 900;src:url(../fonts/Montserrat-var.woff2) format('woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{background:#111}}
.post{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background-size:cover;font-family:M,sans-serif;margin-bottom:20px}}
.conf{{position:absolute;left:0;top:0}}
.card{{position:absolute;width:860px;padding:40px 46px 44px;color:{BLUE};filter:drop-shadow(0 18px 30px rgba(7,42,117,.30))}}
.card .h{{margin-top:14px;font-weight:900;font-size:60px;line-height:1.08;letter-spacing:-1px}}
.tag{{font-weight:700;font-size:26px;letter-spacing:3px;color:{BLUE2};opacity:.85}} .tag b{{font-weight:900}}
.ic{{position:absolute;right:-26px;top:-46px;width:128px;height:128px;border-radius:50%;background:#fff;border:8px solid {YEL};
  display:flex;align-items:center;justify-content:center;font-size:66px;font-family:'Noto Color Emoji';transform:rotate(8deg)}}
/* sticker: kad putih + pita pelekat */
.sticker{{background:#fff;border-radius:26px}}
.sticker::before{{content:"";position:absolute;left:50%;top:-22px;width:190px;height:48px;margin-left:-95px;background:rgba(255,199,44,.85);transform:rotate(-3deg)}}
/* reben kuning bertakik */
.ribbon{{background:{YEL};clip-path:polygon(0 0,100% 0,96% 50%,100% 100%,0 100%,4% 50%);padding-left:76px;padding-right:90px}}
.ribbon .tag{{color:{BLUE2}}}
.ribbon .ic{{right:auto;left:auto;position:relative;top:auto;display:none}}
/* reben biru */
.ribbon2{{background:{BLUE};color:#fff;clip-path:polygon(0 0,100% 0,96% 50%,100% 100%,0 100%,4% 50%);padding-left:76px;padding-right:90px}}
.ribbon2 .tag{{color:{YEL}}} .ribbon2 .ic{{display:none}}
/* belon cakap */
.bubble{{background:#fff;border-radius:46px}}
.bubble::after{{content:"";position:absolute;left:90px;bottom:-48px;border:26px solid transparent;border-top:30px solid #fff;border-left:30px solid #fff}}
/* pil kecil (siri tengah, elak tutup bumbung) */
.pill{{background:#fff;border-radius:60px;width:740px;padding:30px 44px 34px;border:6px solid {YEL}}}
.pill .h{{font-size:50px}}
/* kaca biru (atas kawasan biru) */
.glass{{background:rgba(255,255,255,.12);border:4px solid rgba(255,255,255,.55);border-radius:30px;color:#fff;backdrop-filter:blur(4px)}}
.glass .tag{{color:{YEL}}}
.burst{{position:absolute;right:-60px;bottom:-128px;width:180px;height:180px;transform:rotate(-12deg)}}
.burst svg{{width:100%;height:100%}} .burst span{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;
  color:#fff;font-weight:900;font-size:27px;line-height:1.05;padding:30px}}
.ribbon .burst,.ribbon2 .burst{{display:none}}
.low .burst{{bottom:auto;right:auto;top:-120px;left:-56px;transform:rotate(-14deg)}}
.ti{{display:none;font-style:normal;font-family:'Noto Color Emoji';margin-right:14px;font-size:44px;vertical-align:-6px}} .ribbon .ti,.ribbon2 .ti{{display:inline}}
.sw{{position:absolute;right:80px;bottom:30px;background:{YEL};color:{BLUE2};font-weight:900;font-size:26px;letter-spacing:2px;
  padding:10px 24px;border-radius:30px;box-shadow:0 6px 14px rgba(0,0,0,.25)}}
"""


def main():
    body = "".join(cover(k, t) for k, t in enumerate(ORDER, 1))
    (HERE / "covers.html").write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>",
                                      encoding="utf-8")
    print("covers.html")


if __name__ == "__main__":
    main()
