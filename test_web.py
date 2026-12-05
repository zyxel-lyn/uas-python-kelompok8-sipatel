"""
Pengujian aplikasi web SIPATEL.

Menjalankan server di port sementara dengan folder data sementara, lalu
menguji sambungan HTTP: login, penolakan tanpa sesi, CRUD kamar, reservasi,
check-in, check-out, dan bahwa perubahan dari web benar-benar tersimpan ke
berkas JSON yang dibaca CLI.

Cara menjalankan:
    python test_web.py
"""

import json
import os
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from urllib.parse import urlencode

import config
import layanan
import repository
import sesi_web
import web_app


class UjiWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.mkdtemp(prefix="sipatel_web_")
        cls.asli = (repository.FILE_KAMAR, repository.FILE_RESERVASI,
                    repository.FILE_USERS, repository.DATA_DIR)
        from pathlib import Path

        folder = Path(cls.folder)
        repository.FILE_KAMAR = folder / "kamar.json"
        repository.FILE_RESERVASI = folder / "reservasi.json"
        repository.FILE_USERS = folder / "users.json"
        repository.DATA_DIR = folder
        sesi_web.FILE_SESI = folder / "sesi_web.json"

        web_app.repo = repository.Repository()
        web_app.repo.muat()

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web_app.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        (repository.FILE_KAMAR, repository.FILE_RESERVASI,
         repository.FILE_USERS, repository.DATA_DIR) = cls.asli
        shutil.rmtree(cls.folder, ignore_errors=True)

    # ------------------------------------------------------------------
    def ambil(self, jalur, cookie=""):
        permintaan = urllib.request.Request(self.base + jalur)
        if cookie:
            permintaan.add_header("Cookie", cookie)
        with urllib.request.urlopen(permintaan, timeout=5) as jawaban:
            return json.loads(jawaban.read().decode("utf-8"))

    def kirim(self, jalur, isi, cookie=""):
        data = dict(isi)
        data["csrf"] = sesi_web.TOKEN_CSRF
        permintaan = urllib.request.Request(
            self.base + jalur,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        if cookie:
            permintaan.add_header("Cookie", cookie)
        try:
            with urllib.request.urlopen(permintaan, timeout=5) as jawaban:
                return jawaban.status, json.loads(jawaban.read().decode("utf-8")), jawaban.headers.get("Set-Cookie", "")
        except urllib.error.HTTPError as galat:
            return galat.code, json.loads(galat.read().decode("utf-8")), ""

    def login(self, username, password):
        kode, isi, cookie = self.kirim("/api/login", {"username": username, "password": password})
        self.assertEqual(kode, 200, isi)
        return cookie.split(";")[0]

    # ------------------------------------------------------------------
    def test_01_halaman_memakai_token_csrf(self):
        with urllib.request.urlopen(self.base + "/", timeout=5) as jawaban:
            html = jawaban.read().decode("utf-8")
        self.assertIn("SIPATEL", html)
        self.assertIn(sesi_web.TOKEN_CSRF, html)
        self.assertNotIn("{{CSS_VER}}", html)

    def test_02_state_tanpa_sesi_ditolak(self):
        import urllib.error

        with self.assertRaises(urllib.error.HTTPError) as konteks:
            self.ambil("/api/state")
        self.assertEqual(konteks.exception.code, 401)

    def test_03_login_salah_ditolak(self):
        kode, isi, _ = self.kirim("/api/login", {"username": "admin", "password": "salah"})
        self.assertEqual(kode, 400)
        self.assertFalse(isi["ok"])
        self.assertIn("tidak sesuai", isi["pesan"])

    def test_04_login_benar_memberi_cookie(self):
        kode, isi, cookie = self.kirim("/api/login", {"username": "admin", "password": "admin123"})
        self.assertEqual(kode, 200)
        self.assertTrue(isi["ok"])
        self.assertIn("sipatel_sesi=", cookie)
        self.assertIn("HttpOnly", cookie)

    def test_05_csrf_salah_ditolak(self):
        permintaan = urllib.request.Request(
            self.base + "/api/login",
            data=json.dumps({"username": "admin", "password": "admin123", "csrf": "palsu"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as konteks:
            urllib.request.urlopen(permintaan, timeout=5)
        self.assertEqual(konteks.exception.code, 403)

    def test_06_tambah_kamar_tanpa_sesi_ditolak(self):
        kode, isi, _ = self.kirim("/api/kamar/tambah", {"nomor": "999", "tipe": "Suite", "harga": 900000, "kapasitas": 4})
        self.assertEqual(kode, 403)
        self.assertIn("Hanya Admin", isi["pesan"])

    def test_07_admin_tambah_dan_ubah_kamar(self):
        cookie = self.login("admin", "admin123")
        kode, isi, _ = self.kirim("/api/kamar/tambah", {"nomor": "105", "tipe": "Standard", "harga": 400000, "kapasitas": 2}, cookie)
        self.assertEqual(kode, 200, isi)
        self.assertIn("105", isi["pesan"])

        kode, isi, _ = self.kirim("/api/kamar/ubah", {"nomor": "105", "harga": 425000}, cookie)
        self.assertEqual(kode, 200, isi)

        # Tersimpan ke berkas JSON yang juga dibaca CLI
        with open(repository.FILE_KAMAR, encoding="utf-8") as berkas:
            data = json.load(berkas)
        kamar = [k for k in data["kamar"] if k["nomor"] == "105"]
        self.assertEqual(len(kamar), 1)
        self.assertEqual(kamar[0]["harga"], 425000)

    def test_08_ubah_kamar_tipe_asing_ditolak(self):
        cookie = self.login("admin", "admin123")
        kode, isi, _ = self.kirim("/api/kamar/ubah", {"nomor": "105", "tipe": "President"}, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("Tipe kamar", isi["pesan"])

    def test_09_resepsionis_buat_reservasi(self):
        cookie = self.login("resepsionis", "resep123")
        kode, isi, _ = self.kirim("/api/reservasi/buat", {
            "kamar": "103", "tamu": "Tamu Web", "no_hp": "081200001111",
            "checkin": "2026-12-20", "checkout": "2026-12-23",
        }, cookie)
        self.assertEqual(kode, 200, isi)
        self.assertIn("RSV-", isi["pesan"])

    def test_10_reservasi_bentrok_ditolak(self):
        cookie = self.login("resepsionis", "resep123")
        kode, isi, _ = self.kirim("/api/reservasi/buat", {
            "kamar": "103", "tamu": "Tamu Kedua", "no_hp": "081200002222",
            "checkin": "2026-12-21", "checkout": "2026-12-24",
        }, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("sudah dibooking", isi["pesan"])

    def test_11_tanggal_terbalik_ditolak(self):
        cookie = self.login("resepsionis", "resep123")
        kode, isi, _ = self.kirim("/api/reservasi/buat", {
            "kamar": "104", "tamu": "Tamu Salah", "no_hp": "081200003333",
            "checkin": "2026-12-25", "checkout": "2026-12-22",
        }, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("check-out harus setelah", isi["pesan"])

    def test_12_checkin_lalu_checkout_dengan_invoice(self):
        cookie = self.login("resepsionis", "resep123")
        kode_buat, isi_buat, _ = self.kirim("/api/reservasi/buat", {
            "kamar": "202", "tamu": "Tamu Invoice", "no_hp": "081200004444",
            "checkin": "2026-12-26", "checkout": "2026-12-29",
        }, cookie)
        self.assertEqual(kode_buat, 200, isi_buat)
        kode_reservasi = isi_buat["kode"]

        kode, isi, _ = self.kirim("/api/reservasi/checkin", {"kode": kode_reservasi}, cookie)
        self.assertEqual(kode, 200, isi)

        kode, isi, _ = self.kirim("/api/reservasi/checkout", {"kode": kode_reservasi}, cookie)
        self.assertEqual(kode, 200, isi)
        self.assertEqual(isi["invoice"]["malam"], 3)
        self.assertEqual(isi["invoice"]["total"], 1500000)
        self.assertEqual(isi["invoice"]["total_teks"], "Rp 1.500.000")

    def test_13_invoice_endpoint(self):
        cookie = self.login("resepsionis", "resep123")
        isi_state = self.ambil("/api/state", cookie)
        kode_reservasi = isi_state["reservasi"][0]["kode"]
        data = self.ambil("/api/invoice?kode=" + kode_reservasi, cookie)
        self.assertTrue(data["ok"])
        self.assertIn("total_teks", data["invoice"])

    def test_14_hapus_kamar_aktif_ditolak(self):
        cookie = self.login("admin", "admin123")
        isi_state = self.ambil("/api/state", cookie)
        aktif = next((k for k in isi_state["kamar"] if k["status_live"] in ("checkin", "dipesan")), None)
        self.assertIsNotNone(aktif)
        kode, isi, _ = self.kirim("/api/kamar/hapus", {"nomor": aktif["nomor"]}, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("reservasi aktif", isi["pesan"])

    def test_15_data_web_terbaca_dari_repository_baru(self):
        repo_baru = repository.Repository()
        repo_baru.muat()
        nomor = [k.nomor for k in repo_baru.kamar]
        self.assertIn("105", nomor)
        tamu = [r.nama_tamu for r in repo_baru.reservasi]
        self.assertIn("Tamu Web", tamu)

    def test_16_logout_menghapus_sesi(self):
        cookie = self.login("admin", "admin123")
        kode, isi, _ = self.kirim("/api/logout", {}, cookie)
        self.assertEqual(kode, 200)
        with self.assertRaises(urllib.error.HTTPError) as konteks:
            self.ambil("/api/state", cookie)
        self.assertEqual(konteks.exception.code, 401)


class UjiAkunWeb(unittest.TestCase):
    """Akun staf dan ganti sandi: bagian yang membuat aplikasi siap dipakai."""

    @classmethod
    def setUpClass(cls):
        import shutil
        import tempfile
        from pathlib import Path
        from http.server import ThreadingHTTPServer

        cls.folder = Path(tempfile.mkdtemp(prefix="sipatel_akun_"))
        cls.asli = (repository.FILE_KAMAR, repository.FILE_RESERVASI,
                    repository.FILE_USERS, repository.DATA_DIR)
        repository.FILE_KAMAR = cls.folder / "kamar.json"
        repository.FILE_RESERVASI = cls.folder / "reservasi.json"
        repository.FILE_USERS = cls.folder / "users.json"
        repository.DATA_DIR = cls.folder
        sesi_web.FILE_SESI = cls.folder / "sesi_web.json"

        web_app.repo = repository.Repository()
        web_app.repo.muat()

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web_app.Handler)
        cls.port = cls.server.server_address[1]
        import threading

        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:" + str(cls.port)

    @classmethod
    def tearDownClass(cls):
        import shutil

        cls.server.shutdown()
        cls.server.server_close()
        (repository.FILE_KAMAR, repository.FILE_RESERVASI,
         repository.FILE_USERS, repository.DATA_DIR) = cls.asli
        shutil.rmtree(cls.folder, ignore_errors=True)

    def ambil(self, jalur, cookie=""):
        permintaan = urllib.request.Request(self.base + jalur)
        if cookie:
            permintaan.add_header("Cookie", cookie)
        with urllib.request.urlopen(permintaan, timeout=5) as jawaban:
            return json.loads(jawaban.read().decode("utf-8"))

    def kirim(self, jalur, isi, cookie=""):
        data = dict(isi)
        data["csrf"] = sesi_web.TOKEN_CSRF
        permintaan = urllib.request.Request(
            self.base + jalur,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        if cookie:
            permintaan.add_header("Cookie", cookie)
        try:
            with urllib.request.urlopen(permintaan, timeout=5) as jawaban:
                return jawaban.status, json.loads(jawaban.read().decode("utf-8")), jawaban.headers.get("Set-Cookie", "")
        except urllib.error.HTTPError as galat:
            return galat.code, json.loads(galat.read().decode("utf-8")), ""

    def login(self, username, password):
        kode, isi, cookie = self.kirim("/api/login", {"username": username, "password": password})
        assert kode == 200, isi
        return cookie.split(";")[0]

    def test_a1_akun_hanya_untuk_admin(self):
        cookie = self.login("resepsionis", "resep123")
        kode, isi, _ = self.kirim("/api/akun/tambah", {
            "username": "stafbaru", "nama": "Staf Baru", "peran": "resepsionis", "sandi": "rahasia1"
        }, cookie)
        self.assertEqual(kode, 403)
        self.assertIn("Hanya Admin", isi["pesan"])

    def test_a2_admin_menambah_akun_lalu_bisa_login(self):
        cookie = self.login("admin", "admin123")
        kode, isi, _ = self.kirim("/api/akun/tambah", {
            "username": "agus", "nama": "Agus Prasetyo", "peran": "resepsionis", "sandi": "aguspagi1"
        }, cookie)
        self.assertEqual(kode, 200, isi)

        kode, isi, cookie_baru = self.kirim("/api/login", {"username": "agus", "password": "aguspagi1"})
        self.assertEqual(kode, 200, isi)
        self.assertIn("sipatel_sesi=", cookie_baru)

    def test_a3_username_ganda_ditolak(self):
        cookie = self.login("admin", "admin123")
        kode, isi, _ = self.kirim("/api/akun/tambah", {
            "username": "agus", "nama": "Agus Lain", "peran": "resepsionis", "sandi": "aguspagi2"
        }, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("sudah dipakai", isi["pesan"])

    def test_a4_sandi_terlalu_pendek_ditolak(self):
        cookie = self.login("admin", "admin123")
        kode, isi, _ = self.kirim("/api/akun/tambah", {
            "username": "budi", "nama": "Budi", "peran": "resepsionis", "sandi": "123"
        }, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("minimal 6", isi["pesan"])

    def test_a5_ganti_sandi_lalu_login_dengan_sandi_baru(self):
        cookie = self.login("agus", "aguspagi1")
        kode, isi, _ = self.kirim("/api/sandi/ganti", {
            "sandi_lama": "aguspagi1", "sandi_baru": "aguspagi9"
        }, cookie)
        self.assertEqual(kode, 200, isi)

        kode_lama, _, _ = self.kirim("/api/login", {"username": "agus", "password": "aguspagi1"})
        self.assertEqual(kode_lama, 400)

        kode_baru, _, _ = self.kirim("/api/login", {"username": "agus", "password": "aguspagi9"})
        self.assertEqual(kode_baru, 200)

    def test_a6_ganti_sandi_dengan_sandi_lama_salah_ditolak(self):
        cookie = self.login("agus", "aguspagi9")
        kode, isi, _ = self.kirim("/api/sandi/ganti", {
            "sandi_lama": "salah", "sandi_baru": "aguspagi8"
        }, cookie)
        self.assertEqual(kode, 400)
        self.assertIn("Sandi lama", isi["pesan"])

    def test_a7_endpoint_data_wajib_sesi(self):
        for jalur in ("/api/invoice?kode=RSV-0001", "/api/akun"):
            with self.assertRaises(urllib.error.HTTPError) as konteks:
                self.ambil(jalur)
            self.assertEqual(konteks.exception.code, 401)

    def test_a8_daftar_akun_hanya_untuk_admin(self):
        cookie = self.login("resepsionis", "resep123")
        with self.assertRaises(urllib.error.HTTPError) as konteks:
            self.ambil("/api/akun", cookie)
        self.assertEqual(konteks.exception.code, 403)

        cookie_admin = self.login("admin", "admin123")
        isi = self.ambil("/api/akun", cookie_admin)
        self.assertTrue(isi["ok"])
        nama = [a["username"] for a in isi["akun"]]
        self.assertIn("agus", nama)


class UjiLayanan(unittest.TestCase):
    def setUp(self):
        repo = repository.Repository()
        repo.users = []
        repo.kamar = [
            models_kamar("101", "Standard", 350000, 2),
            models_kamar("201", "Deluxe", 500000, 3),
        ]
        repo.reservasi = []
        self.repo = repo

    def test_biaya_tiga_malam(self):
        hasil = layanan.hitung_biaya(500000, "2026-12-20", "2026-12-23")
        self.assertEqual(hasil["malam"], 3)
        self.assertEqual(hasil["total"], 1500000)

    def test_tanggal_sama_ditolak(self):
        with self.assertRaises(ValueError):
            layanan.hitung_biaya(350000, "2026-12-20", "2026-12-20")

    def test_status_kamar_live_mengikuti_reservasi(self):
        import models as model

        reservasi = model.Reservasi(
            kode="RSV-0001", nama_tamu="A", no_hp="0812", nomor_kamar="101",
            checkin="2026-12-20", checkout="2026-12-23", status="checkin",
            harga_per_malam=350000,
        )
        self.repo.reservasi = [reservasi]
        hasil = layanan.status_kamar_live(self.repo, self.repo.kamar[0])
        self.assertEqual(hasil["kunci"], "checkin")
        self.assertEqual(hasil["reservasi"].kode, "RSV-0001")

    def test_ringkasan_okupansi(self):
        occ = layanan.ringkasan_okupansi(self.repo)
        self.assertEqual(occ["total"], 2)
        self.assertEqual(occ["tersedia"], 2)
        self.assertEqual(occ["persen_teks"], "0,0")


def models_kamar(nomor, tipe, harga, kapasitas):
    import models as model

    return model.Kamar(nomor=nomor, tipe=tipe, harga=harga, kapasitas=kapasitas)


if __name__ == "__main__":
    unittest.main(verbosity=2)
