"""
Seluruh menu yang dijalankan pengguna setelah login.

Penerapan Modul 5 (kondisi): percabangan role Admin/Resepsionis,
        if/elif/else di setiap validasi dan pengecekan status.
Penerapan Modul 6 (pengulangan): while untuk menu dan form,
        for untuk mencetak tabel dan menelusuri daftar.
Penerapan Modul 14 (exception): setiap input_USER dibungkus try/except
        ValueError, sehingga salah ketik tidak mematikan program.

Catatan desain: menu tidak menyentuh JSON langsung. Semua akses data
lewat repository, semua cetakan lewat ui, semua validasi lewat validasi.
"""

from datetime import date

import laporan
import layanan
import ui
import validasi
from config import MAKS_LOGIN_GAGAL
from models import Kamar, Reservasi, User, STATUS_KAMAR
from repository import Repository
from hashlib import sha256


# ----------------------------------------------------------------------
# Pembantu input
# ----------------------------------------------------------------------
def minta_input(label: str) -> str:
    """
    Bungkus input() supaya Ctrl+C dan Ctrl+D tidak mematikan program
    dengan traceback yang membingungkan di depan dosen.
    """
    try:
        return input(f"  {label}: ")
    except KeyboardInterrupt:
        print()
        raise validasi.BatalInput("Dibatalkan dengan Ctrl+C.")
    except EOFError:
        print()
        raise validasi.BatalInput("Input berakhir.")


def minta(label: str) -> str:
    """
    Baca satu nilai dengan dukungan 'b' untuk batal.

    Mengembalikan teks mentah (belum divalidasi). Kata 'b' atau 'batal'
    melempar BatalInput agar form bisa berhenti tanpa error.
    """
    teks = minta_input(label + " (ketik b untuk batal)")
    if teks.strip().lower() in ("b", "batal"):
        raise validasi.BatalInput("Form dibatalkan.")
    return teks


def minta_menu(prompt: str = "Pilihan") -> str:
    """
    Baca nomor menu. Ctrl+C saat di menu utama berarti keluar,
    sama seperti memilih 0, bukan menghentikan program.
    """
    try:
        return input(f"  {prompt}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "0"


# ----------------------------------------------------------------------
# Header sesi
# ----------------------------------------------------------------------
def banner_login() -> None:
    ui.bersihkan_layar()
    print()
    print("  " + "=" * 74)
    print("  SISTEM MANAJEMEN HOTEL".center(78))
    print("  Kelompok 8 - Praktikum Pemrograman 2 - Universitas Syiah Kuala".center(78))
    print("  " + "=" * 74)


def header_menu(user: User) -> None:
    ui.bersihkan_layar()
    print()
    print("  " + "=" * 74)
    print(f"  MENU {user.nama_role().upper()}".ljust(60) + f"| {user.nama}")
    print("  " + "=" * 74)


# ----------------------------------------------------------------------
# Autentikasi
# ----------------------------------------------------------------------
def hash_password(teks: str) -> str:
    """Hash SHA-256. Password tidak pernah disimpan sebagai teks biasa."""
    return sha256(teks.encode("utf-8")).hexdigest()


def login(repo: Repository) -> User | None:
    """
    Proses login dengan batas percobaan.

    Mengembalikan objek User bila berhasil, None bila percobaan habis.
    """
    banner_login()
    gagal = 0

    while gagal < MAKS_LOGIN_GAGAL:
        sisa = MAKS_LOGIN_GAGAL - gagal
        print(f"\n  Login staf hotel (sisa percobaan: {sisa})")
        try:
            username = minta_input("Username ").strip()
            password = minta_input("Password ")
        except validasi.BatalInput:
            print("  Login dibatalkan.")
            return None

        try:
            # Aturan login dipakai bersama dengan aplikasi web (layanan.py),
            # supaya pesan dan perilakunya tidak pernah berbeda.
            user = layanan.login(repo, username, password.strip())
        except ValueError as pesan:
            gagal += 1
            ui.gagal(str(pesan))
            continue

        ui.sukses(f"Selamat datang, {user.nama} ({user.nama_role()}).")
        ui.pause()
        return user

    ui.gagal("Terlalu banyak percobaan gagal. Sesi ditutup.")
    return None


# ----------------------------------------------------------------------
# Tabel pendukung
# ----------------------------------------------------------------------
KOLOM_KAMAR = [
    ("No", 3), ("Nomor", 7), ("Tipe", 10), ("Harga/Malam", 14),
    ("Kapasitas", 10), ("Status", 12),
]


def cetak_tabel_kamar(daftar_kamar: list[Kamar]) -> None:
    if not daftar_kamar:
        ui.kosong("Belum ada kamar yang cocok dengan kriteria ini.")
        return
    ui.tabel_header(KOLOM_KAMAR)
    for index, kamar in enumerate(daftar_kamar, start=1):  # Modul 6: enumerate
        ui.tabel_baris(
            [
                (str(index), 3),
                (kamar.nomor, 7),
                (kamar.tipe, 10),
                (ui.rupiah(kamar.harga), 14),
                (f"{kamar.kapasitas} org", 10),
                (kamar.status, 12),
            ]
        )


KOLOM_RESERVASI = [
    ("Kode", 10), ("Tamu", 18), ("Kamar", 7), ("Check-in", 12),
    ("Check-out", 12), ("Status", 11), ("Total", 14),
]


def cetak_tabel_reservasi(daftar_reservasi: list[Reservasi]) -> None:
    if not daftar_reservasi:
        ui.kosong("Belum ada reservasi pada filter ini.")
        return
    ui.tabel_header(KOLOM_RESERVASI)
    for reservasi in daftar_reservasi:
        ui.tabel_baris(
            [
                (reservasi.kode, 10),
                (reservasi.nama_tamu, 18),
                (reservasi.nomor_kamar, 7),
                (ui.format_tanggal_indonesia(reservasi.checkin), 12),
                (ui.format_tanggal_indonesia(reservasi.checkout), 12),
                (reservasi.status, 11),
                (ui.rupiah(reservasi.total_biaya), 14),
            ]
        )


# ----------------------------------------------------------------------
# Fitur bersama: lihat kamar & ketersediaan
# ----------------------------------------------------------------------
def lihat_daftar_kamar(repo: Repository) -> None:
    ui.sub_judul("Daftar Seluruh Kamar")
    cetak_tabel_kamar(repo.urut_kamar())


def cek_ketersediaan(repo: Repository) -> None:
    """
    Tampilkan kamar yang benar-benar bebas pada rentang tanggal tertentu,
    bukan hanya yang status statiknya 'tersedia'.
    """
    ui.sub_judul("Cek Ketersediaan Kamar")
    try:
        teks_masuk = minta("Tanggal check-in (YYYY-MM-DD)")
        teks_keluar = minta("Tanggal check-out (YYYY-MM-DD)")
        masuk, keluar = validasi.rentang_tanggal(teks_masuk, teks_keluar)
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    calon = Reservasi(
        kode="", nama_tamu="cek", no_hp="-", nomor_kamar="",
        checkin=masuk.isoformat(), checkout=keluar.isoformat(),
    )

    bebas: list[Kamar] = []
    for kamar in repo.urut_kamar():
        if not kamar.bisa_dipesan():
            continue
        calon.nomor_kamar = kamar.nomor
        if repo.bentrok(calon) is None:
            bebas.append(kamar)

    print(f"\n  Rentang: {ui.format_tanggal_indonesia(masuk.isoformat())} "
          f"sampai {ui.format_tanggal_indonesia(keluar.isoformat())} "
          f"({(keluar - masuk).days} malam)")
    cetak_tabel_kamar(bebas)
    ui.info(f"Tersedia {len(bebas)} dari {len(repo.kamar)} kamar.")


# ----------------------------------------------------------------------
# Fitur Admin: kelola kamar
# ----------------------------------------------------------------------
def tambah_kamar(repo: Repository) -> None:
    ui.sub_judul("Tambah Kamar Baru")
    try:
        nomor = validasi.nomor_kamar(minta("Nomor kamar (contoh 105)"))
        if repo.cari_kamar(nomor) is not None:
            ui.gagal(f"Kamar {nomor} sudah terdaftar.")
            return

        tipe = validasi.tipe_kamar(minta("Tipe (Standard/Deluxe/Suite)"))
        harga = validasi.teks_angka_bulat(minta("Harga per malam (contoh 350000)"), "Harga")
        kapasitas = validasi.kapasitas(minta("Kapasitas (1-6 orang)"))
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    kamar_baru = Kamar(nomor=nomor, tipe=tipe, harga=harga, kapasitas=kapasitas)
    repo.tambah_kamar(kamar_baru)
    ui.sukses(f"Kamar {nomor} ({tipe}, {ui.rupiah(harga)}/malam) berhasil ditambahkan.")


def ubah_kamar(repo: Repository) -> None:
    ui.sub_judul("Ubah Data Kamar")
    try:
        nomor = validasi.nomor_kamar(minta("Nomor kamar yang diubah"))
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    kamar = repo.cari_kamar(nomor)
    if kamar is None:
        ui.gagal(f"Kamar {nomor} tidak ditemukan.")
        return

    print(f"  Data sekarang: {kamar.tipe}, {ui.rupiah(kamar.harga)}, "
          f"kapasitas {kamar.kapasitas}, status {kamar.status}")
    ui.info("Kosongkan isian (langsung Enter) untuk mempertahankan nilai lama.")

    try:
        teks_tipe = minta_input("Tipe baru").strip()
        if teks_tipe:
            kamar.tipe = validasi.tipe_kamar(teks_tipe)

        teks_harga = minta_input("Harga baru").strip()
        if teks_harga:
            kamar.harga = validasi.teks_angka_bulat(teks_harga, "Harga")

        teks_kapasitas = minta_input("Kapasitas baru").strip()
        if teks_kapasitas:
            kamar.kapasitas = validasi.kapasitas(teks_kapasitas)

        teks_status = minta_input("Status baru (tersedia/maintenance)").strip()
        if teks_status:
            kamar.status = validasi.pilihan_menu(teks_status, list(STATUS_KAMAR))
            if kamar.status == "maintenance" and repo.reservasi_aktif_untuk_kamar(nomor):
                raise ValueError(
                    "Kamar masih punya reservasi aktif. Selesaikan atau batalkan dulu."
                )
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        # Muat ulang dari disk supaya perubahan setengah jadi tidak tersimpan.
        repo.muat()
        ui.gagal(str(pesan))
        return

    repo.simpan_kamar()
    ui.sukses(f"Data kamar {nomor} berhasil diperbarui.")


def hapus_kamar(repo: Repository) -> None:
    ui.sub_judul("Hapus Kamar")
    try:
        nomor = validasi.nomor_kamar(minta("Nomor kamar yang dihapus"))
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    kamar = repo.cari_kamar(nomor)
    if kamar is None:
        ui.gagal(f"Kamar {nomor} tidak ditemukan.")
        return

    aktif = repo.reservasi_aktif_untuk_kamar(nomor)
    if aktif:
        kode = ", ".join(r.kode for r in aktif)
        ui.gagal(
            f"Kamar {nomor} tidak bisa dihapus, masih terikat reservasi aktif ({kode})."
        )
        return

    print(f"  Kamar {nomor} - {kamar.tipe} - {ui.rupiah(kamar.harga)}/malam")
    konfirmasi = minta_input("Ketik HAPUS untuk konfirmasi").strip().upper()
    if konfirmasi != "HAPUS":
        ui.batal("Penghapusan dibatalkan.")
        return

    repo.hapus_kamar(nomor)
    ui.sukses(f"Kamar {nomor} telah dihapus dari sistem.")


def ubah_status_kamar(repo: Repository) -> None:
    ui.sub_judul("Ubah Status Kamar (Maintenance)")
    try:
        nomor = validasi.nomor_kamar(minta("Nomor kamar"))
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    kamar = repo.cari_kamar(nomor)
    if kamar is None:
        ui.gagal(f"Kamar {nomor} tidak ditemukan.")
        return

    status_baru = "maintenance" if kamar.status == "tersedia" else "tersedia"
    if status_baru == "maintenance" and repo.reservasi_aktif_untuk_kamar(nomor):
        ui.gagal("Kamar masih punya reservasi aktif, tidak bisa dijadikan maintenance.")
        return

    kamar.status = status_baru
    repo.simpan_kamar()
    ui.sukses(f"Status kamar {nomor} diubah menjadi '{status_baru}'.")


# ----------------------------------------------------------------------
# Fitur Admin: kelola akun staf
# ----------------------------------------------------------------------
def tambah_akun_staf(repo: Repository) -> None:
    ui.sub_judul("Tambah Akun Staf")
    try:
        username = validasi.wajib_isi(minta("Username baru"), "Username").lower()
        if repo.cari_user(username) is not None:
            ui.gagal(f"Username '{username}' sudah dipakai.")
            return
        nama = validasi.wajib_isi(minta("Nama lengkap"), "Nama")
        role = validasi.pilihan_menu(minta("Role (admin/resepsionis)").strip().lower(),
                                     ["admin", "resepsionis"])
        password = validasi.password_kuat(minta_input("Password (min 6 karakter)").strip())
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    akun = layanan.buat_akun(repo, username, nama, role, password)
    ui.sukses(f"Akun '{akun.username}' ({akun.nama_role()}) berhasil dibuat.")


def lihat_akun_staf(repo: Repository) -> None:
    ui.sub_judul("Daftar Akun Staf")
    kolom = [("No", 3), ("Username", 16), ("Nama", 26), ("Role", 14)]
    ui.tabel_header(kolom)
    for index, user in enumerate(repo.users, start=1):
        ui.tabel_baris(
            [(str(index), 3), (user.username, 16), (user.nama, 26), (user.nama_role(), 14)]
        )
    print()
    ui.info("Password disimpan sebagai hash SHA-256, tidak bisa dibaca dari file data.")


# ----------------------------------------------------------------------
# Fitur Resepsionis: reservasi
# ----------------------------------------------------------------------
def buat_reservasi(repo: Repository) -> None:
    ui.sub_judul("Buat Reservasi Baru")

    print("  Langkah 1: pilih kamar")
    try:
        nomor = validasi.nomor_kamar(minta("Nomor kamar"))
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    kamar = repo.cari_kamar(nomor)
    if kamar is None:
        ui.gagal(f"Kamar {nomor} tidak ada dalam daftar.")
        return
    if not kamar.bisa_dipesan():
        ui.gagal(f"Kamar {nomor} sedang maintenance, tidak dapat dibooking.")
        return

    print(f"  Kamar {kamar.nomor} - {kamar.tipe} - "
          f"{ui.rupiah(kamar.harga)}/malam - kapasitas {kamar.kapasitas} orang")

    try:
        print("\n  Langkah 2: data tamu")
        nama = validasi.wajib_isi(minta("Nama tamu"), "Nama tamu")
        hp = validasi.no_hp(minta("Nomor HP"))
        teks_masuk = minta("Tanggal check-in (YYYY-MM-DD)")
        teks_keluar = minta("Tanggal check-out (YYYY-MM-DD)")
        masuk, keluar = validasi.rentang_tanggal(teks_masuk, teks_keluar)
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    calon = Reservasi(
        kode=repo.kode_reservasi_berikut(),
        nama_tamu=nama,
        no_hp=hp,
        nomor_kamar=kamar.nomor,
        checkin=masuk.isoformat(),
        checkout=keluar.isoformat(),
        harga_per_malam=kamar.harga,
    )

    bentrok = repo.bentrok(calon)
    if bentrok is not None:
        ui.gagal(
            f"Kamar {kamar.nomor} sudah dibooking pada tanggal itu "
            f"(kode {bentrok.kode}: {bentrok.checkin} sampai {bentrok.checkout})."
        )
        return

    print("\n  Ringkasan reservasi")
    print(f"    Kode          : {calon.kode}")
    print(f"    Tamu          : {nama} ({hp})")
    print(f"    Kamar         : {kamar.nomor} {kamar.tipe}")
    print(f"    Check-in      : {ui.format_tanggal_indonesia(calon.checkin)}")
    print(f"    Check-out     : {ui.format_tanggal_indonesia(calon.checkout)}")
    print(f"    Jumlah malam  : {calon.jumlah_malam}")
    print(f"    Total biaya   : {ui.rupiah(calon.total_biaya)}")

    konfirmasi = minta_input("Simpan reservasi? (y/n)").strip().lower()
    if konfirmasi != "y":
        ui.batal("Reservasi tidak disimpan.")
        return

    repo.tambah_reservasi(calon)
    ui.sukses(f"Reservasi {calon.kode} berhasil dibuat.")


def check_in(repo: Repository) -> None:
    ui.sub_judul("Check-in Tamu")
    try:
        kode = validasi.wajib_isi(minta("Kode reservasi (contoh RSV-0003)"), "Kode").upper()
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    reservasi = repo.cari_reservasi(kode)
    if reservasi is None:
        ui.gagal(f"Reservasi {kode} tidak ditemukan.")
        return
    if reservasi.status != "dipesan":
        ui.gagal(f"Reservasi {kode} berstatus '{reservasi.status}', tidak bisa check-in.")
        return

    hari_ini = date.today()
    if reservasi.tanggal_checkin > hari_ini:
        ui.peringatan(
            f"Jadwal check-in baru {ui.format_tanggal_indonesia(reservasi.checkin)}. "
            "Check-in lebih awal tetap diproses."
        )

    print(f"  Tamu  : {reservasi.nama_tamu}")
    print(f"  Kamar : {reservasi.nomor_kamar}")
    if minta_input("Konfirmasi check-in? (y/n)").strip().lower() != "y":
        ui.batal("Check-in dibatalkan.")
        return

    reservasi.ubah_status("checkin")
    repo.simpan_reservasi_ubah()
    ui.sukses(f"Check-in {kode} berhasil. Selamat menginap, {reservasi.nama_tamu}.")


def check_out(repo: Repository) -> None:
    ui.sub_judul("Check-out Tamu")
    try:
        kode = validasi.wajib_isi(minta("Kode reservasi"), "Kode").upper()
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    reservasi = repo.cari_reservasi(kode)
    if reservasi is None:
        ui.gagal(f"Reservasi {kode} tidak ditemukan.")
        return
    if reservasi.status != "checkin":
        ui.gagal(f"Reservasi {kode} berstatus '{reservasi.status}', bukan 'checkin'.")
        return

    kamar = repo.cari_kamar(reservasi.nomor_kamar)
    tipe_kamar = kamar.tipe if kamar else "-"

    ui.judul("INVOICE CHECK-OUT")
    print(f"  Kode reservasi : {reservasi.kode}")
    print(f"  Nama tamu      : {reservasi.nama_tamu}")
    print(f"  No. HP         : {reservasi.no_hp}")
    print(f"  Kamar          : {reservasi.nomor_kamar} ({tipe_kamar})")
    ui.garis()
    print(f"  Check-in       : {ui.format_tanggal_indonesia(reservasi.checkin)}")
    print(f"  Check-out      : {ui.format_tanggal_indonesia(reservasi.checkout)}")
    print(f"  Jumlah malam   : {reservasi.jumlah_malam}")
    print(f"  Harga/malam    : {ui.rupiah(reservasi.harga_per_malam)}")
    ui.garis()
    print(f"  TOTAL BIAYA    : {ui.rupiah(reservasi.total_biaya)}")
    ui.garis()

    if minta_input("Proses check-out? (y/n)").strip().lower() != "y":
        ui.batal("Check-out dibatalkan.")
        return

    # Perubahan status yang sama dipakai aplikasi web lewat layanan.check_out,
    # sehingga urutan penyimpanan tidak berbeda di kedua antarmuka.
    info_invoice = layanan.check_out(repo, reservasi.kode)
    ui.sukses(f"Check-out {kode} selesai. Kamar {reservasi.nomor_kamar} kembali tersedia.")
    ui.info(f"Total tagihan tercatat: {info_invoice['total_teks']}")


def batalkan_reservasi(repo: Repository, user: User) -> None:
    ui.sub_judul("Batalkan Reservasi")
    try:
        kode = validasi.wajib_isi(minta("Kode reservasi yang dibatalkan"), "Kode").upper()
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    reservasi = repo.cari_reservasi(kode)
    if reservasi is None:
        ui.gagal(f"Reservasi {kode} tidak ditemukan.")
        return
    if reservasi.status in ("selesai", "dibatalkan"):
        ui.gagal(f"Reservasi {kode} sudah '{reservasi.status}', tidak bisa dibatalkan.")
        return

    print(f"  {reservasi.kode} - {reservasi.nama_tamu} - kamar {reservasi.nomor_kamar} "
          f"- status {reservasi.status}")
    if minta_input("Yakin membatalkan? (y/n)").strip().lower() != "y":
        ui.batal("Pembatalan diurungkan.")
        return

    reservasi.ubah_status("dibatalkan", oleh=user.username)
    repo.simpan_reservasi_ubah()
    ui.sukses(f"Reservasi {kode} dibatalkan. Kamar {reservasi.nomor_kamar} bebas kembali.")


def lihat_riwayat(repo: Repository) -> None:
    ui.sub_judul("Riwayat Reservasi")
    try:
        pilihan = minta_input("Filter (1=Semua, 2=Hanya selesai) [1]").strip() or "1"
    except validasi.BatalInput:
        pilihan = "1"

    if pilihan == "2":
        daftar = repo.riwayat(hanya_selesai=True)
        print("  Menampilkan reservasi yang sudah selesai.")
    else:
        daftar = repo.riwayat()

    cetak_tabel_reservasi(daftar)
    ui.info(f"Total {len(daftar)} reservasi ditampilkan, urut dari check-in terbaru.")


def cari_reservasi_tamu(repo: Repository) -> None:
    ui.sub_judul("Cari Reservasi")
    try:
        kata = validasi.wajib_isi(minta("Kata kunci (nama tamu atau kode)"), "Kata kunci")
    except validasi.BatalInput as pesan:
        ui.batal(str(pesan))
        return
    except ValueError as pesan:
        ui.gagal(str(pesan))
        return

    kata_kecil = kata.lower()
    hasil = [
        r for r in repo.reservasi
        if kata_kecil in r.nama_tamu.lower() or kata_kecil in r.kode.lower()
    ]
    cetak_tabel_reservasi(hasil)
    ui.info(f"{len(hasil)} hasil ditemukan.")


def cari_kamar_menu(repo: Repository) -> None:
    ui.sub_judul("Cari Kamar")
    try:
        tipe = minta_input("Tipe (kosongkan untuk semua)").strip()
        teks_maks = minta_input("Harga maksimum (kosongkan untuk semua)").strip()
    except validasi.BatalInput:
        ui.batal()
        return

    hasil = repo.urut_kamar()
    if tipe:
        try:
            tipe_baku = validasi.tipe_kamar(tipe)
        except ValueError as pesan:
            ui.gagal(str(pesan))
            return
        hasil = [k for k in hasil if k.tipe == tipe_baku]

    if teks_maks:
        try:
            batas = validasi.teks_angka_bulat(teks_maks, "Harga maksimum")
        except ValueError as pesan:
            ui.gagal(str(pesan))
            return
        hasil = [k for k in hasil if k.harga <= batas]

    cetak_tabel_kamar(hasil)
    ui.info(f"{len(hasil)} kamar cocok dengan pencarian.")


# ----------------------------------------------------------------------
# Menu utama
# ----------------------------------------------------------------------
MENU_ADMIN = [
    ("1", "Lihat semua kamar", lihat_daftar_kamar),
    ("2", "Tambah kamar", tambah_kamar),
    ("3", "Ubah data kamar", ubah_kamar),
    ("4", "Hapus kamar", hapus_kamar),
    ("5", "Ubah status kamar (maintenance)", ubah_status_kamar),
    ("6", "Cek ketersediaan kamar", cek_ketersediaan),
    ("7", "Riwayat semua reservasi", lihat_riwayat),
    ("8", "Rekap pendapatan per bulan", laporan.tampil_pendapatan),
    ("9", "Okupansi hotel", laporan.tampil_okupansi),
    ("10", "Statistik per tipe kamar", laporan.tampil_statistik_kamar),
    ("11", "Kelola akun staf", None),
    ("0", "Logout", None),
]

MENU_RESEPSIONIS = [
    ("1", "Cek ketersediaan kamar", cek_ketersediaan),
    ("2", "Buat reservasi baru", buat_reservasi),
    ("3", "Check-in tamu", check_in),
    ("4", "Check-out tamu (invoice)", check_out),
    ("5", "Batalkan reservasi", None),
    ("6", "Riwayat reservasi", lihat_riwayat),
    ("7", "Cari reservasi (nama/kode)", cari_reservasi_tamu),
    ("8", "Cari kamar (tipe/harga)", cari_kamar_menu),
    ("9", "Lihat daftar kamar", lihat_daftar_kamar),
    ("0", "Logout", None),
]


def menu_kelola_staf(repo: Repository) -> None:
    while True:
        ui.sub_judul("Kelola Akun Staf")
        print("  1. Lihat semua akun")
        print("  2. Tambah akun")
        print("  0. Kembali")
        pilihan = minta_menu()
        if pilihan == "1":
            lihat_akun_staf(repo)
            ui.pause()
        elif pilihan == "2":
            tambah_akun_staf(repo)
            ui.pause()
        elif pilihan == "0":
            return
        else:
            ui.gagal("Nomor menu tidak ada di daftar.")


def pilih_aksi(repo: Repository, user: User, kode: str):
    """Petakan nomor menu ke fungsi yang sesuai dengan role."""
    if user.role == "admin":
        if kode == "11":
            return lambda: menu_kelola_staf(repo)
        if kode == "5":
            return lambda: batalkan_reservasi(repo, user)
    if user.role == "resepsionis" and kode == "5":
        return lambda: batalkan_reservasi(repo, user)
    return None


def jalan_menu(repo: Repository, user: User) -> None:
    """Loop menu utama. Dibatasi role, sesuai Modul 5."""
    if user.role == "admin":
        daftar_menu = MENU_ADMIN
    else:
        daftar_menu = MENU_RESEPSIONIS

    valid_kode = [kode for kode, _, _ in daftar_menu]

    while True:
        header_menu(user)
        if user.role == "admin":
            laporan.tampil_ringkasan(repo)
            print()
        print("  MENU:")
        for kode, label, _fungsi in daftar_menu:  # Modul 6: loop daftar menu
            print(f"    {kode:>2}. {label}")
        ui.garis()

        try:
            kode = minta_menu()
        except validasi.BatalInput:
            kode = ""

        if kode == "0":
            print(f"\n  Sampai jumpa, {user.nama}.")
            return

        if kode not in valid_kode:
            ui.gagal("Nomor menu tidak ada di daftar. Coba lagi.")
            ui.pause()
            continue

        try:
            fungsi = dict((k, f) for k, _, f in daftar_menu if f is not None).get(kode)
            if fungsi is None:
                aksi = pilih_aksi(repo, user, kode)
                if aksi is None:
                    ui.gagal("Menu ini belum tersedia.")
                    ui.pause()
                    continue
                aksi()
                ui.pause()
            else:
                fungsi(repo)
        except validasi.BatalInput as pesan:
            ui.batal(str(pesan))
            ui.pause()
        except ValueError as pesan:
            ui.gagal(str(pesan))
            ui.pause()
        except (OSError, IOError) as pesan:
            # Penanganan error file: disk penuh, izin ditolak, dsb.
            ui.gagal(f"Gagal mengakses penyimpanan: {pesan}")
            ui.pause()
        # Jeda Enter hanya ditempel pada jalur sukses, supaya hasil
        # langsung terbaca tanpa harus menekan tombol dua kali.
        if fungsi is not None:
            ui.pause()


