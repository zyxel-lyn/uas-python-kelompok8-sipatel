# DESIGN.md - SIPATEL Web (Sistem Manajemen Hotel)

Arahan visual untuk rebuild UI web dari SIPATEL. Dokumen ini mengisi "soul"
(identitas, palet, tipografi, mood). Aturan kebersihan desain diambil alih oleh
`antislop.md` dan tidak diulang di sini.

## Identitas Produk

SIPATEL adalah sistem operasional hotel untuk staf, bukan landing page dan
bukan aplikasi tamu. Dua pengguna: Resepsionis (shift berjalan, banyak input
cepat) dan Admin (meninjau angka, mengelola kamar dan akun staf).

Konsekuensi desain: kepadatan informasi lebih penting daripada dramatisasi.
Tidak ada hero, tidak ada ilustrasi, tidak ada copy pemasaran. Semua tulisan di
layar adalah label operasional atau data.

## Arah Visual

Referensi arah: dashboard SaaS hospitality dengan **hijau sage** sebagai tanda
identitas, permukaan putih mengambang di atas kanvas abu dingin, border tipis
sebagai pemisah utama, shadow difus yang hampir tak terasa.

Yang ditiru dari referensi: **disiplin palet, ketenangan tipografi, whitespace
sebagai struktur**. Yang TIDAK ditiru: susunan kartunya. Dashboard hotel pada
umumnya memakai baris KPI di atas, lalu grafik, lalu tabel. SIPATEL punya
karakter kerja yang berbeda: shift resepsionis berpusat pada **papan kamar**
(grid status kamar) dan **antrean tiba/pulang**, bukan pada statistik.
Struktur halaman SIPATEL diturunkan dari alur kerjanya sendiri (lihat bagian
Struktur Halaman).

Dial: **ENERGY 1 / RHYTHM 2 / MOTION 1**

- ENERGY 1: aplikasi kerja, bukan panggung. Tenang, tidak berteriak.
- RHYTHM 2: grid konsisten, dengan satu atau dua bagian yang sengaja beda
  (papan kamar dibuat padat dan gelap muda, berbeda dari kartu statistik).
- MOTION 1: hanya hover, focus, dan transisi status. Tidak ada scroll-reveal,
  tidak ada parallax. Alasan: staf mengetik cepat, animasi memperlambat kerja.

## Palet

Maksimal 2 warna inti + 1 aksen. Netral tidak dihitung.

| Token | Nilai | Alasan |
|---|---|---|
| `--canvas` | `#F4F5F7` | Abu dingin sebagai latar, memisahkan panel dari halaman tanpa border global |
| `--surface` | `#FFFFFF` | Permukaan kerja; teks dan angka paling terbaca di sini |
| `--primary` | `#2F6B4F` | Hijau sage gelap: identitas, item aktif, tombol utama. Gelap dipilih agar lolos kontras AA di atas putih untuk teks tombol |
| `--primary-soft` | `#E4EFE7` | Latar status kamar tersedia dan highlight kalender |
| `--text` | `#111827` | Hampir hitam, kontras tinggi |
| `--muted` | `#5B6472` | Teks sekunder; digelapkan dari `#6B7280` agar tetap lolos 4.5:1 |
| `--border` | `#E2E5EA` | Pemisah 1px, pengganti shadow tebal |
| `--danger` | `#B4342F` | Aksen tunggal: status dibatalkan, tren turun, aksi hapus. Merah digelapkan agar aman di atas putih |
| `--warning` | `#8A5A00` | Teks status maintenance; dipakai sebagai teks saja, tidak sebagai blok warna |

Aturan aksen: `--danger` hanya untuk status dan aksi destruktif. Tidak dipakai
untuk dekorasi. Kalau sebuah layar memakai `--danger` untuk sesuatu yang bukan
status atau aksi, itu kesalahan.

Untuk mode terang, status kamar memakai pola: latar lembut + teks gelap,
bukan blok warna jenuh. Contoh: tersedia `#E4EFE7` + `#1F4D3A`.

## Tipografi

Kepala dan badan: **Plus Jakarta Sans** (variable, self-host atau Google Fonts).
Alasan: huruf ini punya angka yang rapi sejajar dan bentuk huruf yang ramah
tanpa terlihat generik, cocok untuk aplikasi layanan yang dipakai berjam-jam.
Fallback: `system-ui, -apple-system, "Segoe UI", sans-serif`.

Angka uang, tanggal, dan nomor kamar memakai `font-variant-numeric: tabular-nums`
supaya kolom angka tidak bergoyang saat nilai berubah.

Skala:
- Halaman: 26px / 650
- Judul panel: 15px / 600
- Angka besar: 30px / 650, tabular
- Badan dan tabel: 14px / 425
- Label kecil: 12px / 500, warna `--muted`
- Label grup sidebar: 11px / 600, uppercase, `letter-spacing: .06em`

Tidak ada monospace dekoratif. Satu-satunya tempat monospace dipakai adalah
tampilan invoice (kolom biaya berjajar). Itu karena isinya didesain agar
dicetak, bukan untuk gaya.

## Radius, Border, Shadow

| Elemen | Radius | Alasan |
|---|---|---|
| Panel dan kartu | 14px | Cukup lembut, tidak kekanak-kanakan |
| Input, tombol, sel | 9px | Konsisten dengan kepadatan kerja |
| Badge status | 6px | Badge adalah label data, bukan tombol |
| Avatar dan titik status | 999px | Hanya di tempat yang memang bulat secara makna |

Shadow hanya untuk panel yang mengambang (satu level):
`0 1px 2px rgba(16,24,40,.04), 0 12px 32px rgba(16,24,40,.05)`
Kartu di dalam panel memakai border 1px tanpa shadow. Alasannya: satu level
elevasi cukup; lebih dari itu membuat semua elemen terlihat mengapung dan
melemahkan hierarki.

## Bahasa Penulisan

Bahasa Indonesia, kalimat pendek, kata kerja di depan tombol.
Tombol menamai tindakannya: "Simpan reservasi", "Proses check-out",
"Batalkan reservasi". Tidak ada "Submit", "Get Started", "Learn More".
Pesan galat menyebut apa yang salah dan apa yang harus dilakukan.
Tidak ada tanda pisah panjang (-) di seluruh teks, termasuk pesan sistem.

## Aset yang Belum Ada

- Logo: cukup wordmark "SIPATEL" dengan huruf Plus Jakarta Sans 700, ditambah
  penanda kotak berisi huruf S. Tidak membuat berkas gambar.
- Foto staf: avatar inisial (huruf pertama nama) dengan latar `--primary-soft`
  dan teks `--primary`. Tidak memakai foto orang.
- Foto kamar: tidak dipakai. Aplikasi ini mengelola kamar, bukan menjualnya
  lewat galeri.

## Struktur Halaman (mengikuti alur kerja, bukan template)

| Halaman | Fokus layar | Komposisi |
|---|---|---|
| Login | Satu formulir | Kanvas penuh, kartu tunggal, tanpa sidebar |
| Papan Kamar | Status semua kamar hari ini | Grid kamar padat, filter di atas, panel detail di samping |
| Antrean Reservasi | Tamu yang belum check-in | Tabel panjang, tanpa kartu statistik |
| Arrivals & Departures | Aksi hari ini | Dua kolom: tiba dan pulang, tombol aksi per baris |
| Pembuatan Reservasi | Formulir bertahap | Kolom rincian di kiri, ringkasan biaya lengket di kanan |
| Invoice | Bukti pembayaran tercetak | Kartu terpusat, gaya dokumen |
| Pengelolaan Kamar (Admin) | CRUD kamar | Tabel dengan panel sunting di samping |
| Laporan (Admin) | Pendapatan dan okupansi | Grafik batang ditambah tabel per tipe kamar |
| Akun Staf (Admin) | Daftar akun | Tabel ringkas, tanpa grafik |

Halaman tanpa data harus punya keadaan kosong yang menjelaskan langkah
berikutnya, bukan sekadar "tidak ada data".
