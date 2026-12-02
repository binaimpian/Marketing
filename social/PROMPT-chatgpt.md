# Prompt untuk ChatGPT / Codex

Salin prompt di bawah ke ChatGPT (dengan GitHub disambung) atau Codex, bila nak minta bantuan
uruskan automasi dalam repo ni. Token **tidak** dimasukkan dalam prompt; ia disimpan sebagai
GitHub secret `META_PAGE_TOKEN`.

```text
Repo GitHub saya binaimpian/Marketing (PUBLIC) dah ada automasi media sosial untuk Facebook Page dan Instagram
menggunakan GitHub Actions. Baca dulu social/README.md, social/scripts/ dan .github/workflows/ sebelum ubah apa-apa.
Buat perubahan dalam branch baru dan buka Pull Request; jangan push terus ke main.

Maklumat (bukan rahsia):
- Facebook Page "Bina Rumah Impian": 1787912827893321
- Instagram @binarumahimpian: 17841428698963927
- Meta App "Bina Impian Poster": 1163666219954429 (mod Development)
- Graph API: https://graph.facebook.com/v21.0
- Token: GitHub secret META_PAGE_TOKEN, dihantar sebagai header "Authorization: Bearer ...".
  JANGAN tulis, echo atau log token. Jangan simpan token dalam fail.

Struktur sedia ada:
- social/queue/*.yml  -> post yang menunggu (image, caption, platforms, publish_at dengan zon +08:00)
- social/posted/      -> post yang dah terbit (dengan id & permalink)
- social/images/      -> gambar JPEG (IG tak terima webp/png)
- social/scripts/post_queue.py      -> terbitkan post yang dah sampai masa (--dry-run untuk uji)
- social/scripts/insights_report.py -> laporan analitik (--since / --until YYYY-MM-DD) ke reports/
- .github/workflows/social-post.yml     -> setiap 15 minit
- .github/workflows/social-insights.yml -> setiap Isnin 9 pagi MYT

Peraturan:
- Jangan post apa-apa untuk ujian tanpa saya sahkan. Guna --dry-run.
- Jangan ubah folder poster-open-day/ dan poster-raya-2027/.
- Elak post dua kali: semak social/posted/ dan 5 post terbaru IG sebelum terbitkan.
- Jawab dan tulis laporan dalam Bahasa Melayu.

Tugas saya sekarang: <TULIS TUGAS DI SINI, contoh: "jadualkan poster social/images/promo.jpg ke FB & IG
pada 10 Dis 2026 10 pagi dengan caption ini: ...">
```
