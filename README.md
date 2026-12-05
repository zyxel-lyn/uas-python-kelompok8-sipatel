# SIPATEL - Sistem Manajemen Hotel (CLI + Web Python)

Project Ujian Akhir Semester **Praktikum Pemrograman 2**, Kelompok 8.
Dua antarmuka untuk satu sistem: **aplikasi terminal (CLI)** dan **aplikasi web**.
Keduanya memakai berkas data dan aturan bisnis yang sama, tanpa library eksternal.

## Anggota Kelompok

| Nama | NIM |
|---|---|
| Wildanun Mukhallid | 2408007010048 |
| Ariel Khairawan | 2408007010066 |
| Rafqa Dhevriansari | 2408007010021 |
| Nurul Isma | 2408007010014 |

## Cara Menjalankan

Prasyarat: Python 3.10 ke atas (memakai sintaks `str | None` pada anotasi tipe).
Tidak ada `pip install`, semua memakai modul bawaan Python.

```bash
git clone https://github.com/zyxel-lyn/uas-python-kelompok8-sipatel.git
cd uas-python-kelompok8-sipatel

python main.py       # antarmuka terminal
python web_app.py    # antarmuka web, lalu buka http://127.0.0.1:8000
```

Saat pertama dijalankan, program otomatis membuat folder `data/` berisi data
contoh (8 kamar dan 2 akun staf). Kedua antarmuka membaca folder yang sama.

## Akun Demo

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Admin |
| resepsionis | resep123 | Resepsionis |

Password disimpan sebagai hash SHA-256 pada `data/users.json`, bukan teks biasa.
Kedua akun di atas adalah akun awal hotel. Ganti kata sandinya sebelum dipakai
sungguhan:

- Lewat web: masuk, lalu klik `Ganti kata sandi` di sidebar.
- Lewat terminal: masuk sebagai Admin, lalu menu `11. Kelola akun staf`.

Menambah staf baru bisa dari kedua antarmuka. Di web: menu `Akun Staf`, isi
formulir di samping. Di terminal: menu `11`, lalu pilih tambah akun.


## Fitur

Kedua antarmuka menyediakan fitur yang sama, hanya berbeda cara menyajikannya.

### Admin
1. Lihat semua kamar
2. Tambah kamar
3. Ubah data kamar
4. Hapus kamar (ditolak bila masih ada reservasi aktif)
5. Ubah status kamar menjadi maintenance atau sebaliknya
6. Cek ketersediaan kamar pada rentang tanggal tertentu
7. Riwayat semua reservasi
8. Rekap pendapatan per bulan dan per tipe kamar
9. Okupansi hotel
10. Statistik per tipe kamar
11. Kelola akun staf (lihat dan tambah, khusus terminal)

### Resepsionis
1. Cek ketersediaan kamar
2. Buat reservasi baru
3. Check-in tamu
4. Check-out tamu (menampilkan invoice dan total biaya)
5. Batalkan reservasi
6. Riwayat reservasi
7. Cari reservasi berdasarkan nama atau kode
8. Cari kamar berdasarkan tipe dan harga maksimum
9. Lihat daftar kamar

### Antarmuka web
Antarmuka web menyajikan fitur di atas sebagai aplikasi satu halaman:
papan kamar berisi status per unit, antrean reservasi, formulir reservasi
dengan ringkasan biaya langsung, invoice yang bisa dicetak, serta halaman
kelola kamar dan laporan untuk Admin.

Hal yang sengaja berbeda antara kedua antarmuka:

| Hal | Terminal | Web |
|---|---|---|
| Login | 3 kali gagal menutup sesi | Sesi cookie, ditutup saat server berhenti |
| Tambah akun staf | Tersedia (menu 11) | Tersedia (Akun Staf, khusus Admin) |
| Akses | Wajib login, 3 kali gagal menutup sesi | Wajib login, sesi cookie HttpOnly, data ditolak tanpa sesi |
| Ganti sandi sendiri | Menu 11 oleh Admin | Tombol Ganti kata sandi di sidebar |

## Aturan Bisnis yang Diterapkan

- Biaya menginap = harga per malam x jumlah malam.
- Kamar dianggap terpakai bila ada reservasi berstatus `dipesan` atau `checkin`
  yang rentang tanggalnya beririsan.
- Tanggal check-out tamu lama boleh sama dengan check-in tamu baru
  (pagi keluar, siang masuk).
- Kamar berstatus `maintenance` tidak bisa dibooking.
- Reservasi `dibatalkan` membebaskan kamar pada rentang tanggalnya.
- Reservasi tidak bisa dihapus permanen, hanya dibatalkan, agar riwayat tetap ada.
- Nilai uang disimpan sebagai `int` rupiah, diformat di lapisan tampilan.
- Tanggal disimpan sebagai teks `YYYY-MM-DD` dan divalidasi memakai `datetime`.

## Struktur Berkas

```
main.py             Entry point terminal, loop login, penanganan error teratas
web_app.py          Server web (http.server), JSON API, sesi cookie
layanan.py          Aturan bisnis bersama: login, biaya, status kamar, laporan
sesi_web.py         Token sesi web dan token CSRF
config.py           Path data, format tanggal, batas login, port web
models.py           Class User, Kamar, Reservasi (data & aturan bisnis)
repository.py       Baca/tulis JSON, pencarian, filter, generator kode reservasi
validasi.py         Validasi input terminal
ui.py               Tabel, format rupiah, garis, dan pesan layar terminal
laporan.py          Tampilan rekap pendapatan, okupansi, statistik (terminal)
menus.py            Menu Admin dan Resepsionis (terminal)
web/static/         index.html, style.css, app.js untuk antarmuka web
test_sistem.py      28 unit test model, validasi, repository, laporan
test_alur_terminal.py  25 skenario terminal end-to-end
test_web.py         20 pengujian API web dan layanan bersama
data/               kamar.json, reservasi.json, users.json (dibuat otomatis)
_dokumen_bantuan/   Laporan PDF/Word, panduan demo, rekaman terminal, gambar
```

Perhatikan `layanan.py`. Semua aturan yang menentukan benar atau salah
(bentrok tanggal, hitung biaya, status kamar, aturan hapus) ada di satu berkas
itu, lalu dipanggil oleh `menus.py` (terminal) dan `web_app.py` (web).
Dengan begitu tidak mungkin terminal dan web memberi jawaban berbeda
untuk data yang sama.


## Modul Praktikum yang Diterapkan

| Modul | Penerapan |
|---|---|
| 2 Tipe data | Harga `int`, status `bool` dari `bisa_dipesan()`, tanggal `str` |
| 4 Operator | `harga * malam`, perbandingan tanggal, `%` pada persentase okupansi |
| 5 Kondisi | Percabangan role, `if/elif/else` validasi, pengecekan status |
| 6 Pengulangan | `while` login dan menu, `for` cetak tabel, nested loop |
| 7 Angka & String | Format `Rp 1.050.000`, `.ljust()`, `.strip()`, `.isdigit()` |
| 8 List | List kamar dan reservasi, `append`, `sorted`, list comprehension |
| 11 Dictionary | Record JSON, akses `data["kamar"]`, rekap `dict` |
| 13 Class & Object | `class User`, `Kamar`, `Reservasi`, `Repository` |
| 14 Exception | `ValueError`, `FileNotFoundError`, `json.JSONDecodeError` |

## Pengujian

```bash
python test_sistem.py          # 28 unit test
python test_alur_terminal.py   # 25 skenario terminal
python test_web.py             # 20 pengujian API web dan layanan bersama
```

Pengujian terminal dan web memakai folder data sementara, jadi data asli di
`data/` tidak pernah tertimpa. Pengujian web menjalankan server di port acak,
sehingga tidak bentrok dengan server yang sedang dipakai untuk demo.

Bukti bahwa kedua antarmuka memakai data yang sama: buat reservasi di terminal,
lalu muat halaman web, reservasi itu langsung tampil. Sebaliknya, ubah harga
kamar di halaman web, lalu jalankan menu 1 di terminal, harga baru sudah terbaca.


Dokumentasi visual (gambar terminal untuk laporan) dibuat dengan:

```
python _dokumen_bantuan/buat_dokumentasi.py
```

Skrip itu memerlukan Pillow. Pillow hanya dipakai untuk membuat gambar
dokumentasi, tidak dipakai oleh program utama.

## Catatan Data

Data contoh (nama tamu seperti Budi Santoso, Siti Aminah, Dewi Lestari) adalah
data fiktif untuk demonstrasi, bukan data tamu nyata.
