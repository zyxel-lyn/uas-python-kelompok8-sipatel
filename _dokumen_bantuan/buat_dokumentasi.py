"""
Dokumentasi visual: mengubah rekaman teks terminal menjadi gambar PNG.

Tujuan: keluaran program bisa ditampilkan di laporan PDF dan slide,
tanpa perlu print-screen manual.

Cara menjalankan (di folder project):
    python _dokumen_bantuan/buat_dokumentasi.py

Hasil gambar disimpan di _dokumen_bantuan/images/.
"""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
GAMBAR = Path(__file__).resolve().parent / "images"
GAMBAR.mkdir(exist_ok=True)

FONT = "C:/Windows/Fonts/consola.ttf"
FONT_BOLD = "C:/Windows/Fonts/consolab.ttf"

WARNA_LATAR = (18, 20, 28)
WARNA_TEKS = (232, 234, 240)
WARNA_OK = (120, 220, 160)
WARNA_GAGAL = (255, 130, 130)
WARNA_PERINGATAN = (255, 205, 110)
WARNA_INFO = (140, 190, 255)


def warna_baris(teks: str):
    """Pewarnaan sederhana mengikuti prefix pesan program."""
    if "[OK]" in teks:
        return WARNA_OK
    if "[GAGAL]" in teks:
        return WARNA_GAGAL
    if "[!]" in teks:
        return WARNA_PERINGATAN
    if "[i]" in teks:
        return WARNA_INFO
    if teks.strip().startswith("="):
        return (110, 116, 140)
    return WARNA_TEKS


def gambar_terminal(baris: list[str], path: Path, ukuran: int = 15, judul: str = ""):
    font = ImageFont.truetype(FONT, ukuran)
    font_bold = ImageFont.truetype(FONT_BOLD, ukuran)

    # lebar mengikuti baris terpanjang, dibatasi
    lebar_karakter = max(len(b) for b in baris + [judul])
    padding = 28
    lebar = min(lebar_karakter * int(ukuran * 0.62) + padding * 2, 1900)
    tinggi_baris = int(ukuran * 1.55)
    tinggi = tinggi_baris * (len(baris) + 2) + padding * 2

    gambar = Image.new("RGB", (lebar, tinggi), WARNA_LATAR)
    d = ImageDraw.Draw(gambar)

    # bar judul jendela
    d.rectangle([0, 0, lebar, int(ukuran * 2.2)], fill=(32, 35, 48))
    for i, w in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        cx = 22 + i * 22
        d.ellipse([cx - 7, int(ukuran * 0.55), cx + 7, int(ukuran * 0.55) + 14], fill=w)
    if judul:
        d.text((100, int(ukuran * 0.55)), judul, font=font_bold, fill=(200, 204, 220))

    y = int(ukuran * 2.2) + padding // 2
    for teks in baris:
        warna = warna_baris(teks)
        d.text((padding, y), teks.expandtabs(4), font=font, fill=warna)
        y += tinggi_baris

    gambar.save(path)
    return path


def muat_ulang_keluaran() -> dict[str, str]:
    """Jalankan ulang program untuk menangkap keluaran (data di folder sementara)."""
    import tempfile
    import os

    folder = Path(tempfile.mkdtemp(prefix="dokvis_"))
    lingkungan = os.environ.copy()
    lingkungan["HOTEL_DATA_DIR"] = str(folder)
    lingkungan["PYTHONIOENCODING"] = "utf-8"

    skenario = {
        "login_dan_menu": "admin\nsalah\nadmin\nadmin123\n\n1\n\n0\nn\n",
        "reservasi_checkin_checkout": (
            "resepsionis\nresep123\n\n2\n202\nDewi Lestari\n081377788899\n"
            "2026-12-20\n2026-12-23\ny\n\n3\nRSV-0003\ny\n\n4\nRSV-0003\ny\n\n0\nn\n"
        ),
        "laporan_admin": "admin\nadmin123\n\n8\n\n9\n\n10\n\n0\nn\n",
    }

    hasil = {}
    for nama, input_teks in skenario.items():
        proses = subprocess.run(
            [sys.executable, "main.py"], input=input_teks, capture_output=True,
            text=True, encoding="utf-8", cwd=str(BASE), env=lingkungan,
        )
        hasil[nama] = proses.stdout
    import shutil
    shutil.rmtree(folder, ignore_errors=True)
    return hasil


MENU_PREFIX = ("1. ", "2. ", "3. ", "4. ", "5. ", "6. ", "7. ",
               "8. ", "9. ", "10. ", "11. ", "0. ")


def potong_menu(teks: str) -> list[str]:
    """Buang blok daftar menu supaya gambar tidak dipenuhi pengulangan."""
    hasil = []
    lewati = False
    for baris in teks.splitlines():
        st = baris.strip()
        if st == "MENU:":
            lewati = True
            hasil.append("  MENU: (1 sampai 11, sama seperti sebelumnya)")
            continue
        if lewati and st.startswith(MENU_PREFIX):
            continue
        if lewati and st.startswith("0. "):
            continue
        if st.startswith("-" * 10) or st.startswith("=" * 10):
            lewati = False
            hasil.append("  " + "-" * 72)
            continue
        hasil.append(baris.rstrip())
    return [h for h in hasil if h.strip()]



def ringkas_untuk_dokumen(teks: str, mulai: str, selesai: str,
                          konteks_sebelum: int = 3) -> list[str]:
    """
    Ambil potongan keluaran dari beberapa baris sebelum 'mulai'
    sampai baris yang memuat 'selesai' (inklusif), tanpa blok menu.

    konteks_sebelum dipakai supaya pembaca masih melihat judul bagiannya
    dan baris yang memicu proses (misal nama menu yang dipilih).
    """
    baris_semua = []
    for baris in teks.splitlines():
        st = baris.strip()
        if st == "MENU:" or st.startswith(MENU_PREFIX):
            continue
        baris_semua.append(baris.rstrip())

    awal = None
    for i, baris in enumerate(baris_semua):
        if mulai in baris:
            awal = i
            break
    if awal is None:
        return baris_semua[:40]

    awal = max(0, awal - konteks_sebelum)
    hasil = []
    for baris in baris_semua[awal:]:
        hasil.append(baris)
        if selesai in baris and baris.strip():
            break
    return hasil


def main():
    keluaran = muat_ulang_keluaran()

    judul_gambar = {
        "login_dan_menu": "python main.py - login Admin dan daftar kamar",
        "reservasi_checkin_checkout": "python main.py - reservasi, check-in, check-out",
        "laporan_admin": "python main.py - rekap pendapatan dan okupansi",
    }
    # Setiap gambar dibatasi satu potongan peristiwa supaya muat satu halaman.
    MAKS_BARIS = 55
    potongan = {
        "login_dan_menu": ("Login staf hotel", "Tekan Enter untuk melanjutkan"),
        "reservasi_checkin_checkout": ("Ringkasan reservasi", "berhasil dibuat"),
        "laporan_admin": ("REKAP PENDAPATAN", "TOTAL KESELURUHAN"),
    }
    for nama, teks in keluaran.items():
        mulai, selesai = potongan[nama]
        baris = ringkas_untuk_dokumen(teks, mulai, selesai)[:MAKS_BARIS]
        path = GAMBAR / f"{nama}.png"
        gambar_terminal(baris, path, judul=judul_gambar[nama])
        print("dibuat:", path, f"({len(baris)} baris)")

    # Gambar tambahan: alur reservasi, check-in, dan invoice dipisah.
    teks_res = keluaran["reservasi_checkin_checkout"]
    pasangan = {
        "invoice_checkout": ("INVOICE CHECK-OUT", "Kamar 202 kembali tersedia"),
        "statistik_tipe": ("STATISTIK PER TIPE KAMAR", "Suite"),
    }
    for nama, (mulai, selesai) in pasangan.items():
        baris = ringkas_untuk_dokumen(teks_res if nama == "invoice_checkout" else keluaran["laporan_admin"], mulai, selesai)[:MAKS_BARIS]
        path = GAMBAR / f"{nama}.png"
        judul = "python main.py - invoice check-out" if nama == "invoice_checkout" else "python main.py - statistik per tipe kamar"
        gambar_terminal(baris, path, judul=judul)
        print("dibuat:", path, f"({len(baris)} baris)")

    # gambar ringkasan pengujian
    proses = subprocess.run(
        [sys.executable, "test_sistem.py"], capture_output=True, text=True,
        encoding="utf-8", cwd=str(BASE),
    )
    # unittest menulis hasilnya ke stderr, jadi keduanya digabung.
    keluaran_unit = proses.stderr + proses.stdout
    ringkas = [b for b in keluaran_unit.splitlines() if b.startswith(("Ran ", "OK", "FAILED"))]
    proses2 = subprocess.run(
        [sys.executable, "test_alur_terminal.py"], capture_output=True, text=True,
        encoding="utf-8", cwd=str(BASE),
    )
    ringkas2 = [b for b in proses2.stdout.splitlines() if b.startswith("HASIL AKHIR")]

    baris_uji = [
        "> python test_sistem.py",
        *ringkas,
        "",
        "> python test_alur_terminal.py",
        *ringkas2,
    ]
    gambar_terminal(baris_uji, GAMBAR / "hasil_pengujian.png",
                    judul="python - pengujian otomatis")
    print("dibuat:", GAMBAR / "hasil_pengujian.png")


if __name__ == "__main__":
    main()
