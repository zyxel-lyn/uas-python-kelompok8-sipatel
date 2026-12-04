# Draf Tabel Pengujian (untuk Bab IV dan lampiran)

Semua angka pada tabel ini berasal dari eksekusi nyata
`python test_sistem.py` dan `python test_alur_terminal.py`.
Bila kamu menjalankan ulang dan hasilnya berbeda, perbarui tabel ini
mengikuti hasil terbaru, bukan angka di dokumen.

---

## A. Pengujian Unit - `test_sistem.py`

Hasil: **28 dari 28 lulus** (`Ran 28 tests ... OK`).

### A.1 UjiModel (7 kasus)

| No | Nama uji | Yang diuji | Hasil |
|---|---|---|---|
| 1 | test_biaya_menginap | jumlah malam 3, biaya 3 x 500.000 = 1.500.000 | Lulus |
| 2 | test_rentang_beririsan_dianggap_bentrok | reservasi 10-15 dan 12-14 di kamar sama | Lulus |
| 3 | test_kamar_berbeda_tidak_bentrok | tanggal sama, kamar berbeda | Lulus |
| 4 | test_checkout_sama_dengan_checkin_baru_tidak_bentrok | keluar 13, masuk 13 | Lulus |
| 5 | test_status_dibatalkan_tidak_menahan_kamar | reservasi batal tidak menghalangi | Lulus |
| 6 | test_status_tidak_dikenal_ditolak | `ubah_status("entah")` memicu ValueError | Lulus |
| 7 | test_konversi_bolak_balik_dict | `to_dict` lalu `from_dict` menghasilkan objek sama | Lulus |

### A.2 UjiValidasi (12 kasus)

| No | Nama uji | Hasil |
|---|---|---|
| 8 | test_harga_dengan_titik_ribuan (`350.000` menjadi 350000) | Lulus |
| 9 | test_harga_negatif_ditolak | Lulus |
| 10 | test_harga_huruf_ditolak | Lulus |
| 11 | test_tipe_tidak_peduli_huruf (`deluxe` menjadi `Deluxe`) | Lulus |
| 12 | test_tipe_asing_ditolak | Lulus |
| 13 | test_checkout_sebelum_checkin_ditolak | Lulus |
| 14 | test_checkout_sama_dengan_checkin_ditolak | Lulus |
| 15 | test_format_tanggal_salah_ditolak | Lulus |
| 16 | test_menginap_lebih_dari_30_malam_ditolak | Lulus |
| 17 | test_nomor_kamar_pendek_ditolak | Lulus |
| 18 | test_no_hp_terlalu_pendek_ditolak | Lulus |
| 19 | test_password_pendek_ditolak | Lulus |

### A.3 UjiRepository (7 kasus)

| No | Nama uji | Hasil |
|---|---|---|
| 20 | test_kode_reservasi_berlanjut (RSV-0001 menjadi RSV-0002) | Lulus |
| 21 | test_simpan_lalu_muat_kembali | Lulus |
| 22 | test_simpan_otomatis_membuat_data_awal | Lulus |
| 23 | test_file_rusak_tidak_crash | Lulus |
| 24 | test_cari_kamar | Lulus |
| 25 | test_filter_tipe | Lulus |
| 26 | test_reservasi_aktif_untuk_kamar | Lulus |

### A.4 UjiLaporan (2 kasus)

| No | Nama uji | Hasil |
|---|---|---|
| 27 | test_okupansi (1 dari 4 kamar = 25.0%) | Lulus |
| 28 | test_pendapatan_hanya_reservasi_selesai | Lulus |

---

## B. Pengujian Alur Terminal - `test_alur_terminal.py`

Hasil: **25 dari 25 lulus**.

| No | Skenario | Bukti pada keluaran | Hasil |
|---|---|---|---|
| 1 | Login gagal memberi pesan | `[GAGAL] Password salah.` | Lulus |
| 2 | Login benar masuk menu Admin | `MENU ADMIN` | Lulus |
| 3 | Tabel kamar tercetak | baris `101` dan `Standard` | Lulus |
| 4 | Menu admin memuat CRUD kamar | tambah/ubah/hapus ada di menu | Lulus |
| 5 | Resepsionis masuk | `MENU RESEPSIONIS` | Lulus |
| 6 | Resepsionis tidak melihat menu tambah kamar | kata `Tambah kamar` tidak muncul | Lulus |
| 7 | Resepsionis melihat menu reservasi | `Buat reservasi baru`, `Check-in tamu` | Lulus |
| 8 | Harga huruf ditolak | `Harga harus berupa angka bulat` | Lulus |
| 9 | Kamar baru tersimpan | `Kamar 105 ... ditambahkan` | Lulus |
| 10 | Hapus kamar terikat reservasi ditolak | `masih terikat reservasi aktif` | Lulus |
| 11 | Tanggal terbalik ditolak | `check-out harus setelah` | Lulus |
| 12 | Reservasi pertama berhasil | `berhasil dibuat` | Lulus |
| 13 | Reservasi bentrok ditolak | `sudah dibooking` | Lulus |
| 14 | Check-in berhasil | `Check-in RSV-0004 berhasil` | Lulus |
| 15 | Invoice menampilkan total biaya | `TOTAL BIAYA` dan `Rp 1.050.000` | Lulus |
| 16 | Check-out selesai | `Check-out RSV-0004 selesai` | Lulus |
| 17 | Check-in ulang ditolak | `tidak bisa check-in` | Lulus |
| 18 | Menu bukan angka tidak crash | `Nomor menu tidak ada` tanpa traceback | Lulus |
| 19 | File rusak tidak membuat crash | tidak ada traceback, menu tetap tampil | Lulus |
| 20 | File rusak dicadangkan | berkas `.rusak` terbentuk | Lulus |
| 21 | Rekap pendapatan tampil | `REKAP PENDAPATAN` | Lulus |
| 22 | Okupansi tampil | `OKUPANSI` | Lulus |
| 23 | Statistik per tipe tampil | `STATISTIK PER TIPE KAMAR` | Lulus |
| 24 | Tiga kali gagal menutup sesi | `Terlalu banyak percobaan` | Lulus |
| 25 | Reservasi dibatalkan | status `dibatalkan` pada riwayat | Lulus |

---

## C. Cara Menjalankan Ulang

```
python test_sistem.py
python test_alur_terminal.py
```

Keduanya tidak mengubah data asli di folder `data/`.
