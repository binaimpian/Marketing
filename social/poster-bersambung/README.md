# Poster IG bersambung – January 2027

Setiap post terdiri daripada 3 slide (1080×1350) yang visualnya bersambung bila di-swipe. Slide 1 ada hook (Tajuk Content dari sheet *BIE Design Content Planner → January 2027*), manakala slide 2 dan 3 ialah sambungan visual sahaja.
Warna: biru `#0045c7`, kuning `#f4c70f`. Akaun: @binarumahimpian.

| Tarikh & waktu | Post | Folder |
|---|---|---|
| Jum 01/01, 10:00 AM | Outdoor Unit Aircond Nak Letak Mana Supaya Senang Servis? | `2027-01-01-outdoor-aircond/` |
| Isn 04/01, 10:00 AM | Kenapa Lantai Bilik Air Perlu Dirancang Berbeza Daripada Ruang Lain? | `2027-01-04-lantai-bilik-air/` |
| Sel 05/01, 6:00 PM | Kenapa Perubahan Pelan Perlu Direkod Secara Bertulis? | `2027-01-05-rekod-perubahan-pelan/` |
| Sab 16/01, 10:00 AM | Nak Pasang Water Heater? Paip & Wiring Dah Dirancang? | `2027-01-16-water-heater/` |
| Isn 18/01, 6:00 PM | Owner Nak Datang Site? Aspek Keselamatan Apa Perlu Jaga? | `2027-01-18-keselamatan-ke-site/` |
| Kha 28/01, 10:00 AM | Lampu Outdoor Cantik, Tapi Tahan Hujan Ke? | `2027-01-28-lampu-outdoor/` |
| Jum 29/01, 5:00 PM | Kalau Ada Isu Site, Apa Maklumat Yang Perlu Ada Dalam Update? | `2027-01-29-update-isu-site/` |

Setiap folder: `slide-1.jpg`, `slide-2.jpg` dan `slide-3.jpg` (upload ikut turutan), `preview-penuh.jpg` (gambaran 3 slide bercantum), `poster.html` (hasil jana).

## Edit & render semula
Teks dan ilustrasi ada dalam `posts.js`, gaya dalam `style.css`.
```bash
cd social/poster-bersambung
node build.js posts.js                       # semua post
node build.js posts.js 2027-01-28-lampu-outdoor   # satu post
```
