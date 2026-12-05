"""
Pengujian alur terminal end-to-end (tanpa keyboard manusia).

Skrip ini menjalankan main.py sebagai proses terpisah, memberi input
persis seperti yang diketik pengguna, lalu memeriksa output layarnya.
Tujuannya membuktikan bahwa menu benar-benar berjalan, bukan hanya
unit test yang lolos.

Cara menjalankan:
    python test_alur_terminal.py

Semua tulisan file terjadi di folder sementara (data asli tidak disentuh),
karena variabel DATA_DIR repository diarahkan lewat variabel lingkungan
HOTEL_DATA_DIR.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
PY = sys.executable


def jalankan(daftar_input: list[str], folder_data: Path, timeout: int = 60) -> str:
    """Jalankan main.py dengan input tertentu, kembalikan gabungan stdout."""
    teks_input = "\n".join(daftar_input) + "\n"
    lingkungan = os.environ.copy()
    lingkungan["HOTEL_DATA_DIR"] = str(folder_data)
    lingkungan["PYTHONIOENCODING"] = "utf-8"

    hasil = subprocess.run(
        [PY, str(BASE / "main.py")],
        input=teks_input,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        cwd=str(BASE),
        env=lingkungan,
    )
    return (hasil.stdout or "") + "\n" + (hasil.stderr or "")


def cek(nama: str, kondisi: bool, keluaran: str, penanda: str) -> bool:
    status = "PASS" if kondisi else "GAGAL"
    print(f"[{status}] {nama}")
    if not kondisi:
        print("        penanda yang dicari:", penanda)
        potongan = keluaran[-1200:]
        print("        --- keluaran terakhir ---")
        for baris in potongan.splitlines():
            print("        " + baris)
    return kondisi


def main() -> int:
    folder = Path(tempfile.mkdtemp(prefix="hotel_uji_"))
    lulus = 0
    total = 0

    def uji(nama, kondisi, keluaran, penanda):
        nonlocal lulus, total
        total += 1
        if cek(nama, kondisi, keluaran, penanda):
            lulus += 1

    # ------------------------------------------------------------------
    # Skenario 1: login salah 1x lalu benar, lihat daftar kamar, logout
    # ------------------------------------------------------------------
    out = jalankan([
        "admin", "salahsekali",
        "admin", "admin123", "",
        "1", "",          # lihat semua kamar + enter
        "0",              # logout
        "n",              # tidak login lagi
    ], folder)
    uji("Login gagal memberi pesan", "tidak sesuai" in out, out, "pesan kredensial tidak sesuai")
    uji("Login benar masuk menu Admin", "MENU ADMIN" in out, out, "MENU ADMIN")
    uji("Tabel kamar tercetak", "101" in out and "Standard" in out, out, "101/Standard")
    uji("Menu admin memuat CRUD kamar",
        all(k in out for k in ("Tambah kamar", "Ubah data kamar", "Hapus kamar")), out, "CRUD")

    # ------------------------------------------------------------------
    # Skenario 2: role resepsionis tidak punya menu kelola kamar
    # ------------------------------------------------------------------
    out = jalankan([
        "resepsionis", "resep123", "",
        "0", "n",
    ], folder)
    uji("Resepsionis masuk", "MENU RESEPSIONIS" in out, out, "MENU RESEPSIONIS")
    uji("Resepsionis tidak melihat menu tambah kamar",
        "Tambah kamar" not in out, out, "Tambah kamar tidak boleh ada")
    uji("Resepsionis melihat menu reservasi",
        "Buat reservasi baru" in out and "Check-in tamu" in out, out, "reservasi/checkin")

    # ------------------------------------------------------------------
    # Skenario 3: tambah kamar dengan harga tidak valid lalu valid
    # ------------------------------------------------------------------
    out = jalankan([
        "admin", "admin123", "",
        "2", "105", "Standard", "abc",   # harga huruf -> ditolak
        "",                               # enter (pause)
        "2", "105", "Standard", "400.000", "3", "",   # berhasil
        "0", "n",
    ], folder)
    uji("Harga huruf ditolak", "Harga harus berupa angka bulat" in out, out, "pesan harga")
    uji("Kamar baru tersimpan", "Kamar 105" in out and "ditambahkan" in out, out, "ditambahkan")

    # ------------------------------------------------------------------
    # Skenario 4: hapus kamar yang masih punya reservasi aktif
    # ------------------------------------------------------------------
    out = jalankan([
        "admin", "admin123", "",
        "4", "101", "",   # kamar 101 punya RSV-0001 status checkin
        "0", "n",
    ], folder)
    uji("Hapus kamar terikat reservasi ditolak",
        "masih terikat reservasi aktif" in out, out, "pesan terikat")

    # ------------------------------------------------------------------
    # Skenario 5: membuat reservasi dengan tanggal terbalik
    # ------------------------------------------------------------------
    out = jalankan([
        "resepsionis", "resep123", "",
        "2", "103", "Tamu Uji", "081234567890", "2026-12-20", "2026-12-15",
        "",               # pause setelah gagal
        "0", "n",
    ], folder)
    uji("Tanggal terbalik ditolak",
        "check-out harus setelah" in out, out, "pesan tanggal")

    # ------------------------------------------------------------------
    # Skenario 6: reservasi bentrok tanggal di kamar yang sama
    # ------------------------------------------------------------------
    out = jalankan([
        "resepsionis", "resep123", "",
        "2", "201", "Tamu Bentrok", "081234567891", "2026-12-20", "2026-12-22",
        "y",              # simpan pertama
        "",               # pause
        "2", "201", "Tamu Kedua", "081234567892", "2026-12-21", "2026-12-23",
        "",               # pause setelah gagal bentrok
        "0", "n",
    ], folder)
    uji("Reservasi pertama berhasil", "berhasil dibuat" in out, out, "berhasil dibuat")
    uji("Reservasi bentrok ditolak", "sudah dibooking" in out, out, "sudah dibooking")

    # ------------------------------------------------------------------
    # Skenario 7: check-in lalu check-out, biaya dihitung benar
    # ------------------------------------------------------------------
    out = jalankan([
        "resepsionis", "resep123", "",
        "2", "104", "Budi Uji", "081234567893", "2026-12-20", "2026-12-23",
        "y", "",
        "3", "RSV-0004", "y", "",
        "4", "RSV-0004", "y", "",
        "0", "n",
    ], folder)
    uji("Check-in berhasil", "Check-in RSV-0004 berhasil" in out, out, "checkin")
    uji("Invoice menampilkan total biaya",
        "TOTAL BIAYA" in out and "Rp 1.050.000" in out, out, "Rp 1.050.000")
    uji("Check-out selesai", "Check-out RSV-0004 selesai" in out, out, "checkout selesai")

    # ------------------------------------------------------------------
    # Skenario 8: check-in dobel pada reservasi yang sudah selesai
    # ------------------------------------------------------------------
    out = jalankan([
        "resepsionis", "resep123", "",
        "3", "RSV-0004", "",
        "0", "n",
    ], folder)
    uji("Check-in ulang ditolak", "tidak bisa check-in" in out, out, "tidak bisa check-in")

    # ------------------------------------------------------------------
    # Skenario 9: input menu bukan angka
    # ------------------------------------------------------------------
    out = jalankan([
        "admin", "admin123", "",
        "abc", "",
        "99", "",
        "0", "n",
    ], folder)
    uji("Menu bukan angka tidak crash",
        "Nomor menu tidak ada di daftar" in out and "Traceback" not in out, out, "tidak ada traceback")

    # ------------------------------------------------------------------
    # Skenario 10: file data rusak saat program dijalankan
    # ------------------------------------------------------------------
    folder_rusak = Path(tempfile.mkdtemp(prefix="hotel_rusak_"))
    (folder_rusak / "kamar.json").write_text("{rusak", encoding="utf-8")
    out = jalankan([
        "admin", "admin123", "",
        "1", "",
        "0", "n",
    ], folder_rusak)
    uji("File rusak tidak membuat crash",
        "Traceback" not in out and "MENU ADMIN" in out, out, "tanpa traceback")
    uji("File rusak dicadangkan",
        any(p.name.endswith(".rusak") for p in folder_rusak.iterdir()), out, "file .rusak")

    # ------------------------------------------------------------------
    # Skenario 11: laporan pendapatan setelah ada reservasi selesai
    # ------------------------------------------------------------------
    out = jalankan([
        "admin", "admin123", "",
        "8", "",
        "9", "",
        "10", "",
        "0", "n",
    ], folder)
    uji("Rekap pendapatan tampil", "REKAP PENDAPATAN" in out, out, "REKAP PENDAPATAN")
    uji("Okupansi tampil", "OKUPANSI" in out, out, "Okupansi")
    uji("Statistik per tipe tampil", "STATISTIK PER TIPE KAMAR" in out, out, "STATISTIK")

    # ------------------------------------------------------------------
    # Skenario 12: login 3x gagal -> sesi ditutup
    # ------------------------------------------------------------------
    out = jalankan([
        "admin", "x", "admin", "y", "admin", "z",
        "n",
    ], folder)
    uji("3x gagal menutup sesi", "Terlalu banyak percobaan" in out, out, "Terlalu banyak")

    # ------------------------------------------------------------------
    # Skenario 13: pembatalan reservasi membebaskan kamar
    # ------------------------------------------------------------------
    out = jalankan([
        "resepsionis", "resep123", "",
        "5", "RSV-0002", "y", "",
        "0", "n",
        "admin", "admin123", "",
        "7", "1", "",
        "0", "n",
    ], folder)
    uji("Reservasi dibatalkan", "dibatalkan" in out, out, "dibatalkan")

    print()
    print(f"HASIL AKHIR: {lulus}/{total} skenario terminal lulus")
    print(f"Folder data uji: {folder}")

    shutil.rmtree(folder, ignore_errors=True)
    shutil.rmtree(folder_rusak, ignore_errors=True)
    return 0 if lulus == total else 1


if __name__ == "__main__":
    sys.exit(main())
