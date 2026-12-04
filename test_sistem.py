"""
Pengujian otomatis untuk sistem manajemen hotel.

Uji ini TIDAK melakukan simulasi ketikan terminal. Yang diuji adalah
lapisan yang memang bisa diuji tanpa keyboard: model, penyimpanan,
validasi, dan perhitungan biaya. Pengujian alur menu dilakukan manual
lewat data/pengujian_terminal.md.

Cara menjalankan:
    python test_sistem.py
"""

import json
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

import models
import repository
import validasi


def buat_repo_uji(folder: Path) -> repository.Repository:
    """Repository yang menunjuk folder sementara, bukan data asli."""
    repo = repository.Repository()
    repo.users = []
    repo.kamar = []
    repo.reservasi = []
    return repo


class UjiModel(unittest.TestCase):
    def test_biaya_menginap(self):
        reservasi = models.Reservasi(
            kode="RSV-0001", nama_tamu="Uji", no_hp="081234567890",
            nomor_kamar="101", checkin="2026-12-10", checkout="2026-12-13",
            harga_per_malam=500_000,
        )
        self.assertEqual(reservasi.jumlah_malam, 3)
        self.assertEqual(reservasi.total_biaya, 1_500_000)

    def test_rentang_beririsan_dianggap_bentrok(self):
        lama = models.Reservasi(
            kode="RSV-0001", nama_tamu="A", no_hp="0812345678", nomor_kamar="101",
            checkin="2026-12-10", checkout="2026-12-15", harga_per_malam=350_000,
        )
        baru = models.Reservasi(
            kode="RSV-0002", nama_tamu="B", no_hp="0812345679", nomor_kamar="101",
            checkin="2026-12-12", checkout="2026-12-14", harga_per_malam=350_000,
        )
        self.assertTrue(lama.bentrok_dengan(baru))

    def test_kamar_berbeda_tidak_bentrok(self):
        satu = models.Reservasi(
            kode="RSV-0001", nama_tamu="A", no_hp="0812345678", nomor_kamar="101",
            checkin="2026-12-10", checkout="2026-12-15", harga_per_malam=350_000,
        )
        dua = models.Reservasi(
            kode="RSV-0002", nama_tamu="B", no_hp="0812345679", nomor_kamar="102",
            checkin="2026-12-10", checkout="2026-12-15", harga_per_malam=350_000,
        )
        self.assertFalse(satu.bentrok_dengan(dua))

    def test_checkout_sama_dengan_checkin_baru_tidak_bentrok(self):
        """Tamu lama keluar 13, tamu baru masuk 13: bukan bentrok."""
        lama = models.Reservasi(
            kode="RSV-0001", nama_tamu="A", no_hp="0812345678", nomor_kamar="101",
            checkin="2026-12-10", checkout="2026-12-13", harga_per_malam=350_000,
        )
        baru = models.Reservasi(
            kode="RSV-0002", nama_tamu="B", no_hp="0812345679", nomor_kamar="101",
            checkin="2026-12-13", checkout="2026-12-15", harga_per_malam=350_000,
        )
        self.assertFalse(lama.bentrok_dengan(baru))

    def test_status_dibatalkan_tidak_menahan_kamar(self):
        lama = models.Reservasi(
            kode="RSV-0001", nama_tamu="A", no_hp="0812345678", nomor_kamar="101",
            checkin="2026-12-10", checkout="2026-12-15", harga_per_malam=350_000,
            status="dibatalkan",
        )
        baru = models.Reservasi(
            kode="RSV-0002", nama_tamu="B", no_hp="0812345679", nomor_kamar="101",
            checkin="2026-12-11", checkout="2026-12-12", harga_per_malam=350_000,
        )
        self.assertFalse(lama.bentrok_dengan(baru))

    def test_status_tidak_dikenal_ditolak(self):
        reservasi = models.Reservasi(
            kode="RSV-0001", nama_tamu="A", no_hp="0812345678", nomor_kamar="101",
            checkin="2026-12-10", checkout="2026-12-13", harga_per_malam=350_000,
        )
        with self.assertRaises(ValueError):
            reservasi.ubah_status("entah")

    def test_konversi_bolak_balik_dict(self):
        kamar = models.Kamar(nomor="101", tipe="Deluxe", harga=500_000, kapasitas=3)
        hasil = models.Kamar.from_dict(kamar.to_dict())
        self.assertEqual(hasil, kamar)


class UjiValidasi(unittest.TestCase):
    def test_harga_dengan_titik_ribuan(self):
        self.assertEqual(validasi.teks_angka_bulat("350.000", "Harga"), 350_000)

    def test_harga_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.teks_angka_bulat("-500", "Harga")

    def test_harga_huruf_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.teks_angka_bulat("abc", "Harga")

    def test_tipe_tidak_peduli_huruf(self):
        self.assertEqual(validasi.tipe_kamar("deluxe"), "Deluxe")

    def test_tipe_asing_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.tipe_kamar("Presidential")

    def test_checkout_sebelum_checkin_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.rentang_tanggal("2026-12-10", "2026-12-08")

    def test_checkout_sama_dengan_checkin_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.rentang_tanggal("2026-12-10", "2026-12-10")

    def test_format_tanggal_salah_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.rentang_tanggal("10-12-2026", "12-12-2026")

    def test_menginap_lebih_dari_30_malam_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.rentang_tanggal("2026-12-01", "2027-01-15")

    def test_nomor_kamar_pendek_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.nomor_kamar("1")

    def test_no_hp_terlalu_pendek_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.no_hp("0812")

    def test_password_pendek_ditolak(self):
        with self.assertRaises(ValueError):
            validasi.password_kuat("123")


class UjiRepository(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

        # Arahkan path data ke folder sementara SEBELUM Repository dibuat.
        self.asli = (repository.FILE_KAMAR, repository.FILE_RESERVASI,
                     repository.FILE_USERS, repository.DATA_DIR)
        repository.FILE_KAMAR = self.folder / "kamar.json"
        repository.FILE_RESERVASI = self.folder / "reservasi.json"
        repository.FILE_USERS = self.folder / "users.json"
        repository.DATA_DIR = self.folder

        self.repo = repository.Repository()

        self.repo.kamar = [
            models.Kamar("101", "Standard", 350_000, 2),
            models.Kamar("201", "Deluxe", 500_000, 3),
        ]
        self.repo.reservasi = [
            models.Reservasi(
                kode="RSV-0001", nama_tamu="A", no_hp="0812345678",
                nomor_kamar="101", checkin="2026-12-10", checkout="2026-12-13",
                status="dipesan", harga_per_malam=350_000,
            )
        ]

    def tearDown(self):
        (repository.FILE_KAMAR, repository.FILE_RESERVASI,
         repository.FILE_USERS, repository.DATA_DIR) = self.asli

    def test_kode_reservasi_berlanjut(self):
        self.assertEqual(self.repo.kode_reservasi_berikut(), "RSV-0002")

    def test_simpan_lalu_muat_kembali(self):
        self.repo.simpan_semua()
        repo_baru = repository.Repository()
        repo_baru.muat()
        self.assertEqual(len(repo_baru.kamar), 2)
        self.assertEqual(repo_baru.reservasi[0].kode, "RSV-0001")
        self.assertEqual(repo_baru.kamar[1].harga, 500_000)

    def test_simpan_otomatis_membuat_data_awal(self):
        repo_kosong = repository.Repository()
        repo_kosong.muat()
        self.assertGreaterEqual(len(repo_kosong.users), 2)
        self.assertGreaterEqual(len(repo_kosong.kamar), 5)

    def test_file_rusak_tidak_crash(self):
        repository.FILE_KAMAR.write_text("{ini bukan json", encoding="utf-8")
        repo_baru = repository.Repository()
        repo_baru.muat()
        self.assertIsInstance(repo_baru.kamar, list)

    def test_cari_kamar(self):
        self.assertIsNotNone(self.repo.cari_kamar("101"))
        self.assertIsNone(self.repo.cari_kamar("999"))

    def test_filter_tipe(self):
        hasil = self.repo.cari_kamar_berdasarkan_tipe("deluxe")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].nomor, "201")

    def test_reservasi_aktif_untuk_kamar(self):
        aktif = self.repo.reservasi_aktif_untuk_kamar("101")
        self.assertEqual(len(aktif), 1)
        self.assertEqual(self.repo.reservasi_aktif_untuk_kamar("201"), [])


class UjiLaporan(unittest.TestCase):
    def test_okupansi(self):
        import laporan

        repo = repository.Repository()
        repo.kamar = [
            models.Kamar("101", "Standard", 350_000, 2),
            models.Kamar("102", "Standard", 350_000, 2),
            models.Kamar("103", "Standard", 350_000, 2),
            models.Kamar("104", "Standard", 350_000, 2),
        ]
        repo.reservasi = [
            models.Reservasi(
                kode="RSV-0001", nama_tamu="A", no_hp="0812345678",
                nomor_kamar="101", checkin="2026-12-10", checkout="2026-12-13",
                status="checkin", harga_per_malam=350_000,
            )
        ]
        self.assertAlmostEqual(laporan.okupansi_kamar(repo), 25.0)

    def test_pendapatan_hanya_reservasi_selesai(self):
        import laporan

        repo = repository.Repository()
        repo.reservasi = [
            models.Reservasi(
                kode="RSV-0001", nama_tamu="A", no_hp="0812345678",
                nomor_kamar="101", checkin="2026-12-10", checkout="2026-12-13",
                status="selesai", harga_per_malam=350_000,
            ),
            models.Reservasi(
                kode="RSV-0002", nama_tamu="B", no_hp="0812345679",
                nomor_kamar="102", checkin="2026-12-11", checkout="2026-12-12",
                status="dibatalkan", harga_per_malam=350_000,
            ),
        ]
        rekap = laporan.pendapatan_per_bulan(repo)
        self.assertEqual(rekap, {"2026-12": 1_050_000})


if __name__ == "__main__":
    unittest.main(verbosity=2)
