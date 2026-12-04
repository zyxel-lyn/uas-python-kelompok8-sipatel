# DRAF LAPORAN UAS - SIPATEL (Kelompok 8)

> **Status: DRAF, belum siap dikumpulkan.**
> Naskah ini disusun berdasarkan kode yang benar-benar ada di folder project.
> Bacalah ulang, sesuaikan gaya bahasa kampus, isi bagian yang ditandai
> `[ISI SESUAI KAMPUS]`, lalu ekspor ke PDF.

---

# HALAMAN SAMPUL

**SIPATEL: SISTEM MANAJEMEN HOTEL BERBASIS COMMAND LINE INTERFACE (CLI) MENGGUNAKAN BAHASA PEMROGRAMAN PYTHON**

Laporan Ujian Akhir Semester - Praktikum Pemrograman 2

Disusun oleh Kelompok 8:

| No | Nama | NIM |
|---|---|---|
| 1 | Wildanun Mukhallid | 2408007010048 |
| 2 | Ariel Khairawan | 2408007010066 |
| 3 | Rafqa Dhevriansari | 2408007010021 |
| 4 | Nurul Isma | 2408007010014 |

PROGRAM STUDI [ISI SESUAI KAMPUS]
FAKULTAS MATEMATIKA DAN ILMU PENGETAHUAN ALAM
[BESTARIJAT KAMPUS]
TAHUN AKADEMIK [ISI SESUAI KAMPUS]

---

# BAB I. PENDAHULUAN

## 1.1 Latar Belakang

Pengelolaan hotel melibatkan banyak pencatatan yang berulang: data kamar, data
reservasi, proses kedatangan tamu, proses kepulangan tamu, serta perhitungan
biaya menginap. Pada hotel kecil, pencatatan seperti ini sering masih dilakukan
secara manual menggunakan buku atau lembar kerja. Cara tersebut menimbulkan tiga
masalah: data kamar dan reservasi mudah saling bertentangan, biaya menginap
harus dihitung ulang setiap kali tamu keluar, dan riwayat menginap sulit dicari
kembali ketika diperlukan.

Praktikum Pemrograman 2 mempelajari dasar-dasar Python, mulai dari tipe data,
percabangan, pengulangan, struktur data seperti list dan dictionary, sampai
pemrograman berorientasi objek dan penanganan kesalahan. Ujian Akhir Semester
diminta untuk menerapkan materi tersebut pada satu sistem yang dijalankan
melalui terminal. Kelompok 8 memilih tema Sistem Manajemen Hotel karena tema ini
memiliki alur kerja yang jelas, mudah dibuktikan kebenarannya, dan seluruh
fitur minimumnya dapat ditangani menggunakan materi praktikum tanpa library
tambahan.

## 1.2 Rumusan Masalah

1. Bagaimana merancang sistem manajemen hotel yang dapat dijalankan melalui
   terminal dengan dua peran pengguna yang hak aksesnya berbeda?
2. Bagaimana menyimpan data kamar, reservasi, dan pengguna sehingga data tetap
   tersedia setelah program ditutup?
3. Bagaimana menghitung biaya menginap dan mencegah dua reservasi memakai kamar
   yang sama pada tanggal yang beririsan?
4. Bagaimana menerapkan minimal lima modul materi praktikum secara nyata pada
   program, bukan hanya dalam laporan?

## 1.3 Tujuan

1. Membangun sistem manajemen hotel berbasis CLI dengan peran Admin dan
   Resepsionis yang memiliki menu berbeda.
2. Menyimpan data pada berkas JSON agar data tetap ada di antara dua sesi
   program.
3. Menghitung biaya menginap secara otomatis dan menolak reservasi yang
   tanggalnya bentrok dengan reservasi lain pada kamar yang sama.
4. Menerapkan sembilan modul praktikum (Modul 2, 4, 5, 6, 7, 8, 11, 13, dan 14)
   pada bagian program yang dapat ditunjukkan.

## 1.4 Manfaat

Bagi pengguna, sistem ini menyimpan data kamar dan reservasi secara terpusat
serta menghitung biaya menginap tanpa salah hitung. Bagi anggota kelompok,
project ini menjadi latihan menyusun program Python dengan pembagian lapisan
(model, penyimpanan, validasi, tampilan, menu) dan pengujian otomatis.

---

# BAB II. DESKRIPSI DAN PERANCANGAN SISTEM

## 2.1 Gambaran Umum Sistem

SIPATEL adalah program Python yang dijalankan dari terminal dengan perintah
`python main.py`. Program tidak memerlukan koneksi internet atau library
tambahan. Data disimpan pada tiga berkas JSON di dalam folder `data/`:

- `kamar.json`, berisi daftar kamar.
- `reservasi.json`, berisi daftar reservasi.
- `users.json`, berisi akun staf beserta hash password.

Alur kerja utama pengguna adalah: membuka program, login, memilih menu sesuai
peran, menjalankan satu proses, lalu kembali ke menu atau logout.

## 2.2 Peran Pengguna dan Hak Akses

| Kemampuan | Admin | Resepsionis |
|---|---|---|
| Login ke sistem | Ya | Ya |
| Melihat daftar kamar | Ya | Ya |
| Menambah, mengubah, menghapus kamar | Ya | Tidak |
| Mengubah status kamar menjadi maintenance | Ya | Tidak |
| Membuat reservasi | Tidak | Ya |
| Check-in dan check-out | Tidak | Ya |
| Membatalkan reservasi | Ya | Ya |
| Melihat riwayat reservasi | Ya | Ya |
| Rekap pendapatan dan okupansi | Ya | Tidak |
| Mengelola akun staf | Ya | Tidak |

Pembedaan ini bukan sekadar tampilan: menu Resepsionis disusun dari daftar
`MENU_RESEPSIONIS` yang tidak memuat fungsi tambah, ubah, atau hapus kamar,
sehingga pusat aksesnya tidak ada pada peran tersebut.

## 2.3 Alur Kerja

Alur utama reservasi sampai pembayaran:

```
Tamu datang  ->  Resepsionis cek ketersediaan kamar (tanggal tertentu)
             ->  Resepsionis membuat reservasi (kode RSV-XXXX, status 'dipesan')
             ->  Tamu datang, check-in (status 'checkin')
             ->  Tamu keluar, check-out (status 'selesai', invoice dicetak)
             ->  Kamar kembali bebas pada tanggal setelahnya
```

Alur status reservasi:

```
dipesan ----check-in---> checkin ----check-out---> selesai
   |
   +----batal----> dibatalkan
```

Reservasi berstatus `dipesan` dan `checkin` dianggap menahan kamar pada rentang
tanggalnya. Reservasi `dibatalkan` dan `selesai` tidak menahan kamar lagi.

## 2.4 Perancangan Fitur

### 2.4.1 Fitur Minimum Wajib (sesuai instruksi)

| No | Ketentuan instruksi | Wujud pada program |
|---|---|---|
| 1 | Login dengan menu berbeda per role | `menus.login()` dan daftar `MENU_ADMIN` / `MENU_RESEPSIONIS` |
| 2 | Admin menambah, melihat, mengubah, menghapus kamar | `tambah_kamar()`, `lihat_daftar_kamar()`, `ubah_kamar()`, `hapus_kamar()` |
| 3 | Resepsionis melihat ketersediaan dan membuat reservasi | `cek_ketersediaan()`, `buat_reservasi()` |
| 4 | Sistem mencatat check-in dan check-out | `check_in()`, `check_out()` |
| 5 | Menghitung biaya menginap | `Reservasi.total_biaya` (harga x jumlah malam) |
| 6 | Menampilkan riwayat reservasi | `lihat_riwayat()` dan `Repository.riwayat()` |

### 2.4.2 Fitur Tambahan (nilai kreativitas)

1. Pengecekan ketersediaan berdasarkan rentang tanggal, bukan hanya status statis.
2. Pencegahan reservasi bentrok, dengan menyebut kode reservasi yang bentrok.
3. Reservasi dapat dibatalkan dan kamar langsung bebas kembali.
4. Status kamar `maintenance` untuk kamar yang sedang diperbaiki.
5. Invoice check-out dicetak di terminal.
6. Rekap pendapatan per bulan, okupansi, dan statistik per tipe kamar.
7. Password staf disimpan sebagai hash SHA-256, bukan teks biasa.
8. Pembatasan tiga kali login gagal per sesi.
9. Pencarian reservasi berdasarkan nama atau kode.
10. Pencarian kamar berdasarkan tipe dan harga maksimum.
11. Pencadangan otomatis berkas data yang rusak (`.rusak`) agar tidak hilang.
12. Admin dapat menambah akun staf baru.

## 2.5 Rancangan Struktur Program

```
main.py            titik masuk, loop login, penanganan error paling atas
config.py          path data, format tanggal, batas login, daftar tipe kamar
models.py          class User, Kamar, Reservasi (data + aturan bisnis)
repository.py      baca/tulis JSON, pencarian, filter, generator kode
validasi.py        validasi input, satu-satunya tempat melempar ValueError
ui.py              tabel, format rupiah, garis, pesan layar
laporan.py         perhitungan pendapatan, okupansi, statistik
menus.py           menu Admin dan Resepsionis, alur setiap fitur
```

Pemisahan ini dibuat untuk dua alasan: (1) aturan bisnis dapat diuji tanpa
terminal, dan (2) jika tampilan diubah, logika data tidak perlu disentuh.

## 2.6 Rancangan Data

Contoh satu record kamar:

```json
{
  "nomor": "101",
  "tipe": "Standard",
  "harga": 350000,
  "kapasitas": 2,
  "status": "tersedia"
}
```

Contoh satu record reservasi:

```json
{
  "kode": "RSV-0003",
  "nama_tamu": "Dewi Lestari",
  "no_hp": "081377788899",
  "nomor_kamar": "202",
  "checkin": "2026-12-20",
  "checkout": "2026-12-23",
  "status": "selesai",
  "harga_per_malam": 500000,
  "dibatalkan_oleh": "",
  "selesai_pada": "2026-12-04 02:48"
}
```

Harga per malam disalin ke reservasi saat reservasi dibuat. Tujuannya agar
invoice lama tetap benar walaupun harga kamar berubah di kemudian hari.

---

# BAB III. IMPLEMENTASI SISTEM

## 3.1 Cara Menjalankan Program

Prasyarat: Python 3.10 atau versi lebih baru. Tidak ada paket yang perlu
dipasang. Perintah:

```
python main.py
```

Akun bawaan:

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Admin |
| resepsionis | resep123 | Resepsionis |

## 3.2 Fitur yang Dibuat

### 3.2.1 Login dan Pembedaan Menu

`menus.login()` meminta username dan password, meng-hash password dengan
SHA-256, lalu membandingkannya dengan hash pada `users.json`.
Bila gagal tiga kali, sesi ditutup. Setelah login, `menus.jalan_menu()` memilih
daftar menu berdasarkan `user.role`.

Output saat login gagal lalu berhasil (potongan):

```
  Login staf hotel (sisa percobaan: 3)
  Username :   Password :
  [GAGAL] Password salah.

  Login staf hotel (sisa percobaan: 2)
  Username :   Password :
  [OK] Selamat datang, Administrator (Admin).
```

### 3.2.2 Pengelolaan Kamar (Admin)

`tambah_kamar()` memvalidasi nomor kamar, tipe, harga, dan kapasitas sebelum
menyimpan. `hapus_kamar()` menolak penghapusan bila kamar masih terikat
reservasi aktif. `ubah_status_kamar()` memindahkan status antara `tersedia`
dan `maintenance` dengan aturan yang sama.

### 3.2.3 Reservasi (Resepsionis)

`buat_reservasi()` meminta nomor kamar, data tamu, lalu rentang tanggal.
Sebelum disimpan, reservasi calon dibandingkan dengan seluruh reservasi aktif
melalui `Repository.bentrok()`. Jika ada irisan tanggal, reservasi ditolak dan
kode reservasi yang bentrok disebutkan.

Biaya dihitung otomatis:

```
    Kode          : RSV-0003
    Tamu          : Dewi Lestari (081377788899)
    Kamar         : 202 Deluxe
    Check-in      : 20 Des 2026
    Check-out     : 23 Des 2026
    Jumlah malam  : 3
    Total biaya   : Rp 1.500.000
```

### 3.2.4 Check-in dan Check-out

`check_in()` hanya menerima reservasi berstatus `dipesan`. `check_out()` hanya
menerima reservasi berstatus `checkin`, mencetak invoice, lalu mengubah status
menjadi `selesai` dan menyimpannya ke berkas.

### 3.2.5 Laporan

`laporan.tampil_pendapatan()` menghitung total biaya seluruh reservasi
berstatus `selesai`, dikelompokkan per bulan check-in.
`laporan.okupansi_kamar()` menghitung jumlah kamar unik yang sedang terisi
dibagi total kamar dikali 100.

Contoh keluaran:

```
  BULAN (YYYY-MM)  | JUMLAH RESERVASI  | TOTAL PENDAPATAN
  --------------------------------------------------------------------------
  2026-12          |                 1 | Rp 1.500.000
  --------------------------------------------------------------------------
  TOTAL KESELURUHAN: Rp 1.500.000
```

## 3.3 Penerapan Modul Praktikum

Kelompok memilih sembilan modul. Semua di bawah ini benar-benar dipakai saat
program dijalankan.

### 3.3.1 Modul 2: Tipe Data

Harga kamar disimpan sebagai bilangan bulat (`int`), bukan `float`, karena
rupiah tidak memakai pecahan. Status ketersediaan diekspresikan lewat fungsi
yang mengembalikan `bool`.

```python
@dataclass
class Kamar:
    nomor: str
    tipe: str
    harga: int
    kapasitas: int
    status: str = "tersedia"

    def bisa_dipesan(self) -> bool:
        return self.status == "tersedia"
```

### 3.3.2 Modul 4: Operator

Operator pengurangan dipakai untuk menghitung jumlah malam, sedangkan operator
perbandingan dipakai untuk memeriksa irisan tanggal.

```python
@property
def jumlah_malam(self) -> int:
    selisih = self.tanggal_checkout - self.tanggal_checkin
    return selisih.days

@property
def total_biaya(self) -> int:
    return self.harga_per_malam * self.jumlah_malam
```

Pengecekan bentrok memakai `<` (bukan `<=`) karena tamu yang keluar pagi dan
tamu yang masuk siang pada tanggal yang sama tidak dianggap bentrok:

```python
return self.tanggal_checkin < checkout_baru and checkin_baru < self.tanggal_checkout
```

### 3.3.3 Modul 5: Kondisi

Percabangan menentukan menu yang ditampilkan sesuai peran, sekaligus menentukan
peringatan atau penolakan pada validasi.

```python
if user.role == "admin":
    daftar_menu = MENU_ADMIN
else:
    daftar_menu = MENU_RESEPSIONIS
```

### 3.3.4 Modul 6: Pengulangan

`while` menjaga menu tetap tampil sampai pengguna memilih `0`, dan `for` dipakai
untuk mencetak setiap baris tabel.

```python
while True:
    header_menu(user)
    ...
    kode = minta_menu()
    if kode == "0":
        return
```

```python
for index, kamar in enumerate(daftar_kamar, start=1):
    ui.tabel_baris([...])
```

### 3.3.5 Modul 7: Angka dan String

Format rupiah memakai format string bawaan Python, lalu pemisah ribuan koma
diganti titik agar sesuai kebiasaan Indonesia.

```python
def rupiah(nilai: int) -> str:
    return f"Rp {nilai:,.0f}".replace(",", ".")
```

### 3.3.6 Modul 8: List

Seluruh data kamar dan reservasi disimpan sebagai `list` objek. Pencarian dan
penyaringan memakai loop dan list comprehension.

```python
def cari_kamar_berdasarkan_tipe(self, tipe: str) -> list[Kamar]:
    tipe_lower = tipe.strip().lower()
    return [k for k in self.kamar if k.tipe.lower() == tipe_lower]
```

### 3.3.7 Modul 11: Dictionary

Setiap record di JSON adalah `dict` dengan pasangan kunci-nilai. Rekap
pendapatan juga memakai `dict` sebagai wadah pengelompokan per bulan.

```python
rekap: dict[str, int] = {}
for reservasi in repo.reservasi:
    if reservasi.status != "selesai":
        continue
    bulan = reservasi.checkin[:7]
    rekap[bulan] = rekap.get(bulan, 0) + reservasi.total_biaya
```

### 3.3.8 Modul 13: Object dan Class

Ada tiga kelas data (`User`, `Kamar`, `Reservasi`) dan satu kelas layanan
(`Repository`). Setiap kelas memiliki `__init__`, method, dan method bantu
`to_dict()` serta `from_dict()` untuk berhubungan dengan JSON.

```python
@dataclass
class Reservasi:
    kode: str
    nama_tamu: str
    ...
    def ubah_status(self, status_baru: str, oleh: str = "") -> None:
        if status_baru not in STATUS_RESERVASI:
            raise ValueError(f"Status reservasi tidak dikenal: {status_baru}")
        self.status = status_baru
```

### 3.3.9 Modul 14: Error dan Exception

Ada tiga lapis penanganan: `ValueError` untuk input tidak sah, `FileNotFoundError`
dan `json.JSONDecodeError` untuk berkas data, serta penangkap terakhir di
`main.main()` agar kesalahan tak terduga tidak menampilkan traceback ke pengguna.

```python
try:
    with open(path, "r", encoding="utf-8") as berkas:
        isi = json.load(berkas)
except FileNotFoundError:
    return []
except json.JSONDecodeError:
    cadangan = path.with_suffix(".rusak")
    path.replace(cadangan)
    return []
```

## 3.4 Pembagian Fungsi Program

| Berkas | Baris | Isi utama | Penanggung jawab |
|---|---|---|---|
| `config.py` | 34 | konstanta dan path | Wildanun M. |
| `models.py` | 206 | 3 kelas data | Wildanun M. |
| `main.py` | 64 | titik masuk dan loop login | Wildanun M. |
| `repository.py` | 259 | baca/tulis JSON, pencarian | Ariel K. |
| `validasi.py` | 145 | validasi input | Ariel K. |
| `laporan.py` | 159 | rekap dan statistik | Rafqa D. |
| `menus.py` | 787 | seluruh menu (admin + resepsionis) | Rafqa D. (admin), Nurul I. (resepsionis) |
| `ui.py` | 128 | tabel dan format tampilan | Nurul I. |
| `test_sistem.py` | 260 | 28 pengujian unit | bersama |
| `test_alur_terminal.py` | 251 | 25 skenario terminal | bersama |

Keterangan: jumlah baris dipakai sebagai gambaran kasar, bukan ukuran
kontribusi.

## 3.5 Dokumentasi Program Saat Dijalankan

Rekaman lengkap layar terminal ada pada `_dokumen_bantuan/02_OUTPUT_TERMINAL.md`.
Potongan alur resepsionis:

```
BUAT RESERVASI BARU
  Langkah 1: pilih kamar
  Nomor kamar (ketik b untuk batal):   Kamar 202 - Deluxe - Rp 500.000/malam - kapasitas 3 orang

  Langkah 2: data tamu
  ...
  [OK] Reservasi RSV-0003 berhasil dibuat.

CHECK-IN TAMU
  Tamu  : Dewi Lestari
  Kamar : 202
  [OK] Check-in RSV-0003 berhasil. Selamat menginap, Dewi Lestari.

INVOICE CHECK-OUT
  Kode reservasi : RSV-0003
  Nama tamu      : Dewi Lestari
  Kamar          : 202 (Deluxe)
  Jumlah malam   : 3
  Harga/malam    : Rp 500.000
  TOTAL BIAYA    : Rp 1.500.000
  [OK] Check-out RSV-0003 selesai. Kamar 202 kembali tersedia.
```

---

# BAB IV. PENGUJIAN DAN PEMBAHASAN

## 4.1 Metode Pengujian

Pengujian dilakukan pada dua tingkat:

1. **Pengujian unit** (`test_sistem.py`), menguji model, validasi, repository,
   dan laporan tanpa antarmuka. Hasil: 28 dari 28 lulus.
2. **Pengujian alur terminal** (`test_alur_terminal.py`), menjalankan `main.py`
   sebagai proses terpisah dan memberi input seperti ketikan pengguna, lalu
   memeriksa keluaran layar. Hasil: 25 dari 25 skenario lulus.

Pengujian alur terminal mengarahkan folder data ke folder sementara, sehingga
data asli tidak tertimpa selama pengujian.

## 4.2 Tabel Skenario dan Hasil Pengujian

| No | Skenario | Input | Hasil yang diharapkan | Hasil sesungguhnya | Status |
|---|---|---|---|---|---|
| 1 | Login password salah satu kali | `admin` / `salahsekali` | pesan gagal, kembali ke prompt | `[GAGAL] Password salah.`, sisa percobaan berkurang | Lulus |
| 2 | Menu berbeda per role | login `resepsionis` | menu kelola kamar tidak ada | tidak ada menu tambah/ubah/hapus kamar | Lulus |
| 3 | Harga kamar bukan angka | `abc` | ditolak, minta ulang | `Harga harus berupa angka bulat, bukan 'abc'.` | Lulus |
| 4 | Harga kamar dengan titik ribuan | `400.000` | diterima dan disimpan | kamar 105 tersimpan, harga 400000 | Lulus |
| 5 | Hapus kamar yang punya reservasi aktif | kamar `101` | ditolak | `Kamar 101 tidak bisa dihapus, masih terikat reservasi aktif (RSV-0001).` | Lulus |
| 6 | Reservasi dengan check-out sebelum check-in | `2026-12-20` lalu `2026-12-15` | ditolak | `Tanggal check-out harus setelah tanggal check-in.` | Lulus |
| 7 | Reservasi bentrok pada kamar sama | kamar `201`, 21 sampai 23 Des | ditolak, kode bentrok disebut | `Kamar 201 sudah dibooking pada tanggal itu (kode RSV-0002 ...)` | Lulus |
| 8 | Check-in lalu check-out 3 malam Deluxe | kamar `202`, 20 sampai 23 Des | total `Rp 1.500.000` | invoice menampilkan `Rp 1.500.000` | Lulus |
| 9 | Check-in ulang pada reservasi selesai | `RSV-0004` | ditolak | `Reservasi RSV-0004 berstatus 'selesai', tidak bisa check-in.` | Lulus |
| 10 | Menu diisi huruf | `abc` | tidak crash, minta ulang | `Nomor menu tidak ada di daftar. Coba lagi.` | Lulus |
| 11 | Berkas data rusak | `kamar.json` berisi teks bukan JSON | program tetap jalan, berkas dicadangkan | program masuk menu, terbentuk `kamar.rusak` | Lulus |
| 12 | Tiga kali login gagal | salah tiga kali | sesi ditutup | `Terlalu banyak percobaan gagal. Sesi ditutup.` | Lulus |
| 13 | Batalkan reservasi | `RSV-0002` | status dibatalkan, kamar bebas | riwayat menampilkan status `dibatalkan` | Lulus |
| 14 | Input kosong pada nomor kamar | Enter langsung | ditolak | `Nomor kamar tidak boleh kosong.` | Lulus |
| 15 | Format tanggal salah | `10-12-2026` | ditolak | `Tanggal check-in harus berformat YYYY-MM-DD` | Lulus |

## 4.3 Bukti Program Berjalan

Hasil eksekusi `python test_sistem.py`:

```
Ran 28 tests in 0.028s

OK
```

Hasil eksekusi `python test_alur_terminal.py`:

```
HASIL AKHIR: 25/25 skenario terminal lulus
```

Rekaman layar lengkap: `_dokumen_bantuan/02_OUTPUT_TERMINAL.md`.

## 4.4 Pembahasan Aturan Bentrok Tanggal

Aturan ini paling banyak memakan waktu. Pendekatan pertama memakai
perbandingan `<=`, sehingga tamu yang check-out tanggal 13 dan tamu baru yang
check-in tanggal 13 dianggap bentrok. Akibatnya kamar terlihat kosong padahal
sebenarnya bisa langsung dipakai pada hari yang sama. Perbaikannya: irisan
dihitung dengan `<`, sesuai kenyataan bahwa pagi keluar dan siang masuk bukan
pemakaian bersamaan. Keputusan ini diuji secara khusus pada
`test_checkout_sama_dengan_checkin_baru_tidak_bentrok`.

## 4.5 Kendala dan Solusi

| No | Kendala | Penyebab | Solusi |
|---|---|---|---|
| 1 | Program berhenti dengan pesan `EOFError` saat pengujian otomatis tanpa input | `input()` melempar `EOFError` bila aliran input habis | ditambahkan penangkap di `minta_input()` dan `minta_menu()`; di menu utama dianggap logout |
| 2 | Perintah Enter terdobel setelah pesan error | `pause()` dipanggil di blok `finally` sekaligus di menu | `pause()` hanya dipanggil pada jalur sukses |
| 3 | Data terlihat kosong setelah menyimpan | data awal dibuat ulang kalau daftar pengguna kosong | syarat data awal diubah memeriksa daftar kamar |
| 4 | Perubahan kamar setengah jadi ikut tersimpan | objek di memori sudah diubah sebelum validasi selesai | `repo.muat()` dipanggil ulang saat validasi gagal |
| 5 | Berkas data rusak membuat program berhenti total | `json.load` melempar `JSONDecodeError` | berkas rusak dicadangkan ke `.rusak` dan diganti data kosong |

Kendala nomor 1 sampai 3 ditemukan justru karena adanya pengujian otomatis.
Hal ini menunjukkan pengujian membantu menemukan kesalahan yang tidak terlihat
saat program dicoba manual.

---

# BAB V. PENUTUP

## 5.1 Kesimpulan

1. Sistem manajemen hotel berbasis CLI berhasil dibangun dengan dua peran,
   Admin dan Resepsionis, yang hak aksesnya dibatasi pada tingkat menu dan
   fungsi, bukan hanya tampilan.
2. Penyimpanan berbasis JSON membuat data tetap tersedia di antara dua sesi,
   dan berkas yang rusak ditangani tanpa menghentikan program.
3. Perhitungan biaya menginap dan pencegahan bentrok tanggal berjalan sesuai
   aturan hotel yang diuji pada 28 pengujian unit dan 25 skenario terminal.
4. Sembilan modul praktikum diterapkan pada kode yang benar-benar dijalankan,
   dan setiap penerapannya dapat ditunjukkan pada berkas dan fungsi tertentu.

## 5.2 Saran Pengembangan

1. Mengubah penyimpanan ke SQLite agar dapat menangani data lebih besar dan
   pemakaian bersamaan oleh beberapa kasir.
2. Menambahkan fitur pembayaran dan cetak bukti pembayaran berformat PDF.
3. Menambahkan pencatatan siapa melakukan tindakan apa (audit log).
4. Menambahkan antarmuka grafis bila suatu saat dibutuhkan, tanpa mengubah
   lapisan model dan repository.
5. Menambahkan pengelolaan beberapa cabang hotel.

---

# LAMPIRAN

1. Kode program lengkap (`_dokumen_bantuan/lampiran_kode/`).
2. Rekaman keluaran terminal (`_dokumen_bantuan/02_OUTPUT_TERMINAL.md`).
3. Daftar fungsi per berkas (`menus.py` 27 fungsi, `validasi.py` 10 fungsi,
   `ui.py` 16 fungsi, `laporan.py` 6 fungsi, `repository.py` 2 fungsi + 21 method,
   `models.py` 3 kelas dengan 15 method).
4. Tabel pengujian (Bab IV, bagian 4.2).
5. Naskah video (`_dokumen_bantuan/01_BUKU_PANDUAN_DEMO.md`).
