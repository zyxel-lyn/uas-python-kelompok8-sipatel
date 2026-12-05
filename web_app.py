"""
Server aplikasi web SIPATEL.

Cara menjalankan:
    python web_app.py
lalu buka http://127.0.0.1:8000 di peramban.

Antarmuka kedua, bukan pengganti CLI. Keduanya memakai:
- repository yang sama (repository.py + data/*.json),
- aturan bisnis yang sama (layanan.py),
- akun staf yang sama (users.json).

Perubahan yang dibuat di terminal langsung terlihat di peramban, dan sebaliknya
selama server web dijalankan ulang atau halaman dimuat ulang.
Hanya memakai modul bawaan Python: http.server, json, urllib. Tidak ada
framework dan tidak ada pip install, sejalan dengan batasan project UAS.
"""

import json
import secrets
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import layanan
import sesi_web
import ui
from config import WEB_HOST, WEB_PORT
from repository import Repository

BASE_DIR = Path(__file__).resolve().parent
FOLDER_ASET = BASE_DIR / "web" / "static"
NAMA_COOKIE = "sipatel_sesi"

# Repository tunggal untuk seluruh proses. Setiap permintaan membaca ulang
# data dari disk supaya perubahan dari CLI ikut terbaca.
repo = Repository()


# ----------------------------------------------------------------------
# Bantuan render
# ----------------------------------------------------------------------
def baca_aset(nama: str, tipe: str) -> bytes:
    path = FOLDER_ASET / nama
    if not path.is_file():
        raise FileNotFoundError(nama)
    return path.read_bytes()


def versi_aset(nama: str) -> str:
    """
    Potongan unik untuk URL aset, supaya peramban tidak memakai cache lama
    setelah berkas CSS atau JS diubah.
    """
    try:
        isi = (FOLDER_ASET / nama).read_bytes()
    except FileNotFoundError:
        return "0"
    return f"{len(isi):x}"


def hitung_statistik_pengunjung() -> dict:
    """
    Catatan kecil di footer. Ini bukan statistik tamu atau penilaian,
    sehingga isinya bisa dihitung langsung dari data yang ada.
    """
    return {
        "kamar": len(repo.kamar),
        "reservasi": len(repo.reservasi),
        "staf": len(repo.users),
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "SIPATELWeb/1.0"

    # Kurangi bising di terminal saat demo.
    def log_message(self, format, *args):
        return

    # ------------------------------------------------------------------
    # Utilitas respons
    # ------------------------------------------------------------------
    def _kirim(self, kode: int, isi: bytes, tipe: str, cookie: str = "") -> None:
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(isi)

    def kirim_json(self, data, kode: int = 200, cookie: str = "") -> None:
        isi = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._kirim(kode, isi, "application/json; charset=utf-8", cookie)

    def kirim_galat(self, pesan: str, kode: int = 400) -> None:
        self.kirim_json({"ok": False, "pesan": pesan}, kode)

    # ------------------------------------------------------------------
    # Sesi
    # ------------------------------------------------------------------
    def token_sesi(self) -> str:
        mentah = self.headers.get("Cookie", "")
        if not mentah:
            return ""
        cookie = SimpleCookie()
        try:
            cookie.load(mentah)
        except ValueError:
            return ""
        morsel = cookie.get(NAMA_COOKIE)
        return morsel.value if morsel else ""

    def pengguna_sekarang(self):
        token = self.token_sesi()
        if token:
            sesi = sesi_web.baca_sesi().get(token)
            if sesi:
                return sesi
        # Tanpa token: anggap publik supaya terminal tetap bisa dipakai
        # untuk mengisi data sebelum web dibuka.
        return {"username": "publik", "peran": "publik"}

    def sudah_masuk(self) -> bool:
        """True bila permintaan membawa sesi staf yang sah."""
        return self.pengguna_sekarang().get("peran") in ("admin", "resepsionis")

    # ------------------------------------------------------------------
    # Perutean
    # ------------------------------------------------------------------
    def do_GET(self):
        pars = urlparse(self.path)
        jalur = pars.path

        if jalur in ("/", "/index.html"):
            return self.halaman()
        if jalur == "/static/style.css":
            return self.aset("style.css", "text/css; charset=utf-8")
        if jalur == "/static/app.js":
            return self.aset("app.js", "text/javascript; charset=utf-8")
        if jalur == "/api/state":
            return self.api_state()
        if jalur == "/api/akun":
            return self.api_akun_daftar()
        if jalur == "/api/invoice":
            kode = parse_qs(pars.query).get("kode", [""])[0]
            return self.api_invoice(kode)
        if jalur == "/favicon.ico":
            return self._kirim(HTTPStatus.NO_CONTENT, b"", "image/x-icon")

        self.kirim_galat("Alamat tidak dikenal.", HTTPStatus.NOT_FOUND)

    def do_POST(self):
        jalur = urlparse(self.path).path
        panjang = int(self.headers.get("Content-Length") or 0)
        mentah = self.rfile.read(panjang).decode("utf-8") if panjang else ""

        if not mentah.strip():
            return self.kirim_galat("Permintaan tanpa isi.")

        try:
            data = json.loads(mentah)
        except ValueError:
            return self.kirim_galat("Isi permintaan bukan JSON yang sah.")

        if data.get("csrf") != sesi_web.TOKEN_CSRF:
            return self.kirim_galat(
                "Token formulir tidak cocok. Muat ulang halaman lalu coba lagi.",
                HTTPStatus.FORBIDDEN,
            )

        rute = {
            "/api/login": self.api_login,
            "/api/logout": self.api_logout,
            "/api/kamar/tambah": self.api_kamar_tambah,
            "/api/kamar/ubah": self.api_kamar_ubah,
            "/api/kamar/hapus": self.api_kamar_hapus,
            "/api/reservasi/buat": self.api_reservasi_buat,
            "/api/reservasi/checkin": self.api_reservasi_checkin,
            "/api/reservasi/checkout": self.api_reservasi_checkout,
            "/api/reservasi/batal": self.api_reservasi_batal,
            "/api/akun/tambah": self.api_akun_tambah,
            "/api/sandi/ganti": self.api_sandi_ganti,
        }

        penangan = rute.get(jalur)
        if penangan is None:
            return self.kirim_galat("Alamat tidak dikenal.", HTTPStatus.NOT_FOUND)

        try:
            penangan(data)
        except ValueError as pesan:
            self.kirim_galat(str(pesan))
        except (OSError, IOError) as pesan:
            self.kirim_galat(f"Gagal mengakses penyimpanan: {pesan}", HTTPStatus.INTERNAL_SERVER_ERROR)

    # ------------------------------------------------------------------
    # Halaman dan aset
    # ------------------------------------------------------------------
    def halaman(self):
        try:
            html = (FOLDER_ASET / "index.html").read_text(encoding="utf-8")
        except FileNotFoundError:
            return self._kirim(
                HTTPStatus.NOT_FOUND,
                b"index.html tidak ditemukan di folder web/static.",
                "text/plain; charset=utf-8",
            )

        html = html.replace("{{CSS_VER}}", versi_aset("style.css"))
        html = html.replace("{{JS_VER}}", versi_aset("app.js"))
        html = html.replace("{{CSRF}}", sesi_web.TOKEN_CSRF)
        self._kirim(HTTPStatus.OK, html.encode("utf-8"), "text/html; charset=utf-8")

    def aset(self, nama: str, tipe: str):
        try:
            isi = baca_aset(nama, tipe)
        except FileNotFoundError:
            return self.kirim_galat(f"Aset {nama} tidak ditemukan.", HTTPStatus.NOT_FOUND)
        self._kirim(HTTPStatus.OK, isi, tipe)

    # ------------------------------------------------------------------
    # Data
    # ------------------------------------------------------------------
    def muat_ulang(self) -> None:
        """Baca ulang berkas data supaya perubahan dari CLI ikut masuk."""
        repo.muat()

    def api_state(self):
        """
        Data operasional hanya untuk staf yang sudah masuk.
        Tanpa sesi, permintaan ditolak dengan kode 401, bukan diberi data kosong.
        """
        self.muat_ulang()
        pengguna = dict(self.pengguna_sekarang())
        if pengguna.get("peran") not in ("admin", "resepsionis"):
            return self.kirim_galat("Masuk terlebih dahulu sebagai staf.", HTTPStatus.UNAUTHORIZED)
        # Lengkapi nama dan peran dari data users.json supaya antarmuka bisa
        # menampilkan identitas staf tanpa permintaan tambahan.
        if pengguna.get("peran") in ("admin", "resepsionis"):
            akun = repo.cari_user(pengguna.get("username", ""))
            if akun is not None:
                pengguna["nama"] = akun.nama
                pengguna["role"] = akun.role
        self.kirim_json({
            "ok": True,
            "pengguna": pengguna,
            "kamar": [layanan.kamar_ke_dict(repo, k) for k in repo.urut_kamar()],
            "reservasi": [layanan.reservasi_ke_dict(repo, r) for r in repo.riwayat()],
            "okupansi": layanan.ringkasan_okupansi(repo),
            "laporan_tipe": layanan.pendapatan_per_tipe(repo),
            "laporan_bulan": layanan.pendapatan_per_bulan(repo),
            "total_pendapatan_teks": layanan.rupiah(layanan.total_pendapatan(repo)),
            "ringkasan": hitung_statistik_pengunjung(),
        })

    def api_invoice(self, kode: str):
        self.muat_ulang()
        if not self.sudah_masuk():
            return self.kirim_galat("Masuk terlebih dahulu sebagai staf.", HTTPStatus.UNAUTHORIZED)
        reservasi = repo.cari_reservasi(kode)
        if reservasi is None:
            return self.kirim_galat(f"Reservasi {kode} tidak ditemukan.", HTTPStatus.NOT_FOUND)
        self.kirim_json({"ok": True, "invoice": layanan.invoice_data(repo, reservasi)})

    # ------------------------------------------------------------------
    # Autentikasi
    # ------------------------------------------------------------------
    def api_login(self, data):
        self.muat_ulang()
        user = layanan.login(repo, data.get("username", ""), data.get("password", ""))
        token = sesi_web.buat_sesi(user.username, user.role)
        cookie = (
            f"{NAMA_COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800"
        )
        self.kirim_json(
            {
                "ok": True,
                "pesan": f"Masuk sebagai {user.nama} ({user.nama_role()}).",
                "pengguna": {
                    "username": user.username,
                    "peran": user.role,
                    "role": user.role,
                    "nama": user.nama,
                },
            },
            cookie=cookie,
        )

    def api_logout(self, data):
        token = self.token_sesi()
        if token:
            sesi_web.hapus_sesi(token)
        cookie = f"{NAMA_COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"
        self.kirim_json({"ok": True, "pesan": "Sesi berakhir."}, cookie=cookie)

    # ------------------------------------------------------------------
    # Kamar (Admin)
    # ------------------------------------------------------------------
    def api_kamar_tambah(self, data):
        self.muat_ulang()
        if self.pengguna_sekarang()["peran"] != "admin":
            return self.kirim_galat("Hanya Admin yang dapat menambah kamar.", HTTPStatus.FORBIDDEN)

        kamar = layanan.tambah_kamar(
            repo,
            str(data.get("nomor", "")).strip().upper(),
            data.get("tipe", ""),
            int(data.get("harga") or 0),
            int(data.get("kapasitas") or 0),
        )
        self.kirim_json({"ok": True, "pesan": f"Kamar {kamar.nomor} ditambahkan."})

    def api_kamar_ubah(self, data):
        self.muat_ulang()
        if self.pengguna_sekarang()["peran"] != "admin":
            return self.kirim_galat("Hanya Admin yang dapat mengubah kamar.", HTTPStatus.FORBIDDEN)

        kamar = layanan.ubah_kamar(
            repo,
            str(data.get("nomor", "")).strip(),
            tipe=data.get("tipe"),
            harga=int(data["harga"]) if data.get("harga") not in (None, "") else None,
            kapasitas=int(data["kapasitas"]) if data.get("kapasitas") not in (None, "") else None,
            status=data.get("status"),
        )
        self.kirim_json({"ok": True, "pesan": f"Kamar {kamar.nomor} diperbarui."})

    def api_kamar_hapus(self, data):
        self.muat_ulang()
        if self.pengguna_sekarang()["peran"] != "admin":
            return self.kirim_galat("Hanya Admin yang dapat menghapus kamar.", HTTPStatus.FORBIDDEN)
        nomor = str(data.get("nomor", "")).strip()
        layanan.hapus_kamar(repo, nomor)
        self.kirim_json({"ok": True, "pesan": f"Kamar {nomor} dihapus."})

    # ------------------------------------------------------------------
    # Reservasi (Resepsionis dan Admin)
    # ------------------------------------------------------------------
    def wajib_staf(self) -> bool:
        peran = self.pengguna_sekarang()["peran"]
        if peran not in ("admin", "resepsionis"):
            self.kirim_galat("Masuk terlebih dahulu sebagai staf.", HTTPStatus.FORBIDDEN)
            return False
        return True

    def api_reservasi_buat(self, data):
        self.muat_ulang()
        if not self.wajib_staf():
            return
        reservasi = layanan.buat_reservasi(
            repo,
            str(data.get("kamar", "")).strip(),
            data.get("tamu", ""),
            data.get("no_hp", ""),
            data.get("checkin", ""),
            data.get("checkout", ""),
        )
        self.kirim_json({
            "ok": True,
            "pesan": f"Reservasi {reservasi.kode} dibuat untuk {reservasi.nama_tamu}.",
            "kode": reservasi.kode,
        })

    def api_reservasi_checkin(self, data):
        self.muat_ulang()
        if not self.wajib_staf():
            return
        reservasi = layanan.check_in(repo, str(data.get("kode", "")).strip().upper())
        self.kirim_json({
            "ok": True,
            "pesan": f"Check-in {reservasi.kode} berhasil untuk {reservasi.nama_tamu}.",
        })

    def api_reservasi_checkout(self, data):
        self.muat_ulang()
        if not self.wajib_staf():
            return
        invoice = layanan.check_out(repo, str(data.get("kode", "")).strip().upper())
        self.kirim_json({
            "ok": True,
            "pesan": f"Check-out {invoice['kode']} selesai. Total {invoice['total_teks']}.",
            "invoice": invoice,
        })

    def api_reservasi_batal(self, data):
        self.muat_ulang()
        if not self.wajib_staf():
            return
        pengguna = self.pengguna_sekarang()
        reservasi = layanan.batalkan_reservasi(
            repo, str(data.get("kode", "")).strip().upper(), pengguna["username"]
        )
        self.kirim_json({"ok": True, "pesan": f"Reservasi {reservasi.kode} dibatalkan."})


    # ------------------------------------------------------------------
    # Akun staf
    # ------------------------------------------------------------------
    def api_akun_daftar(self):
        self.muat_ulang()
        if not self.sudah_masuk():
            return self.kirim_galat("Masuk terlebih dahulu sebagai staf.", HTTPStatus.UNAUTHORIZED)
        if self.pengguna_sekarang()["peran"] != "admin":
            return self.kirim_galat("Hanya Admin yang dapat melihat daftar akun.", HTTPStatus.FORBIDDEN)
        self.kirim_json({"ok": True, "akun": layanan.daftar_akun(repo)})

    def api_akun_tambah(self, data):
        self.muat_ulang()
        if self.pengguna_sekarang()["peran"] != "admin":
            return self.kirim_galat("Hanya Admin yang dapat menambah staf.", HTTPStatus.FORBIDDEN)
        akun = layanan.buat_akun(
            repo,
            data.get("username", ""),
            data.get("nama", ""),
            data.get("peran", ""),
            data.get("sandi", ""),
        )
        self.kirim_json({
            "ok": True,
            "pesan": f"Akun {akun.username} ({akun.nama_role()}) berhasil dibuat.",
        })

    def api_sandi_ganti(self, data):
        self.muat_ulang()
        pengguna = self.pengguna_sekarang()
        if pengguna["peran"] not in ("admin", "resepsionis"):
            return self.kirim_galat("Masuk terlebih dahulu.", HTTPStatus.UNAUTHORIZED)
        layanan.ganti_sandi(
            repo, pengguna["username"],
            data.get("sandi_lama", ""), data.get("sandi_baru", ""),
        )
        self.kirim_json({"ok": True, "pesan": "Sandi berhasil diganti."})


def jalankan() -> None:
    repo.muat()
    alamat = (WEB_HOST, WEB_PORT)
    server = ThreadingHTTPServer(alamat, Handler)

    garis = "=" * 62
    print(f"\n{garis}")
    print("  SIPATEL WEB".center(62))
    print(f"{garis}")
    print(f"  Buka di peramban : http://{WEB_HOST}:{WEB_PORT}")
    print(f"  Data dibaca dari : {repo.kamar.__len__()} kamar, "
          f"{repo.reservasi.__len__()} reservasi pada folder data/")
    print("  Akun             : admin / admin123 atau resepsionis / resep123")
    print("  Tekan Ctrl+C untuk berhenti.")
    print(f"{garis}\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server dihentikan.")
    finally:
        sesi_web.hapus_semua_sesi()
        server.server_close()


if __name__ == "__main__":
    jalankan()
