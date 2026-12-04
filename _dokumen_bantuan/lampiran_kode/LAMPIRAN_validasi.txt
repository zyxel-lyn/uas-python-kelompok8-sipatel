"""
Validasi input dan penanganan error (Modul 14 + Modul 7).

Semua fungsi di sini menerima teks mentah dari terminal dan mengembalikan
nilai yang sudah bersih. Bila input tidak sah, fungsi melempar ValueError
dengan pesan Bahasa Indonesia yang bisa dibaca pengguna. Penangkapan
ValueError semuanya dilakukan di menus.py, bukan di sini.
"""

from datetime import date, datetime

from config import FORMAT_TANGGAL, TIPE_KAMAR


class BatalInput(Exception):
    """
    Dilempar bila pengguna mengetik 'b' untuk membatalkan form.

    Dibuat terpisah dari ValueError supaya menu tahu bedanya
    "input salah, ulangi" dan "pengguna memang ingin batal".
    """


# ----------------------------------------------------------------------
# Nilai dasar
# ----------------------------------------------------------------------
def wajib_isi(teks: str, nama_field: str) -> str:
    """Pastikan teks tidak kosong. Spasi di luar diabaikan."""
    bersih = teks.strip()
    if not bersih:
        raise ValueError(f"{nama_field} tidak boleh kosong.")
    return bersih


def teks_angka_bulat(teks: str, nama_field: str) -> int:
    """
    Ubah teks menjadi angka bulat positif.

    Menerima pemisah ribuan '350.000' maupun '350000' agar admin bisa
    mengetik harga dengan cara yang biasa dipakai di Indonesia.
    """
    bersih = teks.strip().replace(".", "").replace(" ", "")
    if not bersih:
        raise ValueError(f"{nama_field} tidak boleh kosong.")
    try:
        nilai = int(bersih)
    except ValueError:
        raise ValueError(f"{nama_field} harus berupa angka bulat, bukan '{teks.strip()}'.")
    if nilai <= 0:
        raise ValueError(f"{nama_field} harus lebih besar dari 0.")
    return nilai


def pilihan_menu(teks: str, daftar_pilihan: list[str]) -> str:
    """Pastikan input ada di daftar pilihan yang sah."""
    bersih = teks.strip()
    if bersih not in daftar_pilihan:
        raise ValueError(f"Pilihan '{bersih}' tidak tersedia.")
    return bersih


# ----------------------------------------------------------------------
# Domain hotel
# ----------------------------------------------------------------------
def nomor_kamar(teks: str) -> str:
    """Nomor kamar: 2-4 karakter, huruf atau angka."""
    bersih = teks.strip().upper()
    if not bersih:
        raise ValueError("Nomor kamar tidak boleh kosong.")
    if len(bersih) < 2 or len(bersih) > 4:
        raise ValueError("Nomor kamar harus 2 sampai 4 karakter (contoh: 101).")
    if not bersih.isalnum():
        raise ValueError("Nomor kamar hanya boleh huruf dan angka.")
    return bersih


def tipe_kamar(teks: str) -> str:
    """
    Cocokkan tipe kamar tanpa peduli huruf besar/kecil,
    lalu kembalikan ejaan bakunya dari config.TIPE_KAMAR.
    """
    bersih = teks.strip().lower()
    for tipe in TIPE_KAMAR:
        if tipe.lower() == bersih:
            return tipe
    daftar = ", ".join(TIPE_KAMAR)
    raise ValueError(f"Tipe kamar harus salah satu dari: {daftar}.")


def kapasitas(teks: str) -> int:
    """Jumlah orang per kamar: 1 sampai 6."""
    bersih = teks.strip()
    if not bersih.isdigit():
        raise ValueError("Kapasitas harus berupa angka bulat.")
    nilai = int(bersih)
    if nilai < 1 or nilai > 6:
        raise ValueError("Kapasitas harus antara 1 sampai 6 orang.")
    return nilai


def tanggal(teks: str, nama_field: str) -> date:
    """Ubah teks YYYY-MM-DD menjadi objek date."""
    bersih = teks.strip()
    try:
        return datetime.strptime(bersih, FORMAT_TANGGAL).date()
    except ValueError:
        raise ValueError(f"{nama_field} harus berformat YYYY-MM-DD (contoh: 2026-12-10).")


def rentang_tanggal(teks_checkin: str, teks_checkout: str) -> tuple[date, date]:
    """
    Validasi pasangan tanggal check-in dan check-out.

    Aturan: check-out harus setelah check-in, dan masa menginap
    minimal 1 malam serta maksimal 30 malam.
    """
    masuk = tanggal(teks_checkin, "Tanggal check-in")
    keluar = tanggal(teks_checkout, "Tanggal check-out")

    if keluar <= masuk:
        raise ValueError("Tanggal check-out harus setelah tanggal check-in.")
    jumlah_malam = (keluar - masuk).days
    if jumlah_malam > 30:
        raise ValueError("Masa menginap maksimal 30 malam per reservasi.")
    return masuk, keluar


def no_hp(teks: str) -> str:
    """Nomor HP: 10-14 digit, boleh diawali +62."""
    bersih = teks.strip().replace(" ", "").replace("-", "")
    angka = bersih.lstrip("+")
    if not angka.isdigit():
        raise ValueError("Nomor HP hanya boleh berisi angka.")
    if len(angka) < 10 or len(angka) > 14:
        raise ValueError("Nomor HP harus 10 sampai 14 digit.")
    return bersih


def password_kuat(teks: str) -> str:
    """Password minimal 6 karakter, tidak boleh hanya angka."""
    if len(teks) < 6:
        raise ValueError("Password minimal 6 karakter.")
    if teks.isdigit():
        raise ValueError("Password tidak boleh hanya berisi angka.")
    return teks
