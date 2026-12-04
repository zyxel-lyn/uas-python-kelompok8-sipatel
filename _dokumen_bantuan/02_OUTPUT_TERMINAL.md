# Rekaman Output Terminal (Hasil Eksekusi Program)

Semua blok di bawah adalah keluaran nyata dari `python main.py` saat sistem
dijalankan dengan skrip input otomatis. Tidak ada baris keluaran yang ditulis
manual. Baris input (yang diketik pengguna) tidak muncul di layar karena
terminal memakai `input()`, sama seperti saat dipakai langsung.

---

## 1. Login dan Menu Admin

Perintah: `python main.py`
Input yang diketik: username `admin`, password salah, kemudian `admin123`, lalu menu `1` (daftar kamar), `0` (logout).

```
==========================================================================
                             SISTEM MANAJEMEN HOTEL
         Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala
  ==========================================================================

  Login staf hotel (sisa percobaan: 3)
  Username :   Password :
  [GAGAL] Password salah.

  Login staf hotel (sisa percobaan: 2)
  Username :   Password :
  [OK] Selamat datang, Administrator (Admin).

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 2
  Aktif (dipesan/in) : 2
  Selesai            : 0
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
DAFTAR SELURUH KAMAR
  --------------------------------------------------------------------------
  NO  | NOMOR   | TIPE       | HARGA/MALAM    | KAPASITAS  | STATUS
  --------------------------------------------------------------------------
    1 |     101 | Standard   | Rp 350.000     | 2 org      | tersedia
    2 |     102 | Standard   | Rp 350.000     | 2 org      | tersedia
    3 |     103 | Standard   | Rp 350.000     | 2 org      | tersedia
    4 |     104 | Standard   | Rp 350.000     | 2 org      | tersedia
    5 |     201 | Deluxe     | Rp 500.000     | 3 org      | tersedia
    6 |     202 | Deluxe     | Rp 500.000     | 3 org      | tersedia
    7 |     301 | Suite      | Rp 900.000     | 4 org      | tersedia
    8 |     302 | Suite      | Rp 900.000     | 4 org      | tersedia

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 2
  Aktif (dipesan/in) : 2
  Selesai            : 0
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
  Sampai jumpa, Administrator.

  Anda telah logout.
  Login sebagai staf lain? (y/n):
  Terima kasih. Sampai jumpa.
```

---

## 2. Alur Resepsionis: Reservasi, Check-in, Check-out

Input: login `resepsionis`, menu `2` (buat reservasi kamar 202, 20 sampai 23 Desember 2026), menu `3` (check-in), menu `4` (check-out), `0` (logout).

```
==========================================================================
                             SISTEM MANAJEMEN HOTEL
         Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala
  ==========================================================================

  Login staf hotel (sisa percobaan: 3)
  Username :   Password :
  [OK] Selamat datang, Rina Resepsionis (Resepsionis).

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU RESEPSIONIS                                          | Rina Resepsionis
  ==========================================================================
  --------------------------------------------------------------------------
  Pilihan:
BUAT RESERVASI BARU
  --------------------------------------------------------------------------
  Langkah 1: pilih kamar
  Nomor kamar (ketik b untuk batal):   Kamar 202 - Deluxe - Rp 500.000/malam - kapasitas 3 orang

  Langkah 2: data tamu
  Nama tamu (ketik b untuk batal):   Nomor HP (ketik b untuk batal):   Tanggal check-in (YYYY-MM-DD) (ketik b untuk batal):   Tanggal check-out (YYYY-MM-DD) (ketik b untuk batal):
  Ringkasan reservasi
    Kode          : RSV-0003
    Tamu          : Dewi Lestari (081377788899)
    Kamar         : 202 Deluxe
    Check-in      : 20 Des 2026
    Check-out     : 23 Des 2026
    Jumlah malam  : 3
    Total biaya   : Rp 1.500.000
  Simpan reservasi? (y/n):
  [OK] Reservasi RSV-0003 berhasil dibuat.

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU RESEPSIONIS                                          | Rina Resepsionis
  ==========================================================================
  --------------------------------------------------------------------------
  Pilihan:
CHECK-IN TAMU
  --------------------------------------------------------------------------
  Kode reservasi (contoh RSV-0003) (ketik b untuk batal):   [!] Jadwal check-in baru 20 Des 2026. Check-in lebih awal tetap diproses.
  Tamu  : Dewi Lestari
  Kamar : 202
  Konfirmasi check-in? (y/n):
  [OK] Check-in RSV-0003 berhasil. Selamat menginap, Dewi Lestari.

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU RESEPSIONIS                                          | Rina Resepsionis
  ==========================================================================
  --------------------------------------------------------------------------
  Pilihan:
CHECK-OUT TAMU
  --------------------------------------------------------------------------
  Kode reservasi (ketik b untuk batal):
  --------------------------------------------------------------------------
                              INVOICE CHECK-OUT
  --------------------------------------------------------------------------
  Kode reservasi : RSV-0003
  Nama tamu      : Dewi Lestari
  No. HP         : 081377788899
  Kamar          : 202 (Deluxe)
  --------------------------------------------------------------------------
  Check-in       : 20 Des 2026
  Check-out      : 23 Des 2026
  Jumlah malam   : 3
  Harga/malam    : Rp 500.000
  --------------------------------------------------------------------------
  TOTAL BIAYA    : Rp 1.500.000
  --------------------------------------------------------------------------
  Proses check-out? (y/n):
  [OK] Check-out RSV-0003 selesai. Kamar 202 kembali tersedia.

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU RESEPSIONIS                                          | Rina Resepsionis
  ==========================================================================
  --------------------------------------------------------------------------
  Pilihan:
  Sampai jumpa, Rina Resepsionis.

  Anda telah logout.
  Login sebagai staf lain? (y/n):

  ==========================================================================
                             SISTEM MANAJEMEN HOTEL
         Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala
  ==========================================================================

  Login staf hotel (sisa percobaan: 3)
  Username :
  Login dibatalkan.

  Terima kasih. Sampai jumpa.
```

---

## 3. Laporan Admin Setelah Ada Reservasi Selesai

Input: login `admin`, menu `8` (rekap pendapatan), `9` (okupansi), `10` (statistik tipe), `7` (riwayat), `0` (logout).

```
==========================================================================
                             SISTEM MANAJEMEN HOTEL
         Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala
  ==========================================================================

  Login staf hotel (sisa percobaan: 3)
  Username :   Password :
  [OK] Selamat datang, Administrator (Admin).

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
REKAP PENDAPATAN PER BULAN
  --------------------------------------------------------------------------
  BULAN (YYYY-MM)  | JUMLAH RESERVASI  | TOTAL PENDAPATAN
  --------------------------------------------------------------------------
  2026-12          |                 1 | Rp 1.500.000
  --------------------------------------------------------------------------
  TOTAL KESELURUHAN: Rp 1.500.000

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
OKUPANSI HOTEL SAAT INI
  --------------------------------------------------------------------------
  Kamar terisi   : 1 dari 8 kamar
  Okupansi       : 12.5%
  [#####-----------------------------------]
  Kosong siap jual  : 7
  Terisi tamu       : 1
  Maintenance       : 0

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
STATISTIK PER TIPE KAMAR
  --------------------------------------------------------------------------
  TIPE         | JUMLAH KAMAR  | TERJUAL (MALAM)  | PENDAPATAN
  --------------------------------------------------------------------------
  Deluxe       |             2 |                3 | Rp 1.500.000
  Standard     |             4 |                0 | Rp 0
  Suite        |             2 |                0 | Rp 0

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
RIWAYAT RESERVASI
  --------------------------------------------------------------------------
  Filter (1=Semua, 2=Hanya selesai) [1]:   KODE       | TAMU               | KAMAR   | CHECK-IN     | CHECK-OUT    | STATUS      | TOTAL
  --------------------------------------------------------------------------
  RSV-0003   | Dewi Lestari       |     202 | 20 Des 2026  | 23 Des 2026  | selesai     | Rp 1.500.000
  RSV-0002   | Siti Aminah        |     201 | 07 Des 2026  | 09 Des 2026  | dipesan     | Rp 1.000.000
  RSV-0001   | Budi Santoso       |     101 | 04 Des 2026  | 06 Des 2026  | checkin     | Rp 700.000
  Total 3 reservasi ditampilkan, urut dari check-in terbaru.

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
  Sampai jumpa, Administrator.

  Anda telah logout.
  Login sebagai staf lain? (y/n):
  Terima kasih. Sampai jumpa.
```

---

## 4. Penanganan Input Salah

Input: menu `2` tambah kamar dengan harga `abc`, lalu membuat reservasi dengan check-out sebelum check-in.

```
==========================================================================
                             SISTEM MANAJEMEN HOTEL
         Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala
  ==========================================================================

  Login staf hotel (sisa percobaan: 3)
  Username :   Password :
  [OK] Selamat datang, Administrator (Admin).

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
TAMBAH KAMAR BARU
  --------------------------------------------------------------------------
  Nomor kamar (contoh 105) (ketik b untuk batal):   Tipe (Standard/Deluxe/Suite) (ketik b untuk batal):   Harga per malam (contoh 350000) (ketik b untuk batal):
  [GAGAL] Harga harus berupa angka bulat, bukan 'abc'.

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU ADMIN                                                | Administrator
  ==========================================================================

RINGKASAN
  --------------------------------------------------------------------------
  Total kamar        : 8
  Total reservasi    : 3
  Aktif (dipesan/in) : 2
  Selesai            : 1
  Dibatalkan         : 0
  Okupansi saat ini  : 12.5%

  --------------------------------------------------------------------------
  Pilihan:
  Sampai jumpa, Administrator.

  Anda telah logout.
  Login sebagai staf lain? (y/n):

  ==========================================================================
                             SISTEM MANAJEMEN HOTEL
         Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala
  ==========================================================================

  Login staf hotel (sisa percobaan: 3)
  Username :   Password :
  [OK] Selamat datang, Rina Resepsionis (Resepsionis).

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU RESEPSIONIS                                          | Rina Resepsionis
  ==========================================================================
  --------------------------------------------------------------------------
  Pilihan:
BUAT RESERVASI BARU
  --------------------------------------------------------------------------
  Langkah 1: pilih kamar
  Nomor kamar (ketik b untuk batal):   Kamar 103 - Standard - Rp 350.000/malam - kapasitas 2 orang

  Langkah 2: data tamu
  Nama tamu (ketik b untuk batal):   Nomor HP (ketik b untuk batal):   Tanggal check-in (YYYY-MM-DD) (ketik b untuk batal):   Tanggal check-out (YYYY-MM-DD) (ketik b untuk batal):
  [GAGAL] Tanggal check-out harus setelah tanggal check-in.

  Tekan Enter untuk melanjutkan...

  ==========================================================================
  MENU RESEPSIONIS                                          | Rina Resepsionis
  ==========================================================================
  --------------------------------------------------------------------------
  Pilihan:
  Sampai jumpa, Rina Resepsionis.

  Anda telah logout.
  Login sebagai staf lain? (y/n):
  Terima kasih. Sampai jumpa.
```

---
