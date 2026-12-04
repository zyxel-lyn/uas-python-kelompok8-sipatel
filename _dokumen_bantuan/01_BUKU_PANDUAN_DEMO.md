# Buku Panduan Demo dan Video - SIPATEL (Kelompok 8)

Dokumen ini dipakai saat merekam video presentasi (maksimal 10 menit).
Semua angka dan perilaku di bawah sudah diuji pada program yang ada di folder ini.

---

## 1. Persiapan (5 menit sebelum merekam)

1. Buka terminal (cmd / PowerShell / terminal VS Code) di folder project.
2. Kembalikan data ke kondisi awal, supaya demo selalu sama:
   - Hapus ketiga berkas di `data/` (`kamar.json`, `reservasi.json`, `users.json`).
   - Jalankan `python main.py` sekali, lalu keluar. Data contoh terbentuk ulang.
3. Perbesar font terminal (Ctrl + scroll) supaya teks terbaca di video.
4. Tutup notifikasi, lalu mulai rekaman layar.

Akun demo:

| Username | Password | Role |
|---|---|---|
| admin | admin123 | Admin |
| resepsionis | resep123 | Resepsionis |

---

## 2. Urutan Demo untuk Video

### Bagian 1 - Pembukaan (30 detik)
Sebutkan: nama kelompok, nama dan NIM keempat anggota, judul project
"SIPATEL: Sistem Manajemen Hotel berbasis CLI Python", lalu satu kalimat tujuan:
mengelola kamar, reservasi, check-in/check-out, dan laporan pendapatan.

### Bagian 2 - Cara menjalankan (20 detik)
Tunjukkan folder project, lalu ketik `python main.py`.
Sebutkan tidak ada library tambahan: hanya Python standar.

### Bagian 3 - Login dan pembedaan role (60 detik)
1. Coba login dengan password salah sekali, tunjukkan pesan `[GAGAL] Password salah`.
   Sebutkan setelah 3 kali gagal sesi ditutup.
2. Login sebagai `admin`. Tunjukkan menu Admin berisi 11 pilihan.
3. Logout, login sebagai `resepsionis`. Tunjukkan menu berubah dan
   **tidak ada** menu tambah, ubah, hapus kamar. Ini bukti pembedaan hak akses.

### Bagian 4 - Alur Admin (2 menit)
1. Menu `1` daftar kamar: tunjukkan tabel dan format `Rp 350.000`.
2. Menu `2` tambah kamar: sengaja isi harga `abc` dulu, tunjukkan ditolak,
   lalu isi `400.000` dan berhasil.
3. Menu `4` hapus kamar `101`: tunjukkan ditolak karena masih ada reservasi aktif.
4. Menu `5` ubah status kamar `302` menjadi maintenance, lalu tunjukkan di daftar.

### Bagian 5 - Alur Resepsionis (3 menit) - bagian terpenting
1. Menu `1` cek ketersediaan dengan tanggal `2026-12-20` sampai `2026-12-22`.
2. Menu `2` buat reservasi kamar `202`, tamu "Dewi Lestari", HP `081377788899`,
   tanggal `2026-12-20` sampai `2026-12-23`. Tunjukkan ringkasan biaya `Rp 1.500.000`.
3. Ulangi menu `2` untuk kamar yang sama tanggal yang bentrok, tunjukkan penolakan
   beserta kode reservasi yang bentrok.
4. Menu `3` check-in kode `RSV-0003`.
5. Menu `4` check-out `RSV-0003`, tunjukkan invoice dan total biaya.
6. Menu `8` cari kamar tipe `Deluxe` harga maksimum `550000`.

### Bagian 6 - Laporan Admin (60 detik)
1. Login `admin`, menu `8` rekap pendapatan: tunjukkan `Rp 1.500.000` masuk.
2. Menu `9` okupansi, menu `10` statistik per tipe kamar.

### Bagian 7 - Penjelasan penerapan modul (2 menit)
Buka kode di editor dan tunjukkan satu per satu (lihat bagian 4 di bawah).

### Bagian 8 - Penutup (20 detik)
Sebutkan kendala yang benar-benar dialami saat mengembangkan, misalnya:
perbedaan arti tanggal check-out dan check-in, serta error `EOFError`
saat program dijalankan tanpa input (ditemukan lewat pengujian otomatis).
Sebutkan kontribusi tiap anggota dalam satu kalimat.

---

## 3. Pembagian Penjelasan

| Bagian video | Penjelas | Alasan |
|---|---|---|
| Pembukaan, cara menjalankan | Wildanun Mukhallid | pemilik `main.py` dan `models.py` |
| Admin: CRUD kamar, laporan | Rafqa Dhevriansari | pemilik `menus.py` bagian admin, `laporan.py` |
| Store dan aturan bisnis | Ariel Khairawan | pemilik `repository.py`, `validasi.py` |
| Resepsionis: reservasi, check-in/out | Nurul Isma | pemilik `menus.py` bagian resepsionis, `ui.py` |
| Penutup | Wildanun Mukhallid | pengumpul laporan dan video |

Catatan: pembagian boleh disesuaikan, tapi **setiap anggota harus bisa
menjelaskan alur end-to-end** karena instruksi menuntut pemahaman menyeluruh.

---

## 4. Kode yang Ditunjukkan Saat Menjelaskan Modul

| Modul | Berkas | Lokasi tepat | Yang dikatakan |
|---|---|---|---|
| 13 Class & Object | `models.py` | `class Reservasi` dan `@property total_biaya` | harga x malam dihitung di properti, bukan disimpan |
| 11 Dictionary | `repository.py` | `baca_json`, `buat_data_awal` | record tersimpan sebagai dict kunci-nilai |
| 8 List | `repository.py` | `cari_kamar_berdasarkan_tipe` | list comprehension untuk filter kamar |
| 6 Pengulangan | `menus.py` | `jalan_menu`, `cetak_tabel_kamar` | `while` menu, `for` cetak baris |
| 5 Kondisi | `menus.py` | `jalan_menu` awal fungsi (percabangan role) | menu berbeda per role |
| 14 Exception | `repository.py` | `baca_json` (`FileNotFoundError`, `json.JSONDecodeError`) | file hilang atau rusak tidak membuat program mati |
| 7 Angka & String | `ui.py` | `rupiah` | `f"{nilai:,.0f}"` lalu ganti koma jadi titik |
| 4 Operator | `models.py` | `bentrok_dengan` | perbandingan `<` untuk cek irisan tanggal |
| 2 Tipe data | `models.py` | atribut `harga` (`int`) dan `bisa_dipesan()` (`bool`) | nilai uang bulat rupiah, tanpa float |

---

## 5. Pengujian yang Bisa Ditunjukkan

Jalankan di terminal saat demo:

```
python test_sistem.py
```

Output yang benar: `Ran 28 tests` lalu `OK`.

```
python test_alur_terminal.py
```

Output yang benar: `HASIL AKHIR: 25/25 skenario terminal lulus`.

Kedua skrip ini memakai folder data sementara, jadi data demo tidak rusak.

---

## 6. Hal yang Jangan Dilakukan Saat Demo

- Jangan mengetik `Ctrl+C` di tengah form; program akan menganggapnya batal.
- Jangan menghapus folder `data/` saat program sedang berjalan.
- Jangan menyebut fitur yang belum ada. Yang belum dibuat:
  multi-hotel, pembayaran online, database SQL, dan antarmuka grafis.
  Sebutkan semuanya di bagian "saran pengembangan" laporan.
