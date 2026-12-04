"""
Laporan dan analisis data (menu Admin).

Penerapan Modul 4 (operator): modulus, pembagian, persentase okupansi.
Penerapan Modul 8 (list): filter, list comprehension, agregasi dengan loop.
Penerapan Modul 11 (dict): pengelompokan data ke dictionary counter.
Penerapan Modul 10 (set): mengumpulkan kamar unik yang pernah terpakai,
        sekaligus menghapus duplikat. Set dipakai karena memang butuh
        kumpulan unik, bukan supaya "ada set di kode".
"""

from collections import Counter

import ui


# ----------------------------------------------------------------------
# Pendapatan
# ----------------------------------------------------------------------
def pendapatan_per_bulan(repo) -> dict[str, int]:
    """
    Total pendapatan dari reservasi berstatus 'selesai',
    dikelompokkan per bulan check-in (format kunci: '2026-12').

    Hanya reservasi selesai yang dihitung: reservasi batal dan yang
    masih berjalan belum boleh dianggap uang masuk.
    """
    rekap: dict[str, int] = {}
    for reservasi in repo.reservasi:
        if reservasi.status != "selesai":
            continue
        bulan = reservasi.checkin[:7]
        rekap[bulan] = rekap.get(bulan, 0) + reservasi.total_biaya
    return rekap


def tampil_pendapatan(repo) -> None:
    ui.sub_judul("Rekap Pendapatan per Bulan")
    rekap = pendapatan_per_bulan(repo)

    if not rekap:
        ui.kosong("Belum ada reservasi yang selesai. Pendapatan akan muncul setelah check-out.")
        return

    kolom = [("Bulan (YYYY-MM)", 16), ("Jumlah Reservasi", 17), ("Total Pendapatan", 24)]
    ui.tabel_header(kolom)

    total_semua = 0
    for bulan in sorted(rekap.keys()):
        jumlah = len(
            [r for r in repo.reservasi if r.status == "selesai" and r.checkin[:7] == bulan]
        )
        total_semua += rekap[bulan]
        ui.tabel_baris(
            [(bulan, 16), (str(jumlah), 17), (ui.rupiah(rekap[bulan]), 24)]
        )

    print("  " + "-" * 60)
    ui.info(f"TOTAL KESELURUHAN: {ui.rupiah(total_semua)}")


# ----------------------------------------------------------------------
# Okupansi
# ----------------------------------------------------------------------
def okupansi_kamar(repo) -> float:
    """
    Persentase kamar yang saat ini sedang terisi tamu (status checkin).

    Dihitung dari jumlah kamar berbeda yang punya reservasi 'checkin'
    dibagi total kamar, dikali 100 (Modul 4: operator / dan *).
    """
    total_kamar = len(repo.kamar)
    if total_kamar == 0:
        return 0.0
    terisi = {r.nomor_kamar for r in repo.reservasi if r.status == "checkin"}
    return len(terisi) / total_kamar * 100


def tampil_okupansi(repo) -> None:
    ui.sub_judul("Okupansi Hotel Saat Ini")
    persen = okupansi_kamar(repo)
    terisi = len({r.nomor_kamar for r in repo.reservasi if r.status == "checkin"})
    total = len(repo.kamar)

    # Bar sederhana dari karakter, panjang mengikuti persentase.
    panjang_bar = int(persen / 100 * 40)
    print(f"  Kamar terisi   : {terisi} dari {total} kamar")
    print(f"  Okupansi       : {persen:.1f}%")
    print(f"  [{'#' * panjang_bar}{'-' * (40 - panjang_bar)}]")

    terisi = {r.nomor_kamar for r in repo.reservasi if r.status == "checkin"}
    maintenance = len([k for k in repo.kamar if k.status == "maintenance"])
    siap_dijual = len([
        k for k in repo.kamar if k.status == "tersedia" and k.nomor not in terisi
    ])
    print(f"  Kosong siap jual  : {siap_dijual}")
    print(f"  Terisi tamu       : {len(terisi)}")
    print(f"  Maintenance       : {maintenance}")


# ----------------------------------------------------------------------
# Statistik kamar
# ----------------------------------------------------------------------
def tampil_statistik_kamar(repo) -> None:
    """Rekap jumlah kamar dan pendapatan per tipe kamar."""
    ui.sub_judul("Statistik per Tipe Kamar")

    if not repo.kamar:
        ui.kosong("Belum ada data kamar.")
        return

    hitung_tipe = Counter(k.tipe for k in repo.kamar)

    pendapatan_tipe: dict[str, int] = {}
    for reservasi in repo.reservasi:
        if reservasi.status != "selesai":
            continue
        kamar = repo.cari_kamar(reservasi.nomor_kamar)
        if kamar is None:
            continue
        pendapatan_tipe[kamar.tipe] = (
            pendapatan_tipe.get(kamar.tipe, 0) + reservasi.total_biaya
        )

    kolom = [("Tipe", 12), ("Jumlah Kamar", 13), ("Terjual (malam)", 16), ("Pendapatan", 20)]
    ui.tabel_header(kolom)

    for tipe in sorted(hitung_tipe.keys()):
        malam_terjual = sum(
            r.jumlah_malam
            for r in repo.reservasi
            if r.status == "selesai"
            and repo.cari_kamar(r.nomor_kamar) is not None
            and repo.cari_kamar(r.nomor_kamar).tipe == tipe
        )
        ui.tabel_baris(
            [
                (tipe, 12),
                (str(hitung_tipe[tipe]), 13),
                (str(malam_terjual), 16),
                (ui.rupiah(pendapatan_tipe.get(tipe, 0)), 20),
            ]
        )


def tampil_ringkasan(repo) -> None:
    """Satu layar ringkasan yang dipakai sebelum menu Admin."""
    total_reservasi = len(repo.reservasi)
    aktif = len([r for r in repo.reservasi if r.aktif()])
    selesai = len([r for r in repo.reservasi if r.status == "selesai"])
    dibatalkan = len([r for r in repo.reservasi if r.status == "dibatalkan"])

    ui.sub_judul("Ringkasan")
    print(f"  Total kamar        : {len(repo.kamar)}")
    print(f"  Total reservasi    : {total_reservasi}")
    print(f"  Aktif (dipesan/in) : {aktif}")
    print(f"  Selesai            : {selesai}")
    print(f"  Dibatalkan         : {dibatalkan}")
    print(f"  Okupansi saat ini  : {okupansi_kamar(repo):.1f}%")
