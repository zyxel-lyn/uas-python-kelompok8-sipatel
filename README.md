# SIPATEL - Sistem Manajemen Hotel (CLI Python)

Project Ujian Akhir Semester **Praktikum Pemrograman 2**, Kelompok 8.
Aplikasi Command Line Interface (CLI) berbasis Python tanpa library eksternal.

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
python main.py
```

Saat pertama dijalankan, program otomatis membuat folder `data/` berisi data
contoh (8 kamar dan 2 akun staf).

## Akun Demo

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Admin |
| resepsionis | resep123 | Resepsionis |

Password disimpan sebagai hash SHA-256 pada `data/users.json`, bukan teks biasa.
Untuk mengganti akun, masuk sebagai Admin lalu buka menu `11. Kelola akun staf`,
atau hapus isi folder `data/` agar program membuat ulang data contoh.

## Fitur

### Admin
1. Lihat semua kamar
2. Tambah kamar
3. Ubah data kamar
4. Hapus kamar (ditolak bila masih ada reservasi aktif)
5. Ubah status kamar menjadi maintenance atau sebaliknya
6. Cek ketersediaan kamar pada rentang tanggal tertentu
7. Riwayat semua reservasi
8. Rekap pendapatan per bulan
9. Okupansi hotel
10. Statistik per tipe kamar
11. Kelola akun staf (lihat dan tambah)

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
main.py             Entry point, loop login, penanganan error teratas
config.py           Path data, format tanggal, batas login, daftar tipe kamar
models.py           Class User, Kamar, Reservasi (penyimpanan & aturan bisnis)
repository.py       Baca/tulis JSON, pencarian, filter, generator kode reservasi
validasi.py         Validasi input terminal, semua pelemparan ValueError
ui.py               Tabel, format rupiah, garis, dan pesan layar
laporan.py          Rekap pendapatan, okupansi, statistik per tipe
menus.py            Menu Admin dan Resepsionis, alur tiap fitur
test_sistem.py      28 unit test untuk model, validasi, repository, laporan
test_alur_terminal.py  25 skenario terminal end-to-end
data/               kamar.json, reservasi.json, users.json (dibuat otomatis)
_dokumen_bantuan/   Laporan PDF/Word, panduan demo, rekaman terminal, gambar
```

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
```

Pengujian terminal memakai folder data sementara (`HOTEL_DATA_DIR`), jadi data
asli di `data/` tidak pernah tertimpa.

Dokumentasi visual (gambar terminal untuk laporan) dibuat dengan:

```
python _dokumen_bantuan/buat_dokumentasi.py
```

Skrip itu memerlukan Pillow. Pillow hanya dipakai untuk membuat gambar
dokumentasi, tidak dipakai oleh program utama.

## Catatan Data

Data contoh (nama tamu seperti Budi Santoso, Siti Aminah, Dewi Lestari) adalah
data fiktif untuk demonstrasi, bukan data tamu nyata.
