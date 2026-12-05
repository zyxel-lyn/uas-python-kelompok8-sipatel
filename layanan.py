"""
Lapisan layanan (service) yang dipakai bersama oleh CLI dan aplikasi web.

Tujuan berkas ini: semua aturan bisnis yang sebelumnya tersebar di menus.py
dikumpulkan di satu tempat, sehingga terminal dan peramban tidak pernah
punya aturan berbeda. menus.py memanggil fungsi di sini, web_app.py juga.

Fungsi di sini:
- tidak memanggil input() dan tidak mencetak apa pun,
- mengembalikan dict biasa (bisa langsung dikirim sebagai JSON),
- melempar ValueError dengan pesan Bahasa Indonesia bila aturan dilanggar.

Penerapan Modul 11 (dictionary) dan Modul 14 (exception) terlihat jelas di sini.
"""

from datetime import date, datetime
from hashlib import sha256

from models import Kamar, Reservasi, STATUS_KAMAR


# ----------------------------------------------------------------------
# Format nilai untuk tampilan
# ----------------------------------------------------------------------
def rupiah(nilai: int) -> str:
    """1050000 menjadi 'Rp 1.050.000'."""
    return f"Rp {nilai:,.0f}".replace(",", ".")


BULAN_SINGKAT = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
                 "Jul", "Agu", "Sep", "Okt", "Nov", "Des")


def tanggal_indonesia(iso: str) -> str:
    """'2026-12-20' menjadi '20 Des 2026'."""
    try:
        tahun, bulan, hari = iso.split("-")
        return f"{int(hari):02d} {BULAN_SINGKAT[int(bulan) - 1]} {tahun}"
    except (ValueError, IndexError):
        return iso


def hash_password(teks: str) -> str:
    """Hash SHA-256, sama persis dengan yang dipakai menus.login()."""
    return sha256(teks.encode("utf-8")).hexdigest()


# ----------------------------------------------------------------------
# Autentikasi
# ----------------------------------------------------------------------
def login(repo, username: str, password: str):
    """
    Periksa kredensial. Mengembalikan objek User bila cocok.
    Pesan galat sengaja tidak membedakan salah user atau salah password,
    supaya orang tidak bisa menebak daftar username dari pesan.
    """
    user = repo.cari_user(username or "")
    if user is None or user.password_hash != hash_password(password or ""):
        raise ValueError("Nama pengguna atau kata sandi tidak sesuai.")
    return user


# ----------------------------------------------------------------------
# Kamar
# ----------------------------------------------------------------------
def status_kamar_live(repo, kamar: Kamar) -> dict:
    """
    Status kamar hari ini berdasarkan reservasi, bukan hanya kolom status.

    Aturannya (dipakai CLI dan web):
    - maintenance menang atas segalanya, kamar tidak dijual;
    - ada reservasi 'checkin' berarti terisi;
    - ada reservasi 'dipesan' berarti menunggu kedatangan;
    - selain itu kamar tersedia.
    """
    if kamar.status == "maintenance":
        return {"kunci": "maintenance", "label": "Maintenance", "reservasi": None}

    for reservasi in repo.reservasi_aktif_untuk_kamar(kamar.nomor):
        if reservasi.status == "checkin":
            return {"kunci": "checkin", "label": "Check-in", "reservasi": reservasi}

    for reservasi in repo.reservasi_aktif_untuk_kamar(kamar.nomor):
        if reservasi.status == "dipesan":
            return {"kunci": "dipesan", "label": "Dipesan", "reservasi": reservasi}

    return {"kunci": "tersedia", "label": "Tersedia", "reservasi": None}


def ringkasan_okupansi(repo) -> dict:
    """Hitung okupansi malam ini dari kamar yang sedang diisi tamu."""
    total = len(repo.kamar)
    hitung = {"tersedia": 0, "checkin": 0, "dipesan": 0, "maintenance": 0}
    for kamar in repo.kamar:
        hitung[status_kamar_live(repo, kamar)["kunci"]] += 1

    persen = (hitung["checkin"] / total * 100) if total else 0.0
    teks_persen = f"{persen:.1f}".replace(".", ",")
    return {
        "total": total,
        "tersedia": hitung["tersedia"],
        "terisi": hitung["checkin"],
        "dipesan": hitung["dipesan"],
        "maintenance": hitung["maintenance"],
        "persen": persen,
        "persen_teks": teks_persen,
    }


def tambah_kamar(repo, nomor: str, tipe: str, harga: int, kapasitas: int) -> Kamar:
    if repo.cari_kamar(nomor) is not None:
        raise ValueError(f"Kamar {nomor} sudah terdaftar.")
    if tipe not in ("Standard", "Deluxe", "Suite"):
        raise ValueError("Tipe kamar harus Standard, Deluxe, atau Suite.")
    if harga <= 0:
        raise ValueError("Harga harus lebih besar dari 0.")
    if kapasitas < 1 or kapasitas > 6:
        raise ValueError("Kapasitas harus antara 1 sampai 6 orang.")

    kamar = Kamar(nomor=nomor, tipe=tipe, harga=harga, kapasitas=kapasitas)
    repo.tambah_kamar(kamar)
    return kamar


def ubah_kamar(repo, nomor: str, tipe=None, harga=None, kapasitas=None, status=None) -> Kamar:
    kamar = repo.cari_kamar(nomor)
    if kamar is None:
        raise ValueError(f"Kamar {nomor} tidak ditemukan.")

    if tipe is not None:
        if tipe not in ("Standard", "Deluxe", "Suite"):
            raise ValueError("Tipe kamar harus Standard, Deluxe, atau Suite.")
        kamar.tipe = tipe
    if harga is not None:
        if harga <= 0:
            raise ValueError("Harga harus lebih besar dari 0.")
        kamar.harga = harga
    if kapasitas is not None:
        if kapasitas < 1 or kapasitas > 6:
            raise ValueError("Kapasitas harus antara 1 sampai 6 orang.")
        kamar.kapasitas = kapasitas
    if status is not None:
        if status not in STATUS_KAMAR:
            raise ValueError("Status kamar harus tersedia atau maintenance.")
        if status == "maintenance" and repo.reservasi_aktif_untuk_kamar(nomor):
            raise ValueError(
                "Kamar masih punya reservasi aktif, selesaikan atau batalkan dulu."
            )
        kamar.status = status

    repo.simpan_kamar()
    return kamar


def hapus_kamar(repo, nomor: str) -> None:
    kamar = repo.cari_kamar(nomor)
    if kamar is None:
        raise ValueError(f"Kamar {nomor} tidak ditemukan.")
    aktif = repo.reservasi_aktif_untuk_kamar(nomor)
    if aktif:
        daftar = ", ".join(r.kode for r in aktif)
        raise ValueError(
            f"Kamar {nomor} masih terikat reservasi aktif ({daftar}), tidak bisa dihapus."
        )
    repo.hapus_kamar(nomor)


# ----------------------------------------------------------------------
# Reservasi
# ----------------------------------------------------------------------
def hitung_biaya(harga_per_malam: int, checkin: str, checkout: str) -> dict:
    """Hitung malam dan total biaya dari dua tanggal ISO. Melempar ValueError bila janggal."""
    try:
        masuk = datetime.strptime(checkin, "%Y-%m-%d").date()
        keluar = datetime.strptime(checkout, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("Tanggal harus berformat YYYY-MM-DD.")

    malam = (keluar - masuk).days
    if malam <= 0:
        raise ValueError("Tanggal check-out harus setelah tanggal check-in.")
    if malam > 30:
        raise ValueError("Masa menginap maksimal 30 malam per reservasi.")

    return {"malam": malam, "total": harga_per_malam * malam, "total_teks": rupiah(harga_per_malam * malam)}


def buat_reservasi(repo, nomor_kamar: str, nama_tamu: str, no_hp: str,
                  checkin: str, checkout: str) -> Reservasi:
    kamar = repo.cari_kamar(nomor_kamar)
    if kamar is None:
        raise ValueError(f"Kamar {nomor_kamar} tidak ada dalam daftar.")
    if not kamar.bisa_dipesan():
        raise ValueError(f"Kamar {nomor_kamar} sedang maintenance, tidak dapat dibooking.")
    if not (nama_tamu or "").strip():
        raise ValueError("Nama tamu tidak boleh kosong.")

    biaya = hitung_biaya(kamar.harga, checkin, checkout)

    calon = Reservasi(
        kode=repo.kode_reservasi_berikut(),
        nama_tamu=nama_tamu.strip(),
        no_hp=(no_hp or "").strip(),
        nomor_kamar=kamar.nomor,
        checkin=checkin,
        checkout=checkout,
        harga_per_malam=kamar.harga,
    )
    bentrok = repo.bentrok(calon)
    if bentrok is not None:
        raise ValueError(
            f"Kamar {kamar.nomor} sudah dibooking pada tanggal itu "
            f"(kode {bentrok.kode}: {bentrok.checkin} sampai {bentrok.checkout})."
        )

    repo.tambah_reservasi(calon)
    return calon


def check_in(repo, kode: str) -> Reservasi:
    reservasi = repo.cari_reservasi(kode)
    if reservasi is None:
        raise ValueError(f"Reservasi {kode} tidak ditemukan.")
    if reservasi.status != "dipesan":
        raise ValueError(f"Reservasi {kode} berstatus '{reservasi.status}', tidak bisa check-in.")

    reservasi.ubah_status("checkin")
    repo.simpan_reservasi_ubah()
    return reservasi


def check_out(repo, kode: str) -> dict:
    reservasi = repo.cari_reservasi(kode)
    if reservasi is None:
        raise ValueError(f"Reservasi {kode} tidak ditemukan.")
    if reservasi.status != "checkin":
        raise ValueError(f"Reservasi {kode} berstatus '{reservasi.status}', bukan checkin.")

    reservasi.ubah_status("selesai")
    repo.simpan_reservasi_ubah()
    return invoice_data(repo, reservasi)


def batalkan_reservasi(repo, kode: str, oleh: str) -> Reservasi:
    reservasi = repo.cari_reservasi(kode)
    if reservasi is None:
        raise ValueError(f"Reservasi {kode} tidak ditemukan.")
    if reservasi.status in ("selesai", "dibatalkan"):
        raise ValueError(f"Reservasi {kode} sudah '{reservasi.status}', tidak bisa dibatalkan.")

    reservasi.ubah_status("dibatalkan", oleh=oleh)
    repo.simpan_reservasi_ubah()
    return reservasi


def invoice_data(repo, reservasi: Reservasi) -> dict:
    """Susun data invoice dalam bentuk dict agar CLI dan web memakai angka yang sama."""
    kamar = repo.cari_kamar(reservasi.nomor_kamar)
    tipe = kamar.tipe if kamar else "-"
    return {
        "kode": reservasi.kode,
        "nomor_invoice": reservasi.kode.replace("RSV-", "INV-"),
        "tamu": reservasi.nama_tamu,
        "no_hp": reservasi.no_hp,
        "kamar": reservasi.nomor_kamar,
        "tipe": tipe,
        "checkin": reservasi.checkin,
        "checkout": reservasi.checkout,
        "checkin_teks": tanggal_indonesia(reservasi.checkin),
        "checkout_teks": tanggal_indonesia(reservasi.checkout),
        "malam": reservasi.jumlah_malam,
        "harga_malam": reservasi.harga_per_malam,
        "harga_malam_teks": rupiah(reservasi.harga_per_malam),
        "total": reservasi.total_biaya,
        "total_teks": rupiah(reservasi.total_biaya),
        "status": reservasi.status,
        "selesai_pada": reservasi.selesai_pada,
    }


# ----------------------------------------------------------------------
# Laporan
# ----------------------------------------------------------------------
def pendapatan_per_tipe(repo) -> list[dict]:
    """
    Pendapatan per tipe kamar dari reservasi selesai.

    Fungsi ini menggantikan hitungan lama yang juga memakai reservasi
    'checkin'. Uang baru dianggap masuk setelah tamu check-out, jadi
    reservasi yang masih berjalan tidak dihitung.
    """
    tipe_urut = ["Standard", "Deluxe", "Suite"]
    rekap = {
        tipe: {"tipe": tipe, "unit": 0, "tersedia": 0, "maintenance": 0,
               "harga": 0, "malam": 0, "pendapatan": 0}
        for tipe in tipe_urut
    }

    for kamar in repo.kamar:
        if kamar.tipe not in rekap:
            continue
        rekap[kamar.tipe]["unit"] += 1
        rekap[kamar.tipe]["harga"] = kamar.harga
        if kamar.status == "tersedia":
            rekap[kamar.tipe]["tersedia"] += 1
        else:
            rekap[kamar.tipe]["maintenance"] += 1

    for reservasi in repo.reservasi:
        if reservasi.status != "selesai":
            continue
        kamar = repo.cari_kamar(reservasi.nomor_kamar)
        if kamar is None or kamar.tipe not in rekap:
            continue
        rekap[kamar.tipe]["malam"] += reservasi.jumlah_malam
        rekap[kamar.tipe]["pendapatan"] += reservasi.total_biaya

    hasil = [rekap[tipe] for tipe in tipe_urut if rekap[tipe]["unit"] > 0]
    for baris in hasil:
        baris["pendapatan_teks"] = rupiah(baris["pendapatan"])
        baris["harga_teks"] = rupiah(baris["harga"])
    return hasil


def pendapatan_per_bulan(repo) -> list[dict]:
    """Rekap pendapatan bulanan dari reservasi selesai."""
    rekap: dict[str, dict] = {}
    for reservasi in repo.reservasi:
        if reservasi.status != "selesai":
            continue
        bulan = reservasi.checkin[:7]
        if bulan not in rekap:
            rekap[bulan] = {"bulan": bulan, "jumlah": 0, "total": 0}
        rekap[bulan]["jumlah"] += 1
        rekap[bulan]["total"] += reservasi.total_biaya

    hasil = [rekap[b] for b in sorted(rekap)]
    for baris in hasil:
        baris["total_teks"] = rupiah(baris["total"])
    return hasil


def total_pendapatan(repo) -> int:
    return sum(r.total_biaya for r in repo.reservasi if r.status == "selesai")


# ----------------------------------------------------------------------
# Serialisasi untuk antarmuka
# ----------------------------------------------------------------------
def kamar_ke_dict(repo, kamar: Kamar) -> dict:
    live = status_kamar_live(repo, kamar)
    reservasi = live["reservasi"]
    return {
        "nomor": kamar.nomor,
        "tipe": kamar.tipe,
        "harga": kamar.harga,
        "harga_teks": rupiah(kamar.harga),
        "kapasitas": kamar.kapasitas,
        "status": kamar.status,
        "status_live": live["kunci"],
        "status_label": live["label"],
        "tamu": reservasi.nama_tamu if reservasi else "",
        "kode_reservasi": reservasi.kode if reservasi else "",
        "checkout": reservasi.checkout if reservasi else "",
    }


def reservasi_ke_dict(repo, reservasi: Reservasi) -> dict:
    kamar = repo.cari_kamar(reservasi.nomor_kamar)
    return {
        "kode": reservasi.kode,
        "tamu": reservasi.nama_tamu,
        "no_hp": reservasi.no_hp,
        "kamar": reservasi.nomor_kamar,
        "tipe": kamar.tipe if kamar else "-",
        "checkin": reservasi.checkin,
        "checkout": reservasi.checkout,
        "checkin_teks": tanggal_indonesia(reservasi.checkin),
        "checkout_teks": tanggal_indonesia(reservasi.checkout),
        "malam": reservasi.jumlah_malam,
        "status": reservasi.status,
        "total": reservasi.total_biaya,
        "total_teks": rupiah(reservasi.total_biaya),
    }


def bisa_hapus(repo, nomor: str) -> bool:
    """True bila kamar tidak sedang terikat reservasi aktif."""
    return len(repo.reservasi_aktif_untuk_kamar(nomor)) == 0


# ----------------------------------------------------------------------
# Akun staf
# ----------------------------------------------------------------------
def buat_akun(repo, username: str, nama: str, peran: str, sandi: str):
    """
    Buat akun staf baru. Hanya Admin yang memanggil fungsi ini, pemeriksaan
    peran dilakukan lapisan pemanggil.
    """
    bersih = (username or "").strip().lower()
    if not bersih:
        raise ValueError("Username tidak boleh kosong.")
    if not bersih.isalnum():
        raise ValueError("Username hanya boleh huruf dan angka, tanpa spasi.")
    if repo.cari_user(bersih) is not None:
        raise ValueError(f"Username '{bersih}' sudah dipakai.")
    if not (nama or "").strip():
        raise ValueError("Nama staf tidak boleh kosong.")
    if peran not in ("admin", "resepsionis"):
        raise ValueError("Peran harus admin atau resepsionis.")
    if len(sandi or "") < 6:
        raise ValueError("Sandi minimal 6 karakter.")
    if (sandi or "").isdigit():
        raise ValueError("Sandi tidak boleh hanya berisi angka.")

    from models import User

    akun = User(bersih, hash_password(sandi), nama.strip(), peran)
    repo.tambah_user(akun)
    return akun


def ganti_sandi(repo, username: str, sandi_lama: str, sandi_baru: str) -> None:
    """
    Ganti sandi sendiri. Sandi lama wajib benar walau pemanggil sudah login,
    supaya orang yang meninggalkan perangkat terbuka tidak bisa menukar sandi.
    """
    user = repo.cari_user(username)
    if user is None:
        raise ValueError("Akun tidak ditemukan.")
    if user.password_hash != hash_password(sandi_lama or ""):
        raise ValueError("Sandi lama tidak sesuai.")
    if len(sandi_baru or "") < 6:
        raise ValueError("Sandi baru minimal 6 karakter.")
    if (sandi_baru or "").isdigit():
        raise ValueError("Sandi baru tidak boleh hanya berisi angka.")
    if sandi_baru == sandi_lama:
        raise ValueError("Sandi baru harus berbeda dari sandi lama.")

    user.password_hash = hash_password(sandi_baru)
    repo.simpan_users()


def daftar_akun(repo) -> list[dict]:
    """Daftar akun staf untuk ditampilkan di halaman Akun Staf."""
    return [
        {
            "username": u.username,
            "nama": u.nama,
            "peran": u.role,
            "peran_label": u.nama_role(),
            "inisial": "".join(bagian[0].upper() for bagian in u.nama.split()[:2]),
        }
        for u in repo.users
    ]
