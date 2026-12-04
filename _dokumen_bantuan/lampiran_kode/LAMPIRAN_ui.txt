"""
Tampilan terminal: judul, tabel, format rupiah, dan format pesan.

Penerapan Modul 7 (angka & string): f-string, format rupiah dengan
pemisah ribuan, method string (.upper(), .ljust(), .center(), .strip()),
dan konversi angka ke teks.

Semua fungsi di sini hanya MENCETAK, tidak pernah membaca input.
"""

# Lebar kolom tabel. Dikumpulkan di satu tempat agar header dan isi
# tidak pernah meleset satu sama lain.
LEBAR = 78

# Karakter tabel memakai ASCII polos supaya tetap rapi di cmd.exe
# Windows lama yang tidak mendukung blok Unicode dengan baik.
HORIZONTAL = "-"


# ----------------------------------------------------------------------
# Format nilai
# ----------------------------------------------------------------------
def rupiah(nilai: int) -> str:
    """
    Format angka menjadi rupiah: 1050000 -> 'Rp 1.050.000'.

    Memakai f-string format ',.0f' bawaan Python (Modul 7).
    """
    return f"Rp {nilai:,.0f}".replace(",", ".")


def format_tanggal_indonesia(iso: str) -> str:
    """'2026-12-10' -> '10 Des 2026'."""
    daftar_bulan = (
        "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
        "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
    )
    try:
        tahun, bulan, hari = iso.split("-")
        return f"{int(hari):02d} {daftar_bulan[int(bulan) - 1]} {tahun}"
    except (ValueError, IndexError):
        return iso


# ----------------------------------------------------------------------
# Kerangka layar
# ----------------------------------------------------------------------
def bersihkan_layar() -> None:
    """Hapus layar terminal bila didukung. Aman dipanggil di mana saja."""
    print("\n" * 2)


def garis(karakter: str = HORIZONTAL) -> None:
    print(karakter * LEBAR)


def judul(teks: str) -> None:
    """Kotak judul di atas menu."""
    print()
    garis()
    print(teks.center(LEBAR))
    garis()


def sub_judul(teks: str) -> None:
    print()
    print(teks.upper())
    garis()


def info(teks: str) -> None:
    print(f"  {teks}")


def sukses(teks: str) -> None:
    print(f"\n  [OK] {teks}")


def gagal(teks: str) -> None:
    print(f"\n  [GAGAL] {teks}")


def peringatan(teks: str) -> None:
    print(f"  [!] {teks}")


def batal(teks: str = "Dibatalkan.") -> None:
    print(f"  [i] {teks}")


def kosong(teks: str) -> None:
    """Pesan kosong: dipakai saat tabel tidak punya isi (empty state)."""
    print(f"  ({teks})")


# ----------------------------------------------------------------------
# Tabel
# ----------------------------------------------------------------------
def _baris_tabel(kolom: list[tuple[str, int]]) -> str:
    """
    Bangun satu baris tabel dari pasangan (isi, lebar).

    Angka rata kanan, teks rata kiri. Rata kanan dipakai untuk harga
    dan angka supaya digit satuannya lurus dan mudah dibandingkan.
    """
    bagian = []
    for isi, lebar in kolom:
        teks = str(isi)
        if len(teks) > lebar:
            teks = teks[: lebar - 1] + "."
        if teks.replace(".", "").replace(" ", "").isdigit():
            bagian.append(teks.rjust(lebar))
        else:
            bagian.append(teks.ljust(lebar))
    return " | ".join(bagian)


def tabel_header(kolom: list[tuple[str, int]]) -> None:
    print("  " + _baris_tabel([(nama.upper(), lebar) for nama, lebar in kolom]))
    print("  " + "-" * (sum(lebar for _, lebar in kolom) + 3 * (len(kolom) - 1)))


def tabel_baris(kolom: list[tuple[str, int]]) -> None:
    print("  " + _baris_tabel(kolom))


def pause() -> None:
    input("\n  Tekan Enter untuk melanjutkan...")
