"""
Kunci bersama untuk aplikasi web.

Peramban tidak pernah memegang token rahasia: setelah login, server membuat
token acak, menyimpannya di berkas inilah (bukan di kode), dan peramban hanya
menerima cookie berisi token itu. Berkas ini dihapus saat server berhenti,
sehingga sesi web tidak bisa dibajak setelah proses mati.

Kunci CSRF juga dibuat acak pada setiap proses, untuk menunjukkan bahwa
permintaan POST benar datang dari formulir yang dilayani server ini.
"""

import secrets
from pathlib import Path

from config import DATA_DIR

FILE_SESI = DATA_DIR / "sesi_web.json"

# Token untuk memeriksa POST. Berbeda setiap kali server dijalankan.
TOKEN_CSRF = secrets.token_urlsafe(24)


def _pastikan_folder() -> None:
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)


def baca_sesi() -> dict:
    """Token sesi tersimpan: {token: {username, peran, dibuat}}."""
    import json

    try:
        with open(FILE_SESI, "r", encoding="utf-8") as berkas:
            isi = json.load(berkas)
        return isi if isinstance(isi, dict) else {}
    except (FileNotFoundError, ValueError):
        return {}


def simpan_sesi(sesi: dict) -> None:
    import json

    _pastikan_folder()
    with open(FILE_SESI, "w", encoding="utf-8") as berkas:
        json.dump(sesi, berkas, indent=2)


def buat_sesi(username: str, peran: str) -> str:
    sesi = baca_sesi()
    token = secrets.token_urlsafe(32)
    sesi[token] = {"username": username, "peran": peran}
    simpan_sesi(sesi)
    return token


def hapus_sesi(token: str) -> None:
    sesi = baca_sesi()
    sesi.pop(token, None)
    simpan_sesi(sesi)


def hapus_semua_sesi() -> None:
    """Dipanggil saat server web berhenti, agar tidak ada sesi menggantung."""
    try:
        FILE_SESI.unlink()
    except FileNotFoundError:
        pass
