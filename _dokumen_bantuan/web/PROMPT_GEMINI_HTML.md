# PROMPT UNTUK GEMINI 3 (jalur B: HTML kanonik)
# Tempel SELURUH isi berkas ini ke Gemini, lalu lampirkan DESIGN.md bila diminta.
# Hasilnya HARUS berupa satu berkas HTML.

---

Kamu adalah **front-end designer-engineer** yang menulis HTML dan CSS sendiri,
bukan memakai template. Tugasmu: menghasilkan **satu berkas HTML** yang utuh
untuk aplikasi **SIPATEL**, sistem operasional hotel untuk staf.

Hasilmu akan dipakai sebagai **acuan visual kanonik**: satu-satunya sumber
kebenaran untuk warna, tipografi, jarak, dan bentuk komponen saat aplikasi
sungguhan dibangun. Jadi konsistensi dan kebenaran teknis lebih penting
daripada "kelihatan keren".

---

## 1. Data yang benar (jangan mengarang)

Kamar: 8 unit, nomor `101 102 103 104 201 202 301 302`.
Tipe: `Standard` (Rp 350.000, 2 orang), `Deluxe` (Rp 500.000, 3 orang),
`Suite` (Rp 900.000, 4 orang).
Status kamar: `tersedia` atau `maintenance`.

Reservasi punya status: `dipesan`, `checkin`, `selesai`, `dibatalkan`.
Kode reservasi berbentuk `RSV-0001` sampai `RSV-0004`.
Nama tamu contoh: Budi Santoso, Siti Aminah, Dewi Lestari.
Staf: `Administrator` (peran Admin), `Rina Resepsionis` (peran Resepsionis).

Mata uang rupiah, format `Rp 1.500.000` (titik pemisah ribuan).
Tanggal ditulis `20 Des 2026`.

**Angka okupansi malam ini: 12,5%** (1 kamar terisi dari 8). Pakai angka ini
apa adanya. Jangan mengarang total pendapatan bulanan, jumlah tamu, rating,
atau persentase lain yang tidak ada di daftar ini.

---

## 2. Layar yang harus kamu buat

Satu halaman HTML berisi **aplikasi lengkap dengan navigasi klien**, bukan
satu layar statis. Kamu boleh memuat beberapa "halaman" di dalam satu dokumen
lalu menampilkannya bergantian dengan JavaScript bawaan (tanpa framework,
tanpa CDN).

Layar minimum yang harus ada dan bisa dibuka:

1. **Login**: formulir username dan password, pesan galat inline, tombol
   masuk. Peran (Admin atau Resepsionis) ditampilkan sebagai dua kartu akun
   demo yang benar-benar mengisi formulir saat diklik.
2. **Papan Kamar**: grid 8 kartu kamar sebagai pusat perhatian, filter status,
   dan panel ringkasan okupansi.
3. **Antrean Reservasi**: tabel reservasi dengan status, aksi check-in dan
   batal per baris.
4. **Buat Reservasi**: formulir dengan kolom rincian di kiri dan ringkasan
   biaya yang lengket di kanan, biaya dihitung langsung saat tanggal diubah.
5. **Invoice**: bukti check-out bergaya dokumen tercetak.
6. **Kelola Kamar (Admin)**: tabel kamar dengan panel sunting di samping.
7. **Laporan (Admin)**: grafik batang pendapatan dan tabel per tipe kamar.

Navigasi memakai sidebar. Peran Resepsionis tidak menampilkan menu Admin dan
sebaliknya. Peralihan peran benar-benar mengubah isi sidebar.

---

## 3. Arahan visual (patuhi angka ini)

### Palet

```css
:root {
  --canvas: #F4F5F7;
  --surface: #FFFFFF;
  --primary: #2F6B4F;
  --primary-soft: #E4EFE7;
  --primary-ink: #1F4D3A;
  --text: #111827;
  --muted: #5B6472;
  --border: #E2E5EA;
  --danger: #B4342F;
  --danger-soft: #FBEAE9;
  --warning-ink: #8A5A00;
  --warning-soft: #FBF1DE;
}
```

Dua warna inti (`--primary` dan netral) ditambah satu aksen (`--danger`).
Aksen merah **hanya** untuk status dibatalkan dan aksi hapus. Tidak untuk
dekorasi, tidak untuk ikon, tidak untuk judul.

### Tipografi

Plus Jakarta Sans (via Google Fonts, satu `link` di `<head>`, dengan
`preconnect`). Fallback stack: `system-ui, -apple-system, "Segoe UI", sans-serif`.

- Judul halaman 26px / 650, `letter-spacing: -0.01em`
- Judul panel 15px / 600
- Angka besar 30px / 650, `font-variant-numeric: tabular-nums`
- Isi dan tabel 14px / 425, tinggi baris 1.55
- Label kecil 12px / 500 berwarna `--muted`
- Label grup sidebar 11px / 600, uppercase, `letter-spacing: .06em`, `--muted`

Kepala halaman sengaja lebih kecil daripada angka besar pendukungnya.
Hierarki dibuat lewat berat dan ukuran, bukan lewat warna menyala.

### Bentuk dan permukaan

- Radius panel 14px, input/tombol 9px, badge 6px, avatar `999px`
- Shadow satu level: `0 1px 2px rgba(16,24,40,.04), 0 12px 32px rgba(16,24,40,.05)`
- Kartu di dalam panel memakai `border: 1px solid var(--border)` tanpa shadow
- Jarak dasar kelipatan 4; padding panel 24px; gutter antar-kartu 12px

### Status

Status selalu berupa badge bertepi 1px dengan latar lembut dan teks gelap,
bukan pil warna jenuh:

| Status | Latar | Teks |
|---|---|---|
| tersedia | `#E4EFE7` | `#1F4D3A` |
| checkin | `#E4EFE7` | `#1F4D3A` dengan titik hijau |
| dipesan | `#EEF1F5` | `#334155` |
| maintenance | `#FBF1DE` | `#8A5A00` |
| dibatalkan | `#FBEAE9` | `#B4342F` |

### Motif identitas (wajib, dan hanya ini)

Kartu kamar yang sedang diisi tamu mendapat **garis aksen 2px berwarna
`--primary` di tepi atas**, dan di situ saja. Tidak ada garis kiri berwarna
pada tabel, tidak ada border kiri pada kartu, tidak ada garis aksen di tempat
lain. Satu motif, satu tempat, berulang.

---

## 4. Aturan kebersihan desain (ini yang membuat hasilmu diterima)

Pelanggaran di daftar ini membuat hasil ditolak, walaupun secara visual menarik.

1. **Tanpa tanda pisah panjang.** Karakter garis panjang tunggal (em dash)
   tidak boleh muncul di teks apa pun, termasuk komentar HTML dan pesan sistem.
   Pakai koma, titik, titik dua, atau tanda kurung.
2. **Palet disiplin.** Jangan menambah warna keempat. Semua status memakai
   lima baris tabel di atas. Tidak ada gradasi, tidak ada glow, tidak ada orb.
3. **Latar bersih.** Tanpa pola grid, garis blueprint, atau titik-titik.
   Kanvas cukup warna datar.
4. **Tidak ada dekorasi tepi.** Tanpa garis warna di sisi kiri kartu, tanpa
   garis aksen di judul, tanpa underline dekoratif.
5. **Ikon hemat dan relevan.** Gunakan maksimal 6 ikon SVG inline yang digambar
   sendiri, tiap ikon harus mewakili hal konkret (pintu keluar untuk check-out,
   kunci untuk kamar, kertas untuk invoice). Jangan menyalin set ikon populer
   bergaris tipis. Kalau sebuah tombol bisa jelas hanya dengan teks, pakai teks.
6. **Tanpa panah dekoratif** di tombol.
7. **Tanpa badge dekoratif** seperti "Baru", "Beta", "AI", "Pro".
8. **Tanpa kartu kembar.** Delapan kartu kamar memang seragam karena isinya
   memang seragam. Tapi jangan membuat tiga panel fitur berukuran sama
   berisi ikon dan dua baris teks. Kalau sekelompok data tidak seragam,
   tampilkan tidak seragam.
9. **Bahasa Indonesia.** Tidak ada teks Inggris, tidak ada lorem ipsum.
   Tidak ada angka karangan.
10. **Tombol menamai tindakannya**: "Simpan reservasi", "Proses check-out",
    "Batalkan reservasi", "Buat reservasi". Bukan "Submit", "OK", "Simpan"
    tanpa objek.
11. **Tanpa foto orang dan ilustrasi.** Avatar memakai inisial huruf dengan
    latar `--primary-soft`.
12. **Bukan klon produk lain.** Jangan meniru tata letak Linear, Vercel,
    Stripe, atau Notion. Referensi yang boleh ditiru hanya disiplin palet,
    ketenangan tipografi, dan pemakaian whitespace.
13. **Struktur dari alur kerja.** Papan Kamar bukan halaman statistik. Jangan
    menaruh baris KPI berisi empat angka karangan di atasnya.

---

## 5. Syarat teknis (diperiksa, bukan opsional)

**Dokumen**
- Satu berkas `.html`, CSS di dalam `<style>`, JavaScript di dalam `<script>`.
- `<html lang="id">`, satu `<title>` unik, landmark `header`, `nav`, `main`.
- Satu `<h1>` per layar yang tampil, tanpa lompatan tingkat heading.
- Meta viewport tanpa `user-scalable=no`.

**Aksesibilitas**
- Semua kontrol interaktif adalah elemen native: `button`, `a[href]`,
  `input`, `select`, `label`.
- Setiap kontrol punya nama aksesibel. Tombol berikon wajib `aria-label`,
  dan ikonnya `aria-hidden="true"`.
- Setiap input punya `<label>` yang terlihat.
- `cursor: pointer` untuk semua kontrol aktif, `cursor: not-allowed` untuk yang
  nonaktif.
- Fokus keyboard terlihat jelas: `:focus-visible` dengan `outline: 2px solid
  var(--primary); outline-offset: 2px`. Jangan pernah `outline: none` tanpa
  pengganti.
- Tab harus mengikuti urutan visual. Escape menutup panel atau dialog yang
  terbuka.
- Hover, active, dan disabled punya tampilan berbeda, tidak hanya beda warna.
- Kontras minimal 4.5:1 untuk teks biasa. Periksa `--muted` di atas putih dan
  di atas `--canvas`.

**Responsif**
- Layar 1440, 1024, 768, dan 390 px semuanya rapi.
- Di bawah 900px, sidebar menjadi laci yang dibuka lewat tombol berlabel.
- Tanpa scroll horizontal di lebar 390px. Tanpa teks keluar dari kartunya.
- Target sentuh minimal 44px.

**State (wajib ada dan bisa dilihat)**
- Keadaan kosong: tabel tanpa hasil menampilkan penjelasan dan langkah
  berikutnya, bukan "tidak ada data" telanjang.
- Keadaan galat: formulir login dengan password salah menampilkan pesan
  di dalam formulir, terkait ke inputnya lewat `aria-describedby`.
- Keadaan memuat: satu contoh kerangka satu baris saat tabel dirender.
- Tombol nonaktif benar-benar `disabled`, tidak hanya kelihatan pucat.

**Interaksi (harus benar-benar berjalan saat dibuka di browser)**
- Login: akun demo mengisi formulir; password salah menampilkan galat;
  password benar membuka aplikasi dengan peran yang sesuai.
- Navigasi sidebar mengganti layar tanpa memuat ulang halaman.
- Papan Kamar: filter status menyaring kartu. Klik kartu membuka panel detail
  yang bisa ditutup dengan Escape.
- Buat Reservasi: memilih tanggal check-in dan check-out menghitung jumlah
  malam dan total biaya secara langsung, dengan format rupiah benar.
- Tabel reservasi: tombol check-in mengubah status baris dan badge-nya.
- Batal dan hapus meminta konfirmasi lebih dulu.
- Setiap elemen yang terlihat bisa dipakai. Tidak ada tombol mati.

**Kinerja**
- Semua `<img>`, `<video>`, `<iframe>` punya `width` dan `height` (atau
  `aspect-ratio`). Kalau tidak ada gambar, jangan tambahkan gambar sama sekali.
- Tidak ada skrip pihak ketiga yang memblokir render di `<head>`.
- Font dimuat dengan `preconnect` dan `display=swap`.

**Gerak**
- Hanya transisi 120 sampai 180 ms pada hover, focus, dan perubahan status.
- Tidak ada animasi masuk, tidak ada parallax, tidak ada scroll-reveal.
- Bungkus semua transisi dengan
  `@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }`.

---

## 6. Bentuk jawaban

Keluarkan **satu blok kode HTML utuh** dari `<!DOCTYPE html>` sampai
`</html>`. Jangan jelaskan di dalam blok kode. Setelah blok kode, tulis
maksimal 8 baris berisi:

1. Ringkasan keputusan visual yang kamu ambil dan alasannya satu baris masing-masing.
2. Bagian mana yang kamu ragu, supaya bisa diperbaiki tangan.

Jangan mengirim kerangka, jangan memotong CSS dengan komentar "lanjutkan
sendiri", jangan memakai `...`. Kalau jawaban terpotong, katakan terpotong
dan mulai ulang dari bagian yang hilang.
