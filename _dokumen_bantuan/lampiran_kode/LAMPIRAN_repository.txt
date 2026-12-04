"""
Lapisan penyimpanan data (repository).

Penerapan Modul 8 (List): seluruh data disimpan sebagai list of dict,
        diproses dengan append, for, list comprehension, dan slicing.
Penerapan Modul 11 (Dictionary): tiap record adalah dict key-value,
        akses memakai data["kamar"], data.get("status"), dan update.
Penerapan Modul 14 (Exception): menangani FileNotFoundError dan
        json.JSONDecodeError saat file data rusak atau belum ada.

Lapisan ini TIDAK memanggil input() dan TIDAK mencetak apa pun ke layar.
Semua urusan tampilan ada di ui.py. Dengan begitu repository bisa diuji
tanpa terminal interaktif.
"""

import json
from datetime import datetime

from config import DATA_DIR, FILE_KAMAR, FILE_RESERVASI, FILE_USERS
from models import Kamar, Reservasi, User


# ----------------------------------------------------------------------
# Utilitas baca / tulis JSON
# ----------------------------------------------------------------------
def baca_json(path, kunci: str) -> list:
    """
    Baca file JSON yang bentuknya {"kunci": [...]}.

    Mengembalikan list kosong bila file belum ada atau isinya rusak.
    Kerusakan file tidak boleh membuat program mati di tengah shift.
    """
    try:
        with open(path, "r", encoding="utf-8") as berkas:
            isi = json.load(berkas)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        # Cadangkan file rusak supaya datanya tidak hilang begitu saja.
        cadangan = path.with_suffix(".rusak")
        try:
            path.replace(cadangan)
        except OSError:
            pass
        return []

    if not isinstance(isi, dict):
        return []
    daftar = isi.get(kunci, [])
    if not isinstance(daftar, list):
        return []
    return daftar


def tulis_json(path, kunci: str, daftar: list) -> None:
    """Simpan list ke file JSON dengan format rapi (indent 2)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    sementara = path.with_suffix(".tmp")
    with open(sementara, "w", encoding="utf-8") as berkas:
        json.dump({kunci: daftar}, berkas, indent=2, ensure_ascii=False)
    # Tulis ke file sementara lalu ganti, supaya file asli tidak setengah
    # tertulis kalau program mati di tengah proses simpan.
    sementara.replace(path)


# ----------------------------------------------------------------------
# Repository
# ----------------------------------------------------------------------
class Repository:
    """
    Satu objek yang memegang semua data di memori dan menyimpannya
    ke disk setiap kali ada perubahan.
    """

    def __init__(self):
        self.users: list[User] = []
        self.kamar: list[Kamar] = []
        self.reservasi: list[Reservasi] = []

    # ------------------------------------------------------------------
    # Muat & simpan
    # ------------------------------------------------------------------
    def muat(self) -> None:
        """Baca seluruh data dari disk. Buat data awal bila kosong."""
        self.users = [User.from_dict(d) for d in baca_json(FILE_USERS, "users")]
        self.kamar = [Kamar.from_dict(d) for d in baca_json(FILE_KAMAR, "kamar")]
        self.reservasi = [
            Reservasi.from_dict(d) for d in baca_json(FILE_RESERVASI, "reservasi")
        ]

        if not self.kamar:
            self.buat_data_awal()
            self.simpan_semua()

    def simpan_kamar(self) -> None:
        tulis_json(FILE_KAMAR, "kamar", [k.to_dict() for k in self.kamar])

    def simpan_reservasi(self) -> None:
        tulis_json(
            FILE_RESERVASI, "reservasi", [r.to_dict() for r in self.reservasi]
        )

    def simpan_users(self) -> None:
        tulis_json(FILE_USERS, "users", [u.to_dict() for u in self.users])

    def simpan_semua(self) -> None:
        self.simpan_kamar()
        self.simpan_reservasi()
        self.simpan_users()

    # ------------------------------------------------------------------
    # Data awal (seed)
    # ------------------------------------------------------------------
    def buat_data_awal(self) -> None:
        """
        Isi data contoh supaya program langsung bisa didemokan.
        Password bawaan: admin / admin123, resepsionis / resep123.
        """
        from hashlib import sha256

        def hash_password(teks: str) -> str:
            return sha256(teks.encode("utf-8")).hexdigest()

        self.users = [
            User("admin", hash_password("admin123"), "Administrator", "admin"),
            User("resepsionis", hash_password("resep123"), "Rina Resepsionis", "resepsionis"),
        ]

        daftar_kamar = [
            ("101", "Standard", 350_000, 2),
            ("102", "Standard", 350_000, 2),
            ("103", "Standard", 350_000, 2),
            ("201", "Deluxe", 500_000, 3),
            ("202", "Deluxe", 500_000, 3),
            ("301", "Suite", 900_000, 4),
            ("302", "Suite", 900_000, 4),
            ("104", "Standard", 350_000, 2),
        ]
        self.kamar = [
            Kamar(nomor=n, tipe=t, harga=h, kapasitas=k) for n, t, h, k in daftar_kamar
        ]

        # Nama tamu contoh ini memang fiktif karena ini data demo, bukan
        # testimoni atau bukti transaksi nyata.
        hari_ini = datetime.now().date()
        self.reservasi = [
            Reservasi(
                kode="RSV-0001",
                nama_tamu="Budi Santoso",
                no_hp="081234567890",
                nomor_kamar="101",
                checkin=hari_ini.isoformat(),
                checkout=hari_ini.replace(day=min(hari_ini.day + 2, 28)).isoformat(),
                status="checkin",
                harga_per_malam=350_000,
            ),
            Reservasi(
                kode="RSV-0002",
                nama_tamu="Siti Aminah",
                no_hp="081298765432",
                nomor_kamar="201",
                checkin=hari_ini.replace(day=min(hari_ini.day + 3, 28)).isoformat(),
                checkout=hari_ini.replace(day=min(hari_ini.day + 5, 28)).isoformat(),
                status="dipesan",
                harga_per_malam=500_000,
            ),
        ]

    # ------------------------------------------------------------------
    # Query user
    # ------------------------------------------------------------------
    def cari_user(self, username: str) -> User | None:
        """Cari user dengan username (case-insensitive). Modul 6 + Modul 11."""
        target = username.strip().lower()
        for user in self.users:
            if user.username.lower() == target:
                return user
        return None

    def tambah_user(self, user: User) -> None:
        self.users.append(user)
        self.simpan_users()

    # ------------------------------------------------------------------
    # Query kamar
    # ------------------------------------------------------------------
    def cari_kamar(self, nomor: str) -> Kamar | None:
        target = str(nomor).strip()
        for kamar in self.kamar:
            if kamar.nomor == target:
                return kamar
        return None

    def urut_kamar(self) -> list[Kamar]:
        """Kamar terurut berdasarkan nomor (Modul 8: sort + key)."""
        return sorted(self.kamar, key=lambda k: k.nomor)

    def cari_kamar_berdasarkan_tipe(self, tipe: str) -> list[Kamar]:
        """Filter kamar per tipe (Modul 8: list comprehension)."""
        tipe_lower = tipe.strip().lower()
        return [k for k in self.kamar if k.tipe.lower() == tipe_lower]

    def tambah_kamar(self, kamar: Kamar) -> None:
        self.kamar.append(kamar)
        self.simpan_kamar()

    def hapus_kamar(self, nomor: str) -> None:
        self.kamar = [k for k in self.kamar if k.nomor != str(nomor)]
        self.simpan_kamar()

    # ------------------------------------------------------------------
    # Query reservasi
    # ------------------------------------------------------------------
    def kode_reservasi_berikut(self) -> str:
        """Buat kode RSV-XXXX berdasarkan nomor terbesar yang sudah ada."""
        nomor_terbesar = 0
        for reservasi in self.reservasi:
            bagian_angka = reservasi.kode.replace("RSV-", "")
            if bagian_angka.isdigit() and int(bagian_angka) > nomor_terbesar:
                nomor_terbesar = int(bagian_angka)
        return f"RSV-{nomor_terbesar + 1:04d}"

    def cari_reservasi(self, kode: str) -> Reservasi | None:
        target = kode.strip().upper()
        for reservasi in self.reservasi:
            if reservasi.kode.upper() == target:
                return reservasi
        return None

    def reservasi_aktif_untuk_kamar(self, nomor_kamar: str) -> list[Reservasi]:
        """Reservasi berstatus dipesan/checkin untuk satu kamar."""
        return [r for r in self.reservasi if r.nomor_kamar == str(nomor_kamar) and r.aktif()]

    def bentrok(self, calon: Reservasi) -> Reservasi | None:
        """Cari reservasi aktif yang bentrok dengan calon (Modul 6 + 8)."""
        for reservasi in self.reservasi:
            if calon.kode and reservasi.kode == calon.kode:
                continue
            if reservasi.bentrok_dengan(calon):
                return reservasi
        return None

    def tambah_reservasi(self, reservasi: Reservasi) -> None:
        self.reservasi.append(reservasi)
        self.simpan_reservasi()

    def simpan_reservasi_ubah(self) -> None:
        self.simpan_reservasi()

    def riwayat(self, hanya_selesai: bool = False) -> list[Reservasi]:
        """
        Riwayat reservasi terbaru di atas.
        Membandingkan string tanggal ISO aman untuk urutan karena formatnya
        selalu YYYY-MM-DD.
        """
        daftar = self.reservasi
        if hanya_selesai:
            daftar = [r for r in daftar if r.status == "selesai"]
        return sorted(daftar, key=lambda r: r.checkin, reverse=True)
