"""
Entry point Sistem Manajemen Hotel.

Alur: muat data -> login -> menu sesuai role -> logout -> kembali ke login.

Penerapan Modul 6 (pengulangan while) untuk sesi aplikasi,
Modul 14 (try/except) untuk jaring pengaman terakhir,
Modul 13 (class) lewat objek Repository yang memegang seluruh data.

Cara menjalankan:
    python main.py
"""

import sys

import menus
import ui
from repository import Repository


def jalankan() -> None:
    repo = Repository()
    repo.muat()

    while True:
        user = menus.login(repo)
        if user is None:
            break

        menus.jalan_menu(repo, user)

        ui.bersihkan_layar()
        print("\n  Anda telah logout.")
        try:
            lanjut = input("  Login sebagai staf lain? (y/n): ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            lanjut = "n"
        if lanjut != "y":
            break

    print("\n  Terima kasih. Sampai jumpa.\n")


def main() -> int:
    """
    Pembungkus dengan penanganan error tingkat atas.

    Semua exception yang lolos dari menu akan tetap dicetak sebagai pesan
    rapi, bukan traceback panjang, supaya demo di kelas tidak jatuh.
    """
    try:
        jalankan()
    except KeyboardInterrupt:
        print("\n\n  Program dihentikan (Ctrl+C).")
        return 130
    except Exception as error:  # jaring pengaman terakhir
        print(f"\n  [ERROR] Terjadi kesalahan tak terduga: {error}")
        print("  Data terakhir yang tersimpan tetap aman di folder data/.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
