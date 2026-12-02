# Automasi Facebook dan Instagram

Automasi ini menggunakan Facebook Page **Bina Rumah Impian**, Instagram **@binarumahimpian** dan Meta Graph API v21.0. Simpan Page Access Token sebagai GitHub Actions secret **META_PAGE_TOKEN**. Semasa app Meta berada dalam mod Development, akses bergantung pada peranan app, akses aset dan kebenaran token. Jangan masukkan token dalam fail queue atau laporan.

## Uji laporan dahulu

1. Selepas PR digabungkan ke branch lalai, buka **Actions → Laporan analitik media sosial → Run workflow**.
2. Pilih branch dan isi `since` serta `until` dalam format `YYYY-MM-DD`. Kedua-dua tarikh termasuk dalam laporan, mengikut waktu Malaysia. Jika kosong, laporan menggunakan tujuh hari lengkap sehingga semalam.
3. Semak fail Markdown dan CSV dalam `reports/`, termasuk bahagian **Semakan API**. Laporan hanya membaca data Meta dan menyimpan hasil ke branch yang dipilih. Jadual mingguan ialah Isnin, 9 pagi waktu Malaysia (01:00 UTC).

Metrik diminta berasingan supaya ralat pada satu metrik tidak menghalang metrik lain. Dokumentasi yang tersedia menyenaraikan metrik Halaman Facebook yang diminta serta metrik Instagram untuk media Feed dan Reels. `profile_views` dicuba untuk keserasian v21.0 dan direkodkan jika ditolak. Laporan awam menyimpan angka agregat dan pautan post halaman sahaja. Caption, nama pengikut dan isi komen tidak dimasukkan. Laporan yang dijalankan pada tarikh Malaysia yang sama mengemas kini pasangan fail untuk tarikh itu.

## Tambah post ke queue

1. Letakkan imej JPEG sebenar dalam `social/images/`.
2. Salin [contoh YAML](queue/poster-raya.yaml.example) ke nama unik seperti `social/queue/poster-raya.yaml`. Isi `image`, `caption`, `platforms` dan `publish_at` dengan offset `+08:00`. Pastikan imej dan YAML sudah berada di `main` sebelum waktu terbit.
3. Selepas ujian laporan lulus dan anda sedia menerbitkan post, tetapkan repository variable **SOCIAL_POSTING_ENABLED** kepada `true` di **Settings → Secrets and variables → Actions → Variables**. Padam pemboleh ubah itu untuk hentikan terbitan baharu.

Semakan queue dijadualkan setiap 15 minit. GitHub boleh melewatkan jadual. **Actions → Terbitkan post media sosial → Run workflow** memproses post yang sudah sampai masanya di `main` apabila variable diaktifkan. Instagram mengambil JPEG melalui URL raw awam yang dipinkan kepada commit supaya perubahan pada branch tidak menukar imej ketika pemprosesan.

Setiap platform menyimpan cubaan, ID dan permalink secara berasingan. Selepas semua platform berjaya, fail dipindahkan ke `social/posted/`. Hadnya tiga cubaan bagi setiap platform serta tiga cubaan mendapatkan permalink. Jika ada status `pending`, semak post sebenar dalam Meta Business Suite sebelum mengubah YAML. Jika sudah terbit, isikan ID dan permalink yang disahkan. Jika pasti tiada terbitan, buang `pending` dan laraskan `attempts` selepas punca kegagalan diperbetulkan. Kekalkan ID platform yang sudah berjaya untuk mengelakkan pendua. GitHub Actions memerlukan kebenaran menulis pada branch untuk menyimpan checkpoint dan laporan, termasuk di bawah ruleset branch.

[Rujukan Page Insights](https://developers.facebook.com/docs/graph-api/reference/insights/) · [Rujukan Instagram Insights](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/insights/) · [Rujukan Media Insights](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-media/insights/)
