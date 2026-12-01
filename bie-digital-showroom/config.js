/* =====================================================================
   BIE DIGITAL SHOWROOM — FAIL TETAPAN (CONFIG)
   ---------------------------------------------------------------------
   Ini SATU-SATUNYA fail yang perlu diedit oleh team marketing.
   Anda tidak perlu sentuh app.js atau styles.css.

   Peraturan mudah:
   1. Edit hanya teks di dalam tanda petik "..." .
   2. Jangan padam koma (,) di hujung baris.
   3. Biarkan "" (kosong) jika maklumat belum ada — bahagian itu akan
      disembunyikan secara automatik (contoh: pautan TikTok).
   4. Teks [[KEMASKINI: ...]] ialah ruang kosong yang perlu diganti dengan
      maklumat rasmi BIE. Ia dipaparkan sebagai label kuning supaya mudah
      dikesan.
   5. Selepas edit, buka index.html dalam browser untuk semak.
   ===================================================================== */

window.BIE_CONFIG = {

  /* -------------------------------------------------------------------
     1. JENAMA (LOGO & WARNA)
     Untuk tukar logo: letak fail baru dalam folder assets/ dan tukar
     nama fail di bawah. Format SVG atau PNG.
     ------------------------------------------------------------------- */
  brand: {
    companyName: "Bina Impian Empire Sdn Bhd",
    displayName: "Bina Impian Empire",
    shortName: "BIE",
    tagline: "Bukan Sekadar Bina Rumah, Kami Membina Impian Anda.",
    logo: "assets/logo-primary.svg",       // logo penuh (latar cerah)
    logoOnDark: "assets/logo-on-dark.svg", // logo penuh (latar gelap, footer)
    logoMark: "assets/logo-mark.svg",      // ikon rumah sahaja (header)
    colors: {
      primary: "#203a68",    // biru BIE
      secondary: "#c1925a",  // emas BIE
      accent: "#f4e5a8",     // kuning lembut
      background: "#fbf9f5"  // putih hangat
    }
  },

  /* -------------------------------------------------------------------
     2. MOD PRATONTON
     demoMode: true  → papar jalur "data contoh" di atas laman.
     Tukar kepada false SELEPAS semua rumah, gambar dan maklumat contoh
     diganti dengan data sebenar BIE.
     ------------------------------------------------------------------- */
  site: {
    demoMode: true,
    demoNotice: "Pratonton: rumah, gambar dan spesifikasi dalam laman ini ialah contoh untuk demonstrasi, bukan projek sebenar BIE."
  },

  /* -------------------------------------------------------------------
     3. MAKLUMAT HUBUNGAN
     whatsappNumber: format antarabangsa, nombor sahaja, tanpa + atau -.
       Contoh: 014-799 2354  →  "60147992354"
     ⚠ SAHKAN: nombor ini diambil daripada poster Open Day BIE (v6).
       Pastikan ia nombor WhatsApp rasmi syarikat sebelum laman dilancarkan.
     ------------------------------------------------------------------- */
  contact: {
    whatsappNumber: "60147992354",
    whatsappDisplay: "014-799 2354",
    defaultWhatsappMessage: "Hi BIE, saya berminat untuk mendapatkan maklumat lanjut mengenai pembinaan rumah atas tanah sendiri.",
    officeAddress: "",   // cth: "No. 1, Jalan ..., 43000 Kajang, Selangor"
    googleMapsUrl: "",   // pautan "Share" dari Google Maps, cth: "https://maps.app.goo.gl/xxxx"
    email: "",           // cth: "info@binaimpian.com.my"
    businessHours: ""    // cth: "Isnin – Sabtu, 9:00 pagi – 6:00 petang"
  },

  /* -------------------------------------------------------------------
     4. MEDIA SOSIAL
     Tampal pautan penuh (bermula https://). Biarkan "" jika tiada —
     butang itu tidak akan dipaparkan.
     ------------------------------------------------------------------- */
  social: {
    instagram: "",  // cth: "https://www.instagram.com/namaakaun"
    facebook: "",   // cth: "https://www.facebook.com/namapage"
    tiktok: "",     // cth: "https://www.tiktok.com/@namaakaun"
    youtube: "",    // cth: "https://www.youtube.com/@namasaluran"
    threads: "",    // cth: "https://www.threads.net/@namaakaun"
    website: ""     // cth: "https://www.binaimpian.com.my"
  },

  /* -------------------------------------------------------------------
     5. BANNER PROMOSI (pilihan)
     enabled: true untuk papar jalur promosi di bawah hero.
     target: bahagian yang dibuka bila butang ditekan
       ("koleksi", "kalkulator", "ujian", "projek", "proses", "consultation")
     ------------------------------------------------------------------- */
  promo: {
    enabled: false,
    label: "Promosi",
    text: "Contoh: Sesi consultation percuma sepanjang bulan Disember.",
    ctaLabel: "Tempah Slot",
    target: "consultation"
  },

  /* -------------------------------------------------------------------
     6. HERO (bahagian paling atas)
     image: "" → guna ilustrasi konsep. Untuk guna foto sebenar:
       letak foto dalam assets/ dan tulis, cth: "assets/hero.jpg"
       Saiz cadangan: 1600 × 1200 piksel, format JPG/WebP, < 400KB.
     imageIsActualProject: true hanya jika foto itu projek sebenar BIE.
     ------------------------------------------------------------------- */
  hero: {
    eyebrow: "Bina rumah atas tanah sendiri",
    headline: "Rumah Impian Anda Bermula Di Sini.",
    subheadline: "Rancang, terokai dan bina rumah impian anda di atas tanah sendiri bersama Bina Impian Empire.",
    primaryCta: "Mulakan Perancangan Anda",
    secondaryCta: "Terokai Koleksi Rumah",
    image: "",
    imageAlt: "Ilustrasi rumah banglo moden setingkat",
    imageIsActualProject: false,
    highlights: [
      "Atas tanah anda sendiri",
      "Rancang terus dari telefon",
      "Bincang dengan team BIE melalui WhatsApp"
    ]
  },

  /* -------------------------------------------------------------------
     7. KOLEKSI RUMAH (KATALOG)
     Setiap { ... } ialah satu rumah. Salin satu blok untuk tambah rumah.
     - ref:       kod rujukan unik (dipakai dalam mesej WhatsApp)
     - sample:    true = data contoh (label "CONTOH" dipaparkan).
                  Tukar false hanya untuk projek sebenar BIE.
     - price:     "" jika harga belum disahkan. Isi HANYA harga yang sudah
                  disahkan oleh pengurusan, cth: "Dari RM 280,000"
     - image:     foto luaran, cth: "assets/rumah/bie-001-luar.jpg"
                  ("" = ilustrasi konsep)
     - floorPlan: gambar pelan lantai ("" = pelan ilustrasi)
     - interiors: senarai foto dalaman, cth:
                  ["assets/rumah/bie-001-tamu.jpg", "assets/rumah/bie-001-dapur.jpg"]
                  ([] kosong = ilustrasi dalaman)
     - art:       tetapan ilustrasi (abaikan bila foto sebenar dimasukkan)
     ------------------------------------------------------------------- */
  houses: [
    {
      ref: "CONTOH-01",
      name: "Rekaan Contoh Seroja",
      sample: true,
      concept: "Moden Kontemporari",
      sizeSqft: 1650,
      bedrooms: 3,
      bathrooms: 2,
      storeys: 1,
      location: "Selangor (contoh)",
      price: "",
      summary: "Banglo setingkat dengan bumbung rata, tingkap besar dan ruang tamu terbuka yang bersambung ke dapur.",
      image: "", floorPlan: "", interiors: [],
      art: { roof: "flat", storeys: 1, wall: "#f5f2ec", tone: "day" }
    },
    {
      ref: "CONTOH-02",
      name: "Rekaan Contoh Kemboja",
      sample: true,
      concept: "Minimalis Tropika",
      sizeSqft: 2100,
      bedrooms: 4,
      bathrooms: 3,
      storeys: 1,
      location: "Negeri Sembilan (contoh)",
      price: "",
      summary: "Bumbung condong sehala, kisi kayu dan anjung luas untuk pengudaraan semula jadi.",
      image: "", floorPlan: "", interiors: [],
      art: { roof: "skillion", storeys: 1, wall: "#efe9df", tone: "dusk" }
    },
    {
      ref: "CONTOH-03",
      name: "Rekaan Contoh Melur",
      sample: true,
      concept: "Moden Klasik",
      sizeSqft: 1350,
      bedrooms: 3,
      bathrooms: 2,
      storeys: 1,
      location: "Perak (contoh)",
      price: "",
      summary: "Rumah setingkat padat dengan bumbung limas dan susun atur yang mudah dijaga.",
      image: "", floorPlan: "", interiors: [],
      art: { roof: "hip", storeys: 1, wall: "#f7f4ee", tone: "day" }
    },
    {
      ref: "CONTOH-04",
      name: "Rekaan Contoh Cempaka",
      sample: true,
      concept: "Moden Kontemporari",
      sizeSqft: 2800,
      bedrooms: 5,
      bathrooms: 4,
      storeys: 2,
      location: "Johor (contoh)",
      price: "",
      summary: "Dua tingkat dengan blok atas yang menjulur, balkoni dan ruang keluarga di tingkat atas.",
      image: "", floorPlan: "", interiors: [],
      art: { roof: "flat", storeys: 2, wall: "#f2efe9", tone: "dusk" }
    },
    {
      ref: "CONTOH-05",
      name: "Rekaan Contoh Tanjung",
      sample: true,
      concept: "Inspirasi Melayu Moden",
      sizeSqft: 1900,
      bedrooms: 4,
      bathrooms: 3,
      storeys: 1,
      location: "Kelantan (contoh)",
      price: "",
      summary: "Bumbung panjang bercerun tinggi dan serambi hadapan, diolah dengan bahan dan garisan moden.",
      image: "", floorPlan: "", interiors: [],
      art: { roof: "gable", storeys: 1, wall: "#f6f0e4", tone: "day" }
    },
    {
      ref: "CONTOH-06",
      name: "Rekaan Contoh Kenanga",
      sample: true,
      concept: "Minimalis Tropika",
      sizeSqft: 3200,
      bedrooms: 6,
      bathrooms: 5,
      storeys: 2,
      location: "Pahang (contoh)",
      price: "",
      summary: "Rumah keluarga besar dua tingkat dengan teres terlindung dan halaman dalam.",
      image: "", floorPlan: "", interiors: [],
      art: { roof: "skillion", storeys: 2, wall: "#eee8dd", tone: "day" }
    }
  ],

  /* -------------------------------------------------------------------
     8. GALERI PROJEK SIAP
     type: "actual" = foto projek sebenar BIE (label "Foto Projek Sebenar")
           "render" = render / ilustrasi konsep (label "Render Konsep")
     Biarkan ruang foto contoh sehingga foto sebenar dibekalkan.
     beforeImage / afterImage: untuk slider sebelum & selepas.
     videoUrl: pautan YouTube / TikTok / Instagram Reel ("" = sembunyi)
     ------------------------------------------------------------------- */
  projects: [
    {
      title: "Ruang Foto Projek 1",
      sample: true,
      type: "render",
      location: "[[KEMASKINI: Lokasi projek]]",
      year: "",
      details: "Gantikan dengan nama projek, saiz rumah dan ringkasan kerja yang dilakukan.",
      exterior: "", interiors: [],
      beforeImage: "", afterImage: "",
      videoUrl: "",
      art: { roof: "hip", storeys: 1, wall: "#f4f0e8", tone: "day" }
    },
    {
      title: "Ruang Foto Projek 2",
      sample: true,
      type: "render",
      location: "[[KEMASKINI: Lokasi projek]]",
      year: "",
      details: "Gantikan dengan nama projek, saiz rumah dan ringkasan kerja yang dilakukan.",
      exterior: "", interiors: [],
      beforeImage: "", afterImage: "",
      videoUrl: "",
      art: { roof: "flat", storeys: 2, wall: "#f1ede6", tone: "dusk" }
    },
    {
      title: "Ruang Foto Projek 3",
      sample: true,
      type: "render",
      location: "[[KEMASKINI: Lokasi projek]]",
      year: "",
      details: "Gantikan dengan nama projek, saiz rumah dan ringkasan kerja yang dilakukan.",
      exterior: "", interiors: [],
      beforeImage: "", afterImage: "",
      videoUrl: "",
      art: { roof: "gable", storeys: 1, wall: "#f6efe2", tone: "day" }
    }
  ],

  /* -------------------------------------------------------------------
     9. PROSES BINA RUMAH
     Edit tajuk dan penerangan setiap peringkat. Jangan masukkan tempoh,
     terma bayaran atau jaminan yang belum disahkan pengurusan.
     ------------------------------------------------------------------- */
  process: [
    { title: "Consultation", text: "Sesi perbincangan awal untuk memahami keperluan, bajet dan impian rumah anda." },
    { title: "Semakan tanah dan keperluan pelanggan", text: "Team BIE menyemak maklumat tanah dan keperluan keluarga anda bersama-sama." },
    { title: "Perancangan reka bentuk rumah", text: "Reka bentuk dan susun atur rumah dirancang mengikut keperluan dan bajet yang dibincangkan." },
    { title: "Pengesahan quotation dan agreement", text: "Quotation dan perjanjian disemak dan disahkan sebelum kerja dimulakan." },
    { title: "Persediaan pembinaan", text: "Urusan persediaan dibuat sebelum kerja di tapak bermula. [[KEMASKINI: senarai persediaan rasmi BIE]]" },
    { title: "Kerja pembinaan", text: "Rumah anda dibina di atas tanah anda. [[KEMASKINI: cara BIE berkongsi perkembangan projek]]" },
    { title: "Penyerahan rumah", text: "Rumah diserahkan kepada anda. [[KEMASKINI: proses serahan kunci dan selepas serahan]]" }
  ],

  /* -------------------------------------------------------------------
     10. BORANG CONSULTATION — pilihan jawapan
     ------------------------------------------------------------------- */
  form: {
    landStatus: ["Tanah atas nama sendiri", "Tanah keluarga / pusaka", "Dalam proses pindah milik", "Belum ada tanah"],
    budgets: ["Bawah RM200,000", "RM200,000 – RM300,000", "RM300,000 – RM500,000", "Melebihi RM500,000", "Belum pasti"],
    payment: ["Tunai / simpanan sendiri", "Pinjaman bank", "Pinjaman LPPSA", "Gabungan tunai & pinjaman", "Belum pasti"],
    rooms: ["2 bilik", "3 bilik", "4 bilik", "5 bilik", "6 bilik atau lebih"],
    sessions: ["Bersemuka di pejabat BIE", "Panggilan telefon", "Panggilan video"],
    times: ["Pagi (9 – 12 tgh)", "Petang (2 – 5 ptg)", "Hujung minggu", "Mana-mana masa"]
  },

  /* -------------------------------------------------------------------
     11. SOALAN LAZIM (FAQ)
     Ganti setiap [[KEMASKINI: ...]] dengan jawapan rasmi BIE.
     ------------------------------------------------------------------- */
  faq: [
    {
      q: "Bagaimana nak mula bina rumah atas tanah sendiri?",
      a: "Langkah pertama ialah kumpul maklumat asas: status dan lokasi tanah, anggaran bajet dan jenis rumah yang anda mahu. Anda boleh cuba Home Readiness Test dan Kalkulator Bajet di laman ini, kemudian tempah sesi consultation dengan team BIE untuk berbincang lebih lanjut."
    },
    {
      q: "Perlukah saya mempunyai tanah terlebih dahulu?",
      a: "Bina Impian Empire memberi tumpuan kepada pembinaan rumah di atas tanah milik pelanggan. [[KEMASKINI: polisi rasmi BIE bagi pelanggan yang belum memiliki tanah atau tanah masih dalam urusan]]"
    },
    {
      q: "Bolehkah saya memilih reka bentuk rumah sendiri?",
      a: "Koleksi rumah dalam laman ini boleh dijadikan rujukan awal. [[KEMASKINI: sejauh mana pelanggan boleh mengubah suai atau membawa reka bentuk sendiri]]"
    },
    {
      q: "Bagaimana kos binaan ditentukan?",
      a: "Secara umum, kos binaan dipengaruhi oleh lokasi dan keadaan tapak, saiz rumah, reka bentuk serta spesifikasi bahan. Angka sebenar hanya boleh diberi selepas maklumat ini disemak. [[KEMASKINI: cara BIE menyediakan quotation]]"
    },
    {
      q: "Apakah maklumat yang diperlukan untuk consultation?",
      a: "Sediakan maklumat lokasi tanah, status pemilikan, anggaran bajet, cara pembiayaan dan bilangan bilik yang diinginkan. [[KEMASKINI: dokumen yang perlu dibawa, cth: salinan geran tanah]]"
    },
    {
      q: "Bagaimana nak membuat temujanji dengan team BIE?",
      a: "Isi borang consultation di laman ini dan tekan butang hantar. Mesej WhatsApp berisi jawapan anda akan disediakan untuk dihantar kepada team BIE, yang akan menghubungi anda untuk menetapkan masa sesi."
    }
  ],

  /* -------------------------------------------------------------------
     12. ANALITIK (Meta Pixel & Google Analytics)
     Semua dimatikan secara lalai. Untuk aktifkan:
       1. Isi metaPixelId dan/atau ga4MeasurementId.
       2. Tukar enabled kepada true.
       3. Pastikan notis privasi syarikat sudah tersedia (privacyUrl).
     Pengunjung akan diminta persetujuan dahulu sebelum tracking bermula.
     ------------------------------------------------------------------- */
  analytics: {
    enabled: false,
    metaPixelId: "",        // cth: "123456789012345"
    ga4MeasurementId: "",   // cth: "G-XXXXXXXXXX"
    privacyUrl: "",         // pautan notis privasi BIE
    debug: true             // true = papar event dalam console browser (untuk ujian)
  }
};
