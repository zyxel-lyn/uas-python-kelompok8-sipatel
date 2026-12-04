"""
Model objek sistem manajemen hotel.

Penerapan Modul 13 (Object & Class):
- class User, Kamar, Reservasi masing-masing punya atribut dan method
- method __init__ untuk membentuk objek
- method to_dict() dan from_dict() untuk menghubungkan objek dengan JSON
- property untuk nilai turunan yang selalu konsisten

Penerapan Modul 2 (tipe data): harga= int, tersedia= bool, kode/nomor= str.
Penerapan Modul 4 (operator): perhitungan biaya dan perbandingan tanggal.
"""

from dataclasses import dataclass, field
from datetime import date, datetime

from config import FORMAT_TANGGAL

# Status kamar yang diakui sistem.
STATUS_KAMAR = ("tersedia", "maintenance")

# Status reservasi yang diakui sistem.
STATUS_RESERVASI = ("dipesan", "checkin", "selesai", "dibatalkan")

# Status yang masih menahan kamar pada rentang tanggalnya.
STATUS_AKTIF = ("dipesan", "checkin")


@dataclass
class User:
    """Akun staf yang bisa login ke sistem."""

    username: str
    password_hash: str
    nama: str
    role: str  # "admin" atau "resepsionis"

    def nama_role(self) -> str:
        """Nama role dalam bentuk yang layak ditampilkan."""
        if self.role == "admin":
            return "Admin"
        return "Resepsionis"

    def to_dict(self) -> dict:
        return {
            "username": self.username,
            "password_hash": self.password_hash,
            "nama": self.nama,
            "role": self.role,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            username=data["username"],
            password_hash=data["password_hash"],
            nama=data["nama"],
            role=data["role"],
        )


@dataclass
class Kamar:
    """Satu unit kamar hotel. Harga dalam rupiah (int)."""

    nomor: str
    tipe: str
    harga: int
    kapasitas: int
    status: str = "tersedia"

    def to_dict(self) -> dict:
        return {
            "nomor": self.nomor,
            "tipe": self.tipe,
            "harga": self.harga,
            "kapasitas": self.kapasitas,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Kamar":
        return cls(
            nomor=str(data["nomor"]),
            tipe=data["tipe"],
            harga=int(data["harga"]),
            kapasitas=int(data["kapasitas"]),
            status=data.get("status", "tersedia"),
        )

    def bisa_dipesan(self) -> bool:
        """Kamar hanya bisa dipesan kalau tidak sedang maintenance."""
        return self.status == "tersedia"


@dataclass
class Reservasi:
    """
    Satu transaksi penginapan.

    Objek ini menyimpan data mentah (string tanggal) agar mudah ditulis
    ke JSON, lalu menyediakan property turunan: tanggal_obj, jumlah_malam,
    dan total_biaya.
    """

    kode: str
    nama_tamu: str
    no_hp: str
    nomor_kamar: str
    checkin: str
    checkout: str
    status: str = "dipesan"
    harga_per_malam: int = 0
    dibatalkan_oleh: str = ""
    selesai_pada: str = ""

    # ------------------------------------------------------------------
    # Nilai turunan
    # ------------------------------------------------------------------
    @property
    def tanggal_checkin(self) -> date:
        return datetime.strptime(self.checkin, FORMAT_TANGGAL).date()

    @property
    def tanggal_checkout(self) -> date:
        return datetime.strptime(self.checkout, FORMAT_TANGGAL).date()

    @property
    def jumlah_malam(self) -> int:
        """Selisih hari antara check-out dan check-in (Modul 4: operator -)."""
        selisih = self.tanggal_checkout - self.tanggal_checkin
        return selisih.days

    @property
    def total_biaya(self) -> int:
        """
        Biaya menginap = harga per malam x jumlah malam.
        Model tidak menyimpan biaya, selalu dihitung, supaya tidak pernah
        ada angka basi saat harga kamar berubah.
        """
        return self.harga_per_malam * self.jumlah_malam

    # ------------------------------------------------------------------
    # Logika status
    # ------------------------------------------------------------------
    def aktif(self) -> bool:
        """True bila reservasi masih menahan kamar."""
        return self.status in STATUS_AKTIF

    def bentrok_dengan(self, lain: "Reservasi") -> bool:
        """
        Cek dua reservasi beririsan tanggal di kamar yang sama.

        Aturan hotel: tamu keluar pagi ini, tamu baru masuk siang ini,
        jadi tanggal check-out dan check-in yang sama TIDAK dianggap bentrok.
        Akibatnya perbandingan memakai < bukan <=.
        """
        if self.nomor_kamar != lain.nomor_kamar:
            return False
        if not self.aktif() or not lain.aktif():
            return False
        checkin_baru = lain.tanggal_checkin
        checkout_baru = lain.tanggal_checkout
        return self.tanggal_checkin < checkout_baru and checkin_baru < self.tanggal_checkout

    def ubah_status(self, status_baru: str, oleh: str = "") -> None:
        """Pindahkan status reservasi, sambil mencatat siapa dan kapan."""
        if status_baru not in STATUS_RESERVASI:
            raise ValueError(f"Status reservasi tidak dikenal: {status_baru}")
        if status_baru == "dibatalkan":
            self.dibatalkan_oleh = oleh
        if status_baru == "selesai":
            self.selesai_pada = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.status = status_baru

    # ------------------------------------------------------------------
    # Serialisasi
    # ------------------------------------------------------------------
    def to_dict(self) -> dict:
        return {
            "kode": self.kode,
            "nama_tamu": self.nama_tamu,
            "no_hp": self.no_hp,
            "nomor_kamar": self.nomor_kamar,
            "checkin": self.checkin,
            "checkout": self.checkout,
            "status": self.status,
            "harga_per_malam": self.harga_per_malam,
            "dibatalkan_oleh": self.dibatalkan_oleh,
            "selesai_pada": self.selesai_pada,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Reservasi":
        return cls(
            kode=data["kode"],
            nama_tamu=data["nama_tamu"],
            no_hp=data.get("no_hp", ""),
            nomor_kamar=str(data["nomor_kamar"]),
            checkin=data["checkin"],
            checkout=data["checkout"],
            status=data.get("status", "dipesan"),
            harga_per_malam=int(data.get("harga_per_malam", 0)),
            dibatalkan_oleh=data.get("dibatalkan_oleh", ""),
            selesai_pada=data.get("selesai_pada", ""),
        )
