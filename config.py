"""
Konfigurasi global sistem.

Berisi konstanta yang dipakai hampir seluruh modul: lokasi file data,
format tanggal, dan tarif tambahan. Tidak ada logika di sini, hanya nilai.
"""

# Direktori file ini sendiri, supaya program tetap jalan walau dibuka
# dari folder lain (misal: python C:/.../main.py dari terminal lain).
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# HOTEL_DATA_DIR dipakai oleh test_alur_terminal.py supaya pengujian
# otomatis tidak menimpa data asli. Bila tidak diisi, pakai folder data/.
DATA_DIR = Path(os.environ.get("HOTEL_DATA_DIR", BASE_DIR / "data"))

FILE_KAMAR = DATA_DIR / "kamar.json"
FILE_RESERVASI = DATA_DIR / "reservasi.json"
FILE_USERS = DATA_DIR / "users.json"

# Format tanggal seluruh sistem. Dipakai datetime.strptime di validasi.
FORMAT_TANGGAL = "%Y-%m-%d"

# Batas login gagal sebelum sesi ditutup. Mencegah orang menebak password
# terus-menerus di terminal.
MAKS_LOGIN_GAGAL = 3

# Tipe kamar yang diakui sistem. Dipakai untuk validasi input tipe.
TIPE_KAMAR = ("Standard", "Deluxe", "Suite")

# Status kamar dan status reservasi didefinisikan di models.py,
# bukan di sini, karena itu bagian dari aturan objeknya.
