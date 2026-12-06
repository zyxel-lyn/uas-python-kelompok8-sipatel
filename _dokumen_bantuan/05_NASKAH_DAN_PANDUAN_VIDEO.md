# Naskah dan Panduan Video UAS SIPATEL (Kelompok 8)

Dokumen ini dipakai saat merekam video presentasi. Instruksi UAS meminta video
maksimal 10 menit yang menampilkan identitas kelompok, judul project, cara
menjalankan program, demonstrasi fitur tiap peran, dan penjelasan penerapan
minimal lima modul praktikum.

Naskah di bawah berdurasi sekitar **5 menit bicara**. Sisanya dipakai untuk
waktu mengetik dan berpindah layar, sehingga total aman di bawah 10 menit.

---

## 1. Persiapan Sebelum Merekam

Lakukan berurutan, jangan dilewati.

**1.1 Kembalikan data ke kondisi awal**

```
cd "UAS_Python_Kelompok8_SistemManajemenHotel"
```

Hapus tiga berkas di folder `data/` (`kamar.json`, `reservasi.json`, `users.json`),
lalu jalankan `python main.py`, tekan Enter sampai program keluar. Data contoh
terbentuk ulang: 8 kamar, 2 akun, 2 reservasi.

**1.2 Alat yang harus siap**

| Alat | Keterangan |
|---|---|
| Dua jendela terminal | Satu untuk CLI, satu untuk server web |
| Peramban | Chrome atau Edge, satu tab kosong |
| Editor kode | VS Code dengan folder project sudah terbuka |
| Perangkat rekam | OBS, atau rekaman layar bawaan sistem |
| Mikrofon | Headset lebih baik daripada mikrofon bawaan laptop |

**1.3 Setel tampilan**

- Font terminal diperbesar sampai nyaman dibaca (Ctrl dan scroll).
- Font editor diperbesar ke 16 atau 18.
- Tutup notifikasi, jam, dan tab lain yang tidak dipakai.
- Atur resolusi rekaman 1920x1080 bila memungkinkan.

**1.4 Latihan kering**

Rekam 2 menit pertama saja. Tonton ulang, periksa apakah suara terdengar jelas
dan terminal terbaca. Perbaiki, baru rekam versi penuh.

---

## 2. Urutan Adegan, Durasi, dan Pembagian Tugas

| No | Adegan | Penjelas | Narasi | Perkiraan |
|---|---|---|---|---|
| 1 | Pembukaan dan identitas | Wildanun | 1.1 | 30 detik |
| 2 | Cara menjalankan, dua antarmuka | Wildanun | 1.2 | 40 detik |
| 3 | Login dan bagian Admin | Rafqa | 1.3 | 70 detik |
| 4 | Aturan penyimpanan dan bentrok tanggal | Ariel | 1.4 | 50 detik |
| 5 | Bagian Resepsionis di terminal | Nurul | 1.5 | 70 detik |
| 6 | Bagian Resepsionis di peramban | Nurul | 1.6 | 60 detik |
| 7 | Penerapan modul praktikum | Wildanun | 1.7 | 70 detik |
| 8 | Hasil pengujian | Wildanun | 1.8 | 30 detik |
| 9 | Penutup | Wildanun | 1.9 | 30 detik |

Saat adegan 3 sampai 6, penjelas memegang kendali layar. Anggota lain diam saja.
Jangan saling menyela, karena suara tumpang tindih merusak nilai kejelasan.

---

## 3. Naskah Lengkap

### Adegan 1: Pembukaan dan Identitas

**Yang tampil:** kamera atau layar judul berisi nama kelompok, judul project,
dan keempat nama dengan NIM.

**Narasi (Wildanun, 26 detik):**

> Selamat pagi, kami Kelompok 8 dari Praktikum Pemrograman 2. Saya Wildanun
> Mukhallid, NIM 2408007010048. Anggota kelompok kami Ariel Khairawan, Rafqa
> Dhevriansari, dan Nurul Isma. Project kami SIPATEL, Sistem Manajemen Hotel.
> Masalah yang kami selesaikan sederhana: pencatatan kamar dan reservasi secara
> manual membuat biaya menginap dihitung ulang setiap kali tamu keluar, dan dua
> reservasi bisa memakai kamar yang sama pada tanggal yang sama. Sistem ini
> menyelesaikan itu.

### Adegan 2: Cara Menjalankan Program

**Aksi:** terminal 1 tampil. Ketik `python main.py`, tampilkan layar login.
Lalu terminal 2, ketik `python web_app.py`, biarkan baris alamat muncul.

**Narasi (Wildanun, 23 detik):**

> Ada dua antarmuka yang berbagi satu sistem. Yang pertama terminal, saya
> jalankan dengan python main.py. Yang kedua peramban, dijalankan dengan
> python web_app.py. Keduanya membaca berkas data yang sama, dan aturannya juga
> satu, ada di layanan.py. Jadi kalau saya ubah data di terminal, peramban
> langsung melihatnya, dan sebaliknya. Program ini tidak butuh pip install,
> semuanya modul bawaan Python.

**Aksi lanjutan:** tab peramban dibuka ke `127.0.0.1:8000`, halaman masuk tampil.
Kembali ke terminal untuk adegan berikutnya.

### Adegan 3: Login dan Bagian Admin (Terminal)

**Aksi:**
1. Ketik `admin`, lalu sandi salah sekali. Tunjukkan pesan penolakan.
2. Ketik `admin` dan `admin123`. Menu Admin tampil.
3. Menu 1, lihat daftar kamar. Tekan Enter.
4. Menu 2, tambah kamar: nomor `105`, tipe `Standard`, harga `abc`.
   Tunjukkan penolakan. Lalu ulangi dengan harga `400.000`, kapasitas `2`.
5. Menu 4, hapus kamar `101`. Tunjukkan penolakan karena reservasi aktif.
6. Menu 0 untuk keluar sementara.

**Narasi (Rafqa, 37 detik):**

> Saya Rafqa Dhevriansari, NIM 2408007010021. Saya akan menunjukkan bagian
> Admin. Pertama, login. Kalau sandi salah, sistem menolak dan menyisakan tiga
> percobaan. Setelah masuk sebagai Admin, menu yang muncul sebelas, termasuk
> pengelolaan kamar dan laporan. Menu tambah kamar memvalidasi isian: saya coba
> isi harga dengan huruf, dan sistem menolak sambil meminta angka. Kalau saya
> isi 400.000, kamar tersimpan. Perhatikan kamar 105 muncul di daftar. Lalu saya
> coba hapus kamar 101, dan sistem menolak karena kamar itu masih terikat
> reservasi aktif. Ini aturan yang saya tulis bersama Ariel, supaya data
> reservasi tidak ikut hilang.

### Adegan 4: Aturan Penyimpanan dan Bentrok Tanggal

**Aksi:** buka `models.py` di editor, tunjuk fungsi `bentrok_dengan`. Lalu buka
`repository.py`, tunjuk blok `except FileNotFoundError` dan `JSONDecodeError`.

**Narasi (Ariel, 35 detik):**

> Saya Ariel Khairawan, NIM 2408007010066. Saya memegang bagian penyimpanan dan
> aturan bisnis. Data kamar, reservasi, dan akun disimpan pada tiga berkas JSON.
> Kalau berkasnya hilang atau rusak, program tidak mati: berkas rusaknya
> dicadangkan, lalu sistem melanjutkan dengan data kosong. Aturan bentrok
> tanggal ada di satu tempat, dan yang paling sulit adalah kasus tamu keluar
> pagi ini lalu tamu lain masuk siang ini pada tanggal yang sama. Itu bukan
> bentrok. Karena itu perbandingan tanggalnya memakai tanda lebih-kecil, bukan
> lebih-kecil-sama-dengan. Keputusan itu saya uji khusus, dan hasilnya ada di
> laporan.

### Adegan 5: Bagian Resepsionis (Terminal)

**Aksi:**
1. Login `resepsionis` dan `resep123`. Menu Resepsionis tampil, sebutkan bahwa
   menu kelola kamar tidak ada.
2. Menu 2, buat reservasi: kamar `202`, tamu `Dewi Lestari`, HP `081377788899`,
   check-in `2026-12-20`, check-out `2026-12-23`, simpan dengan `y`.
3. Ulangi menu 2 untuk kamar `202` dengan tanggal bentrok. Tunjukkan penolakan.
4. Menu 3, check-in kode `RSV-0003`.
5. Menu 4, check-out `RSV-0003`, tunjukkan invoice.
6. Menu 0 untuk keluar.

**Narasi (Nurul, 36 detik):**

> Saya Nurul Isma, NIM 2408007010014. Bagian Resepsionis. Menu di sini berbeda
> dari Admin, dan memang sengaja. Resepsionis membuat reservasi, mencatat
> check-in, dan memproses check-out. Saya buat reservasi untuk kamar 202, tamu
> Dewi Lestari, dari tanggal 20 sampai 23 Desember, tiga malam. Sistem langsung
> menghitung totalnya, satu juta lima ratus ribu rupiah, dari harga kamar lima
> ratus ribu dikali tiga malam. Lalu saya coba reservasi kamar yang sama pada
> tanggal yang bentrok, dan sistem menolak sambil menyebut kode reservasi yang
> bentrok. Saya proses check-in, lalu check-out, dan invoice tercetak di layar.

### Adegan 6: Bagian Resepsionis (Peramban)

**Aksi:**
1. Buka tab peramban. Login `resepsionis` dan `resep123`.
2. Tunjukkan Papan Kamar. Sebut angka okupansi.
3. Klik satu kartu kamar, tunjukkan panel detail, tutup dengan Escape.
4. Buka menu Antrean Reservasi, tunjukkan tabel.
5. Buka menu Invoice.
6. Tekan Keluar, tunjukkan kolom login kosong lagi.

**Narasi (Nurul, 35 detik):**

> Sekarang antarmuka web. Ini bukan gambar, ini aplikasi yang sama berjalan.
> Saya masuk dengan akun Resepsionis. Halaman pertama adalah Papan Kamar, karena
> pekerjaan meja depan berpusat pada pertanyaan: kamar mana yang kosong, dan
> siapa yang sedang menginap. Angka okupansi dua belas koma lima persen adalah
> hasil hitung satu kamar terisi dari delapan unit, bukan angka hiasan. Saya buka
> detail kamar, dan panel ini bisa ditutup dengan tombol Escape. Menu Invoice
> menampilkan bukti menginap yang bisa dicetak. Untuk Resepsionis, menu Admin
> tidak muncul, karena hak aksesnya memang dibatasi.

### Adegan 7: Penerapan Modul Praktikum

**Aksi:** buka editor, tunjuk berkas satu per satu saat disebut. Jangan buru-buru.
Sebutkan nama berkasnya dengan lantang supaya penilai bisa mencocokkan.

**Narasi (Wildanun, 42 detik):**

> Sekarang saya jelaskan penerapan modul praktikum. Kami memakai sembilan modul.
> Modul tiga belas, Object dan Class, terlihat pada kelas Kamar, Reservasi, dan
> Repository. Modul sebelas, Dictionary, dipakai untuk setiap record data dan
> rekap pendapatan. Modul delapan, List, dipakai untuk menyimpan daftar kamar
> dan reservasi serta menyaringnya. Modul empat belas, Error dan Exception,
> terlihat pada penanganan berkas rusak dan input tidak sah. Modul lima,
> Kondisi, menentukan menu menurut peran. Modul enam, Pengulangan, menjalankan
> menu dan mencetak tabel. Modul tujuh, Angka dan String, dipakai untuk format
> rupiah. Modul empat, Operator, untuk perhitungan biaya dan perbandingan
> tanggal. Modul dua, Tipe data, untuk harga bilangan bulat dan status boolean.

### Adegan 8: Hasil Pengujian

**Aksi:** terminal, jalankan `python test_sistem.py`, lalu `python test_web.py`.
Biarkan hasil akhir terlihat di layar beberapa detik.

**Narasi (Wildanun, 21 detik):**

> Semua bagian sudah kami uji otomatis. Pertama, dua puluh delapan pengujian unit
> untuk model, validasi, penyimpanan, dan laporan. Kedua, dua puluh lima
> skenario terminal yang benar-benar menjalankan program dan memeriksa
> keluarannya. Ketiga, dua puluh delapan pengujian antarmuka web, termasuk
> memastikan data tidak bisa diakses tanpa login. Total delapan puluh satu
> pengujian, semuanya lulus.

### Adegan 9: Penutup

**Aksi:** layar judul lagi, atau kembali ke Papan Kamar.

**Narasi (Wildanun, 30 detik):**

> Kesimpulannya, SIPATEL mengelola kamar, reservasi, check-in, check-out, dan
> laporan, dengan dua peran yang hak aksesnya dibatasi, satu kumpulan aturan
> bisnis, dan dua antarmuka yang membaca data yang sama. Kendala yang kami
> alami, antara lain perbedaan arti tanggal check-out dan check-in, serta galat
> input saat pengujian otomatis, sudah kami catat dan selesaikan di laporan.
> Saran pengembangan kami: penyimpanan dipindah ke basis data bila dipakai
> banyak staf bersamaan, dan penambahan modul pembayaran. Terima kasih, kami
> Kelompok 8.

---

## 4. Perintah yang Diketik Saat Demo

Salin ke catatan, jangan dihafal.

### Terminal, akun Admin (Rafqa)

```
python main.py
admin
salah
admin
admin123

1

2
105
Standard
abc

2
105
Standard
400.000
2

4
101

0
```

### Terminal, akun Resepsionis (Nurul)

```
python main.py
resepsionis
resep123

2
202
Dewi Lestari
081377788899
2026-12-20
2026-12-23
y

2
202
Tamu Kedua
081234567800
2026-12-21
2026-12-24

3
RSV-0003
y

4
RSV-0003
y

0
```

Catatan: kode `RSV-0003` muncul karena data awal sudah berisi `RSV-0001` dan
`RSV-0002`. Kalau kamu pernah memakai data ini, kodenya bisa bertambah. Baca
kodenya dari layar, jangan dari naskah.

### Terminal, pengujian

```
python test_sistem.py
python test_web.py
```

### Peramban

Buka `http://127.0.0.1:8000`, login `resepsionis` / `resep123`.

---

## 5. Hal yang Sering Merusak Rekaman

| Masalah | Penyebab | Pencegahan |
|---|---|---|
| Terminal diem 10 detik | Lupa tekan Enter setelah tabel | Hapus baris kosong yang tidak perlu, tekan Enter sekali setelah menu |
| Kode reservasi berbeda dari naskah | Data sudah pernah dipakai | Reset `data/` sebelum rekam, baca kode dari layar |
| Suara hilang di beberapa bagian | Salah pilih sumber audio | Rekam uji 30 detik, dengarkan hasilnya dulu |
| Layar terlalu kecil saat dibuka di video | Terminal tidak diperbesar | Perbesar font sebelum rekam |
| Server web mati di tengah rekaman | Terminal server ditutup | Biarkan terminal server terbuka, jangan disentuh |
| Alarm berbunyi atau notifikasi muncul | Notifikasi sistem dibiarkan aktif | Matikan notifikasi dan jam sebelum rekam |

---

## 6. Ketentuan Berkas Video

- Durasi maksimal **10 menit**. Naskah ini sekitar 5 menit bicara, jadi aman.
- Suara penjelasan harus terdengar jelas, tampilan terminal harus terbaca.
- Video menampilkan identitas kelompok dan judul project.
- Seluruh anggota wajib berkontribusi. Kalau rekaman memakai satu layar, atur
  giliran berbicara seperti pada tabel adegan.
- Unggah video, lalu simpan link-nya. Link ini yang dikumpulkan bersama laporan.

---

## 7. Kalau Waktu Rekaman Terbatas

Susun ulang jadi 4 menit dengan urutan ini, tetap memenuhi seluruh ketentuan:

1. Pembukaan dan identitas (20 detik).
2. Cara menjalankan, dua antarmuka (20 detik).
3. Terminal: login Admin, satu tambah kamar, satu hapus yang ditolak (60 detik).
4. Terminal: reservasi, bentrok ditolak, check-out invoice (70 detik).
5. Peramban: Papan Kamar dan detail kamar (40 detik).
6. Penerapan modul, cukup lima modul inti: Class, Dictionary, List, Exception,
   Kondisi (40 detik).
7. Penutup (20 detik).

Yang boleh dipotong: bagian pengujian otomatis, dan peramban halaman Invoice.
