# Automasi Media Sosial – Facebook & Instagram

Automasi ni guna **GitHub Actions** untuk:
1. **Terbitkan post** ke Facebook Page *Bina Rumah Impian* dan Instagram *@binarumahimpian* ikut jadual.
2. **Jana laporan analitik** mingguan (atau ikut julat tarikh pilihan).

| | ID |
|---|---|
| Facebook Page "Bina Rumah Impian" | `1787912827893321` |
| Instagram @binarumahimpian | `17841428698963927` |
| Meta App "Bina Impian Poster" | `1163666219954429` |
| Business portfolio "binaimpianempire" | `123026939204638` |

## Persediaan (sekali sahaja)

### 1. Simpan token sebagai GitHub Secret
**Jangan sesekali tulis token dalam mana-mana fail.** Repo ni public.

1. GitHub → repo **binaimpian/Marketing** → **Settings** → **Secrets and variables** → **Actions**
2. **New repository secret**
   - Name: `META_PAGE_TOKEN`
   - Secret: Page Access Token (bermula `EAA`, tiada `"`)
3. **Add secret**

Token mesti **Type: Page** dan **Expires: Never** (semak di
[Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken)), dengan kebenaran:
`pages_manage_posts`, `pages_read_engagement`, `pages_read_user_content`, `read_insights`, `pages_show_list`,
`business_management`, `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`.

### 2. Gabungkan ke `main`
Jadual automatik (cron) GitHub **hanya berjalan pada branch default (`main`)**.
Selagi fail `.github/workflows/` belum ada di `main`, workflow tak berjalan sendiri.

## Cara jadualkan post

1. Letak gambar **JPEG** dalam `social/images/` (Instagram tak terima WebP/PNG). Saiz disyorkan 1080×1350.
2. Buat satu fail dalam `social/queue/`, contoh `social/queue/2026-12-10-promo-raya.yml`:

   ```yaml
   image: social/images/promo-raya.jpg
   caption: |
     🌙 Nak Raya 2027 di rumah baru? 🏡
     📲 WhatsApp 014-799 2354
     #BinaImpianEmpire
   platforms: [facebook, instagram]
   publish_at: "2026-12-10T10:00:00+08:00"
   ```
3. Commit & push ke `main`.
4. Workflow **Social – terbitkan post dari queue** semak setiap 15 minit. Bila masa sampai:
   - post diterbitkan ke platform yang dipilih,
   - keputusan (id & pautan) ditulis dalam fail tu,
   - fail dipindah ke `social/posted/`.

Kalau satu platform gagal, platform yang dah berjaya **tak akan dipost semula**. Fail kekal dalam queue
dengan mesej ralat, dan dicuba lagi pada pusingan seterusnya.

Nota: GitHub kadang-kadang lewat beberapa minit untuk jadual cron, jadi post mungkin terbit 0–20 minit selepas
`publish_at`.

### Uji tanpa post
Actions → **Social – terbitkan post dari queue** → **Run workflow** → biarkan **Dry run** bertanda.

## Laporan analitik

- **Automatik:** setiap Isnin 9:00 pagi (MYT), laporan 7 hari lepas.
- **Manual:** Actions → **Social – laporan analitik** → **Run workflow** → isi `since` / `until` (YYYY-MM-DD).

Output dalam `reports/`:
- `<dari>_<hingga>-insights.md`: ringkasan akaun, 10 post terbaik, prestasi ikut jenis post, waktu post
- `<dari>_<hingga>-insights.csv`: data setiap post (buka dalam Excel / Google Sheets)

Metrik yang Meta tolak (contohnya kebenaran tiada) disenaraikan di bahagian **Nota** dalam laporan.

⚠️ Repo public: laporan yang dicommit boleh dilihat umum. Tukar repo ke private kalau perlu
(tapi Instagram perlukan URL gambar awam, lihat bawah).

## Jalankan di komputer sendiri

```bash
pip install requests pyyaml
export META_PAGE_TOKEN="...token..."
python social/scripts/insights_report.py --since 2026-11-01 --until 2026-11-30
python social/scripts/post_queue.py --dry-run
```

## Had & perkara penting

- **Instagram tiada fungsi jadual dalam API.** Workflow yang terbitkan post IG pada masanya.
- **Gambar IG mesti ada URL awam.** Skrip guna `raw.githubusercontent.com/<repo>/<branch>/<path>`, jadi repo mesti
  public dan gambar mesti dah dipush sebelum `publish_at`.
- **Had API Instagram:** maksimum 50 post melalui API dalam 24 jam.
- Kalau app **Bina Impian Poster** dibuang di Facebook (Settings → Business integrations), token terbatal
  dan semua automasi berhenti. Jana token baru dan kemas kini secret.
