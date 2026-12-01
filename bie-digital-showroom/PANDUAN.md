# BIE Digital Showroom: Panduan Team Marketing

Laman mini untuk pautan bio Instagram Bina Impian Empire. Ia menggantikan halaman jenis Linktree dengan bilik pameran digital: katalog rumah, kalkulator bajet, Home Readiness Test, galeri projek, proses bina rumah, borang consultation (dihantar melalui WhatsApp), soalan lazim dan pautan media sosial.

- Tiada login, tiada pangkalan data dan tiada langganan berbayar.
- Laman ini tidak menyimpan maklumat pelanggan. Data borang hanya keluar apabila pelanggan menekan **Hantar** dalam WhatsApp.

---

## 1. Fail dalam folder ini

| Fail | Fungsi | Perlu edit? |
|---|---|---|
| `config.js` | **Semua kandungan**: logo, warna, WhatsApp, media sosial, rumah, galeri, proses, FAQ, promosi, analitik | **Ya, edit di sini sahaja** |
| `index.html` | Halaman utama | Tidak (kecuali `og:image`, lihat bahagian 6) |
| `styles.css` | Reka bentuk | Tidak |
| `app.js` | Logik laman | Tidak |
| `assets/` | Logo dan gambar | Tambah gambar di sini |

Untuk semak perubahan di komputer, buka `index.html` terus dalam Chrome atau Safari (klik dua kali).

---

## 2. Sebelum dilancarkan (wajib)

Ada beberapa perkara yang **mesti** diselesaikan sebelum laman dikongsi kepada orang awam:

1. **Sahkan nombor WhatsApp.** `config.js` → `contact.whatsappNumber` kini `60147992354` (014-799 2354, diambil dari poster Open Day v6). Pastikan ini nombor rasmi syarikat.
2. **Isi pautan media sosial** dalam `social` (Instagram, Facebook, TikTok, YouTube, Threads, laman web). Pautan yang kosong akan disembunyikan secara automatik.
3. **Isi alamat pejabat dan pautan Google Maps** dalam `contact`.
4. **Ganti rumah contoh** (`houses`) dengan rekaan sebenar BIE dan tukar `sample: true` kepada `false`.
5. **Ganti galeri** (`projects`) dengan foto projek sebenar dan tetapkan `type: "actual"`.
6. **Cari semua `[[KEMASKINI: ...]]`** dalam `config.js` (Ctrl+F) dan gantikan dengan maklumat rasmi. Teks ini dipaparkan sebagai label kuning di laman supaya mudah dikesan.
7. Selepas semua di atas selesai, tukar `site.demoMode` kepada `false` untuk membuang jalur "Pratonton".

---

## 3. Cara tukar gambar

1. Sediakan gambar dalam format **JPG** atau **WebP**. Saiz yang dicadangkan:
   - Gambar hero: 1600 × 1200 piksel
   - Gambar rumah dan dalaman: 1200 × 900 piksel (nisbah 4:3)
   - Pelan lantai: 1200 × 900 piksel, latar putih
2. Mampatkan setiap gambar supaya kurang daripada **300 KB**, contohnya di https://squoosh.app. Ini penting kerana kebanyakan pengunjung dari Instagram menggunakan data mudah alih.
3. Namakan fail dengan huruf kecil tanpa ruang, contohnya `bie-001-luar.jpg`, dan simpan dalam `assets/rumah/`.
4. Dalam `config.js`, tulis laluan fail tersebut:

```js
{
  ref: "BIE-001",
  name: "Rekaan Seroja",
  sample: false,
  image: "assets/rumah/bie-001-luar.jpg",
  floorPlan: "assets/rumah/bie-001-pelan.jpg",
  interiors: [
    "assets/rumah/bie-001-tamu.jpg",
    "assets/rumah/bie-001-dapur.jpg"
  ],
  ...
}
```

Jika ruang gambar dibiarkan `""`, laman akan memaparkan ilustrasi konsep berlabel "Ilustrasi".

**Gambar hero:** `hero.image: "assets/hero.jpg"`. Tetapkan `imageIsActualProject: true` **hanya** jika foto itu projek sebenar BIE.

**Galeri sebelum & selepas:** isi `beforeImage` (tanah kosong) dan `afterImage` (rumah siap) dengan foto yang diambil dari sudut yang sama.

**Video house tour:** tampal pautan YouTube, TikTok atau Reel dalam `videoUrl`. Butang video hanya muncul jika pautan diisi.

---

## 4. Cara kemas kini maklumat lain

| Apa | Di mana dalam `config.js` |
|---|---|
| Logo | `brand.logo`, `brand.logoOnDark`, `brand.logoMark` |
| Warna jenama | `brand.colors` |
| Tajuk dan teks hero | `hero` |
| Harga rumah | `houses[].price`. Isi **hanya** harga yang sudah disahkan pengurusan, contohnya `"Dari RM 280,000"`. Biarkan `""` untuk memaparkan "Tanya team BIE". |
| Tambah rumah | Salin satu blok `{ ... }` dalam `houses`, tukar `ref` kepada kod baru yang unik |
| Banner promosi | `promo.enabled: true`, kemudian isi `text` dan `ctaLabel` |
| Peringkat proses | `process` |
| Pilihan dalam borang | `form` |
| Soalan lazim | `faq` |

**Peraturan:** edit hanya teks di dalam tanda petik, dan jangan padam koma di hujung baris. Jika laman menjadi kosong selepas diedit, kemungkinan besar ada koma atau tanda petik yang tertinggal. Semak baris terakhir yang anda ubah.

---

## 5. Analitik (Meta Pixel & Google Analytics 4)

Kod tracking sudah tersedia tetapi **dimatikan**. Event yang direkodkan:

| Event | Bila berlaku |
|---|---|
| `catalogue_view` | Pengunjung skrol ke Koleksi Rumah |
| `house_view` | Pengunjung membuka maklumat rumah |
| `budget_planner_complete` | Pengunjung mengira bajet |
| `readiness_test_complete` | Pengunjung menamatkan ujian |
| `consultation_form_complete` | Borang lengkap dan mesej WhatsApp disediakan |
| `whatsapp_click` | Mana-mana butang WhatsApp ditekan (dengan `source`) |
| `social_click` | Pautan media sosial atau Google Maps ditekan |

Untuk mengaktifkannya:

1. Sediakan notis privasi syarikat dan isi `analytics.privacyUrl`.
2. Isi `metaPixelId` dan/atau `ga4MeasurementId`.
3. Tukar `enabled: true`, dan tukar `debug: false`.

Selepas itu, pengunjung akan diminta persetujuan dahulu. Tracking hanya bermula selepas mereka menekan **Setuju**.

Event `whatsapp_click` dan `consultation_form_complete` turut dihantar sebagai event standard **Contact** kepada Meta, jadi ia boleh dijadikan conversion dalam Ads Manager.

---

## 6. Menerbitkan laman (percuma)

### Pilihan A: Netlify Drop (paling mudah, tanpa akaun GitHub)

1. Buka https://app.netlify.com/drop dan daftar akaun percuma.
2. Seret **seluruh folder** `bie-digital-showroom` ke dalam halaman tersebut.
3. Dalam beberapa saat, anda akan menerima pautan seperti `https://nama-rawak.netlify.app`.
4. Pergi ke **Site configuration → Change site name** dan tukar kepada nama yang mudah, contohnya `bie-showroom` → `https://bie-showroom.netlify.app`.
5. Untuk kemas kini kandungan: edit `config.js` di komputer, pergi ke **Deploys**, kemudian seret semula folder tersebut.

### Pilihan B: GitHub Pages (folder ini sudah ada dalam repo `binaimpian/marketing`)

1. GitHub Pages untuk repo peribadi memerlukan pelan berbayar. Jika repo kekal peribadi, buat repo **awam** baharu khusus untuk laman ini, contohnya `bie-showroom`, dan muat naik kandungan folder ini ke dalamnya. Pastikan `index.html` berada di tahap paling atas repo.
2. Pergi ke **Settings → Pages**, pilih **Deploy from a branch**, kemudian pilih `main` dan `/ (root)`, dan tekan **Save**.
3. Pautan anda: `https://NAMA-AKAUN.github.io/bie-showroom/`
4. Untuk kemas kini: edit `config.js` terus di GitHub (ikon pensel), kemudian tekan **Commit changes**. Laman akan dikemas kini dalam 1 hingga 2 minit.

### Pilihan C: Cloudflare Pages

1. Buka https://pages.cloudflare.com, kemudian **Create a project → Direct Upload**.
2. Muat naik folder ini. Anda akan mendapat pautan `https://nama.pages.dev`.

### Domain sendiri (pilihan)

Jika BIE mempunyai domain, contohnya `binaimpian.com.my`, sambungkan subdomain seperti `showroom.binaimpian.com.my` melalui menu **Domain management** (Netlify) atau **Custom domains** (Cloudflare/GitHub). Ikut arahan DNS yang dipaparkan.

### Selepas diterbitkan

- Muat naik gambar 1200 × 630 piksel ke `assets/og-image.jpg`. Dalam `index.html`, buang tanda `<!--` dan `-->` di sekeliling baris `og:image` dan masukkan URL penuh laman anda. Gambar ini akan muncul sebagai pratonton apabila pautan dikongsi di WhatsApp atau Facebook.
- Buka pautan laman di telefon, **di dalam aplikasi Instagram**, dan uji setiap butang WhatsApp.

---

## 7. Letak pautan di bio Instagram

1. Buka Instagram → **Profil** → **Edit profile**.
2. Tekan **Links** → **Add external link**.
3. Tampal URL laman, contohnya `https://bie-showroom.netlify.app`.
4. Isi **Title**, contohnya `BIE Digital Showroom`, kemudian tekan **Done** / ✓.
5. Jika ada beberapa pautan, seret pautan showroom ke **kedudukan pertama**.

**Tip pautan terus ke bahagian tertentu.** Tambah `#nama-bahagian` di hujung URL:

| Pautan | Membuka |
|---|---|
| `.../#koleksi` | Koleksi Rumah |
| `.../#kalkulator` | Kalkulator Bajet |
| `.../#ujian` | Home Readiness Test |
| `.../#consultation` | Borang Consultation |

Contohnya, dalam Story, gunakan sticker **Link** ke `.../#kalkulator` dengan teks "Kira bajet rumah anda".

**Cadangan teks bio:**

```
Bina rumah atas tanah sendiri 🏡
Bukan Sekadar Bina Rumah, Kami Membina Impian Anda.
👇 Lihat koleksi rumah & kira bajet anda
```
