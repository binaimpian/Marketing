# Rough Thumbnail Reels — 24–31 Disember 2026

Sumber: Google Sheet *BIE Design Content Planner*, tab **Monitor Video TikTok**, baris 49–55.
Pratonton semua: `00-semua-rough.jpg` · Satu fail setiap video: `rough-YYYY-MM-DD.png` (1080×1920).

| Tarikh | Video | Hook utama | Teks kecil | Hook alternatif | Frame dicadang |
|---|---|---|---|---|---|
| Kha 24/12 12:00 | Rumah cantik hitam putih — Rantau Panjang 4 | **Rumah hitam putih ni… berapa harga?** | 1,278 kps · 3 bilik · Klang | Tuan rumah design sendiri, ni hasilnya<br>Hitam putih tak pernah gagal | Fasad penuh rumah hitam putih, sudut 3/4 depan, langit cerah |
| Jum 25/12 11:00 | Info binaan rumah — KG Perepat 3 | **5 bilik atas tanah sendiri. Ni info penuh dia** | 40×50 kaki · 1,608 kps · 3 bilik air | Rumah 5 bilik: apa yang tuan rumah minta?<br>Keluarga besar? Tengok susun atur ni | Rumah coklat dari depan (kolaj 3 pandangan pun boleh) |
| Sab 26/12 12:00 | Hiburan team — Sempat main begininya | **Team kontraktor bila klien tak tengok 😂** | — | Rehat 5 minit je bos…<br>Ni la kerja sebenar team kami 🙂‍↔️ | Muka staf paling ekspresif / gelak, close-up |
| Isn 28/12 11:00 | Site inspection bersama tuan rumah — Part 1 | **Jangan terima kunci sebelum check benda ni** | Inspection bersama tuan rumah · PART 1 | Ni cara kami inspect rumah dengan tuan rumah<br>Jarang kontraktor tunjuk video macam ni | Staf & tuan rumah tunjuk/periksa dinding atau sudut rumah |
| Sel 29/12 12:00 | Saiz bilik air untuk basuh cadar & langsir | **Saiz bilik air yang ramai menyesal tak besarkan** | Cukup ke nak basuh cadar & langsir? | Bilik air kecil = sakit pinggang basuh cadar<br>Keluarga besar, bilik air kena saiz ni | Bilik air luas, staf berdiri tunjuk keluasan (wide shot) |
| Rab 30/12 11:00 | Inspection bersama tuan rumah — Part 2 | **Benda ni ramai tuan rumah terlepas pandang** | Inspection bersama tuan rumah · PART 2 | Part 2: kali ni kami check bahagian ni<br>Check ni dulu sebelum pindah masuk | Close-up tangan periksa kemasan (jubin / pintu / tingkap) |
| Kha 31/12 12:00 | Rumah siap custom — Rantau Panjang 3 | **Tanah lebar 20 kaki je. Muat 3 bilik?** | 20×51.5 kaki · 1,030 kps · 2 bilik air | Tanah sempit memanjang? Boleh bina macam ni<br>Tanah kecil bukan alasan | Rumah dari depan, nampak lebar sempit & panjang (drone kalau ada) |

## Nota reka
- Kotak berjalur kelabu = tempat letak frame dari video. Ganti dengan screenshot HD tanpa watermark.
- Garis merah putus-putus = kawasan yang nampak di grid profil IG (3:4). Semua teks penting dah dalam kawasan ni.
- Perkataan berlatar kuning = kata kunci hook. Maksimum 6–8 perkataan supaya boleh dibaca dalam 1 saat.
- Part 1 & Part 2 inspection guna lencana PART yang sama, supaya nampak sebagai siri di grid.
- Hook 28/12 & 30/12 dipadankan dengan tajuk inspection; sahkan isi video memang tunjuk benda yang patut diperiksa sebelum terima kunci.

Edit hook dalam `data.js`, kemudian:

```bash
node render.js && python3 sheet.py
```
