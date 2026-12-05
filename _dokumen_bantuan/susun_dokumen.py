"""Susun dokumen Word (laporan + lampiran) dari isi yang ditulis di sini."""
import os, textwrap
import docx
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, "_dokumen_bantuan", "images")

doc = docx.Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21.0), Cm(29.7)
s.top_margin, s.bottom_margin = Cm(3.5), Cm(3)
s.left_margin, s.right_margin = Cm(4), Cm(3)

st = doc.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(6)

NAVY = (0x1F, 0x35, 0x64)
ACCENT = (0x1A, 0x7F, 0x5C)

def run(p, teks, bold=False, italic=False, size=12, font="Times New Roman", color=None):
    r = p.add_run(teks)
    r.bold = bold; r.italic = italic
    r.font.size = Pt(size); r.font.name = font
    r.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if color: r.font.color.rgb = docx.shared.RGBColor(*color)
    return r

def p(teks="", bold=False, italic=False, align="just", size=12, before=0, after=6, indent=0, spacing=1.5):
    par = doc.add_paragraph()
    par.alignment = {"just": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                     "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    par.paragraph_format.space_before = Pt(before)
    par.paragraph_format.space_after = Pt(after)
    par.paragraph_format.line_spacing = spacing
    if indent: par.paragraph_format.left_indent = Cm(indent)
    run(par, teks, bold, italic, size)
    return par

def bab(teks):
    doc.add_page_break()
    par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(18)
    run(par, teks, bold=True, size=14, color=NAVY)

def sub(teks, level=1):
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    par.paragraph_format.space_after = Pt(6)
    run(par, teks, bold=True, size=12, color=NAVY if level == 1 else None)

def bullete(items, numbered=False):
    for it in items:
        par = doc.add_paragraph(style="List Number" if numbered else "List Bullet")
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.line_spacing = 1.5
        run(par, it)

def tabel(header, rows, widths=None, size=9.5):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""
        par = c.paragraphs[0]; par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        run(par, h, bold=True, size=size)
        shd = docx.oxml.parse_xml('<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fill="DCE6F1"/>')
        c._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            par = cells[i].paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            par.paragraph_format.line_spacing = 1.0
            run(par, str(v), size=size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def kode(teks, size=8.5, judul=None):
    if judul:
        cap = doc.add_paragraph(); cap.paragraph_format.space_after = Pt(2)
        run(cap, judul, italic=True, size=10)
    t = doc.add_table(rows=1, cols=1); t.style = "Table Grid"
    cell = t.rows[0].cells[0]
    shd = docx.oxml.parse_xml('<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fill="F4F6F8"/>')
    cell._tc.get_or_add_tcPr().append(shd)
    cell.text = ""
    pertama = True
    for baris in teks.splitlines():
        par = cell.paragraphs[0] if pertama else cell.add_paragraph()
        pertama = False
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(baris if baris else " ")
        r.font.name = "Consolas"; r.font.size = Pt(size)
        r.element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def gambar(nama, lebar_cm=15.5, keterangan=None):
    path = os.path.join(IMG, nama)
    par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(path, width=Cm(lebar_cm))
    if keterangan:
        cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)
        run(cap, keterangan, italic=True, size=10)

def kodefile(nama, maks=80):
    isi = open(os.path.join(BASE, nama), encoding="utf-8").read().splitlines()
    if len(isi) > maks:
        isi = isi[:maks] + ["", f"... (potongan {maks} baris pertama dari {len(isi)} baris)"]
    kode("\n".join(isi), size=7.5, judul=f"Berkas {nama}")

# ================= HALAMAN SAMPUL =================
for _ in range(2): doc.add_paragraph()
p("LAPORAN UJIAN AKHIR SEMESTER", bold=True, align="center", size=14, after=2)
p("PRAKTIKUM PEMROGRAMAN 2", bold=True, align="center", size=14, after=30)
for _ in range(1): doc.add_paragraph()
p("SIPATEL", bold=True, align="center", size=26, after=6)
p("SISTEM MANAJEMEN HOTEL", bold=True, align="center", size=18, after=2)
p("Antarmuka CLI dan Web berbasis Python", italic=True, align="center", size=12, after=40)
p("Disusun oleh:", align="center", after=10)

tabel_sampul = doc.add_table(rows=1, cols=3)
tabel_sampul.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tabel_sampul.rows[0].cells
for i, h in enumerate(("No", "Nama", "NIM")):
    pr = hdr[i].paragraphs[0]; pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(pr, h, bold=True, size=11)
anggota = [("1", "Wildanun Mukhallid", "2408007010048"),
           ("2", "Ariel Khairawan", "2408007010066"),
           ("3", "Rafqa Dhevriansari", "2408007010021"),
           ("4", "Nurul Isma", "2408007010014")]
for row in anggota:
    cells = tabel_sampul.add_row().cells
    for i, v in enumerate(row):
        pr = cells[i].paragraphs[0]
        pr.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
        run(pr, v, size=11)
for row in tabel_sampul.rows:
    row.cells[0].width = Cm(1.2); row.cells[1].width = Cm(6.5); row.cells[2].width = Cm(4.5)

for _ in range(3): doc.add_paragraph()
p("PROGRAM STUDI [ISI SESUAI KAMPUS]", bold=True, align="center", size=12, after=2)
p("FAKULTAS MATEMATIKA DAN ILMU PENGETAHUAN ALAM", bold=True, align="center", size=12, after=2)
p("[BESTARIJAT KAMPUS]", bold=True, align="center", size=12, after=2)
p("TAHUN AKADEMIK [ISI SESUAI KAMPUS]", bold=True, align="center", size=12)

# ================= BAB I =================
bab("BAB I. PENDAHULUAN")
sub("1.1 Latar Belakang")
p("Pengelolaan hotel melibatkan banyak pencatatan yang berulang: data kamar, data reservasi, "
  "proses kedatangan tamu, proses kepulangan tamu, serta perhitungan biaya menginap. Pada hotel "
  "kecil, pencatatan seperti ini sering masih dilakukan manual menggunakan buku atau lembar kerja. "
  "Cara tersebut menimbulkan tiga masalah: data kamar dan reservasi mudah saling bertentangan, "
  "biaya menginap harus dihitung ulang setiap kali tamu keluar, dan riwayat menginap sulit dicari "
  "kembali ketika diperlukan.")
p("Praktikum Pemrograman 2 mempelajari dasar-dasar Python, mulai dari tipe data, percabangan, "
  "pengulangan, struktur data seperti list dan dictionary, sampai pemrograman berorientasi objek "
  "dan penanganan kesalahan. Ujian Akhir Semester meminta mahasiswa menerapkan materi tersebut pada "
  "satu sistem yang dijalankan melalui terminal. Kelompok 8 memilih tema Sistem Manajemen Hotel "
  "karena tema ini memiliki alur kerja yang jelas, mudah dibuktikan kebenarannya, dan seluruh fitur "
  "minimumnya dapat ditangani menggunakan materi praktikum tanpa library tambahan.")

sub("1.2 Rumusan Masalah")
bullete([
    "Bagaimana merancang sistem manajemen hotel yang dapat dijalankan melalui terminal dengan dua peran pengguna yang hak aksesnya berbeda?",
    "Bagaimana menyimpan data kamar, reservasi, dan pengguna sehingga data tetap tersedia setelah program ditutup?",
    "Bagaimana menghitung biaya menginap dan mencegah dua reservasi memakai kamar yang sama pada tanggal yang beririsan?",
    "Bagaimana menerapkan minimal lima modul materi praktikum secara nyata pada program, bukan hanya dalam laporan?",
], numbered=True)

sub("1.3 Tujuan")
bullete([
    "Membangun sistem manajemen hotel berbasis CLI dengan peran Admin dan Resepsionis yang memiliki menu berbeda.",
    "Menyimpan data pada berkas JSON agar data tetap ada di antara dua sesi program.",
    "Menghitung biaya menginap otomatis dan menolak reservasi yang tanggalnya bentrok.",
    "Menerapkan sembilan modul praktikum pada bagian program yang dapat ditunjukkan.",
], numbered=True)

sub("1.4 Manfaat")
p("Bagi pengguna, sistem ini menyimpan data kamar dan reservasi secara terpusat serta menghitung "
  "biaya menginap tanpa salah hitung. Bagi anggota kelompok, project ini menjadi latihan menyusun "
  "program Python dengan pembagian lapisan (model, penyimpanan, validasi, tampilan, menu) dan "
  "pengujian otomatis.")

sub("1.5 Batasan Masalah")
p("Sistem dijalankan satu pengguna pada satu komputer (single user), tanpa koneksi jaringan, tanpa "
  "pembayaran daring, dan hanya mengelola satu hotel. Penyimpanan memakai berkas JSON, bukan basis "
  "data relasional.")

# ================= BAB II =================
bab("BAB II. DESKRIPSI DAN PERANCANGAN SISTEM")
sub("2.1 Gambaran Umum Sistem")
p("SIPATEL adalah program Python dengan dua antarmuka: terminal (python main.py) dan "
  "web (python web_app.py). Keduanya menjalankan aturan bisnis yang sama dari berkas "
  "layanan.py, sehingga hasil perhitungan di kedua antarmuka tidak mungkin berbeda. "
  "Program tidak memerlukan koneksi internet maupun library tambahan. Data disimpan pada tiga berkas "
  "JSON di dalam folder data/, yaitu kamar.json, reservasi.json, dan users.json. Alur kerja utama "
  "pengguna adalah: login, memilih menu sesuai peran, menjalankan satu proses, lalu kembali ke menu "
  "atau logout. Antarmuka web menyajikan alur yang sama dalam bentuk halaman.")

sub("2.2 Peran Pengguna dan Hak Akses")
tabel(["Kemampuan", "Admin", "Resepsionis"], [
    ["Login ke sistem", "Ya", "Ya"],
    ["Melihat daftar kamar", "Ya", "Ya"],
    ["Menambah, mengubah, menghapus kamar", "Ya", "Tidak"],
    ["Mengubah status kamar menjadi maintenance", "Ya", "Tidak"],
    ["Membuat reservasi", "Tidak", "Ya"],
    ["Check-in dan check-out", "Tidak", "Ya"],
    ["Membatalkan reservasi", "Ya", "Ya"],
    ["Melihat riwayat reservasi", "Ya", "Ya"],
    ["Rekap pendapatan, okupansi, statistik", "Ya", "Tidak"],
    ["Mengelola akun staf", "Ya", "Tidak"],
], widths=[9, 3, 3.5])
p("Pembedaan ini bukan sekadar tampilan. Menu Resepsionis disusun dari daftar MENU_RESEPSIONIS "
  "yang tidak memuat fungsi tambah, ubah, atau hapus kamar, sehingga pusat aksesnya memang tidak ada "
  "pada peran tersebut.")

sub("2.3 Alur Kerja Sistem")
p("Alur utama dari reservasi sampai pembayaran:", after=2)
kode("""Tamu datang
  -> Resepsionis cek ketersediaan kamar pada rentang tanggal tertentu
  -> Resepsionis membuat reservasi, kode RSV-XXXX, status 'dipesan'
  -> Tamu datang, check-in, status 'checkin'
  -> Tamu keluar, check-out, status 'selesai', invoice dicetak
  -> Kamar kembali bebas pada tanggal setelahnya""")
p("Status reservasi berubah sebagai berikut:", after=2)
kode("""dipesan ----check-in---> checkin ----check-out---> selesai
   |
   +----batal----> dibatalkan""")
p("Reservasi berstatus dipesan dan checkin dianggap menahan kamar pada rentang tanggalnya. "
  "Reservasi dibatalkan dan selesai tidak menahan kamar lagi.")

sub("2.4 Perancangan Fitur")
sub("2.4.1 Fitur Minimum Sesuai Instruksi", level=2)
tabel(["No", "Ketentuan instruksi", "Wujud pada program"], [
    ["1", "Login dengan menu berbeda per role", "menus.login() dan daftar MENU_ADMIN / MENU_RESEPSIONIS"],
    ["2", "Admin menambah, melihat, mengubah, menghapus kamar", "tambah_kamar(), lihat_daftar_kamar(), ubah_kamar(), hapus_kamar()"],
    ["3", "Resepsionis melihat ketersediaan dan membuat reservasi", "cek_ketersediaan(), buat_reservasi()"],
    ["4", "Sistem mencatat check-in dan check-out", "check_in(), check_out()"],
    ["5", "Menghitung biaya menginap", "Reservasi.total_biaya = harga per malam x jumlah malam"],
    ["6", "Menampilkan riwayat reservasi", "lihat_riwayat(), Repository.riwayat()"],
], widths=[1, 6.5, 8])

sub("2.4.2 Fitur Tambahan", level=2)
bullete([
    "Pengecekan ketersediaan berdasarkan rentang tanggal, bukan hanya status statis.",
    "Pencegahan reservasi bentrok, dengan menyebut kode reservasi yang bentrok.",
    "Pembatalan reservasi yang langsung membebaskan kamar.",
    "Status kamar maintenance untuk kamar yang sedang diperbaiki.",
    "Invoice check-out dicetak langsung di terminal.",
    "Rekap pendapatan per bulan, okupansi, dan statistik per tipe kamar.",
    "Password staf disimpan sebagai hash SHA-256, bukan teks biasa.",
    "Pembatasan tiga kali login gagal per sesi.",
    "Pencarian reservasi berdasarkan nama atau kode.",
    "Pencarian kamar berdasarkan tipe dan harga maksimum.",
    "Pencadangan otomatis berkas data rusak menjadi .rusak.",
    "Admin dapat menambah akun staf baru.",
], numbered=True)

sub("2.5 Rancangan Struktur Program")
tabel(["Berkas", "Tugas"], [
    ["main.py", "Titik masuk, loop login, penanganan error paling atas"],
    ["config.py", "Path data, format tanggal, batas login, daftar tipe kamar"],
    ["models.py", "class User, Kamar, Reservasi (data dan aturan bisnis)"],
    ["repository.py", "Baca/tulis JSON, pencarian, filter, generator kode reservasi"],
    ["validasi.py", "Validasi input, satu-satunya tempat melempar ValueError"],
    ["ui.py", "Tabel, format rupiah, garis, pesan layar"],
    ["laporan.py", "Perhitungan pendapatan, okupansi, statistik per tipe"],
    ["menus.py", "Menu Admin dan Resepsionis, alur setiap fitur"],
], widths=[4, 11.5])
p("Pemisahan ini dibuat karena dua alasan. Pertama, aturan bisnis dapat diuji tanpa terminal. "
  "Kedua, jika tampilan diubah, logika data tidak perlu disentuh.")

sub("2.6 Rancangan Data")
p("Contoh satu record kamar:", after=2)
kode("""{
  "nomor": "101",
  "tipe": "Standard",
  "harga": 350000,
  "kapasitas": 2,
  "status": "tersedia"
}""")
p("Contoh satu record reservasi:", after=2)
kode("""{
  "kode": "RSV-0003",
  "nama_tamu": "Dewi Lestari",
  "no_hp": "081377788899",
  "nomor_kamar": "202",
  "checkin": "2026-12-20",
  "checkout": "2026-12-23",
  "status": "selesai",
  "harga_per_malam": 500000,
  "dibatalkan_oleh": "",
  "selesai_pada": "2026-12-04 02:48"
}""")
p("Harga per malam disalin ke reservasi saat reservasi dibuat. Tujuannya agar invoice lama tetap "
  "benar walaupun harga kamar berubah di kemudian hari.")

# ================= BAB III =================
bab("BAB III. IMPLEMENTASI SISTEM")
sub("3.1 Cara Menjalankan Program")
p("Prasyarat: Python 3.10 atau versi lebih baru. Tidak ada paket yang perlu dipasang. Perintah:")
kode("python main.py")
p("Akun bawaan program:")
tabel(["Username", "Password", "Role"], [
    ["admin", "admin123", "Admin"],
    ["resepsionis", "resep123", "Resepsionis"],
], widths=[4, 4, 4])
p("Password disimpan sebagai hash SHA-256 pada data/users.json. Isi teks password asli tidak pernah "
  "ditulis ke berkas.")

sub("3.2 Fitur yang Dibuat")
sub("3.2.1 Login dan Pembedaan Menu", level=2)
p("menus.login() meminta username dan password, meng-hash password dengan SHA-256, lalu "
  "membandingkannya dengan hash pada users.json. Bila gagal tiga kali, sesi ditutup. Setelah login, "
  "menus.jalan_menu() memilih daftar menu berdasarkan user.role.")
gambar("login_dan_menu.png", 15.5, "Gambar 3.1 Proses login: percobaan gagal pertama, lalu login Admin berhasil")

sub("3.2.2 Pengelolaan Kamar oleh Admin", level=2)
p("tambah_kamar() memvalidasi nomor kamar, tipe, harga, dan kapasitas sebelum menyimpan. "
  "hapus_kamar() menolak penghapusan bila kamar masih terikat reservasi aktif. ubah_status_kamar() "
  "memindahkan status antara tersedia dan maintenance dengan aturan yang sama.")

sub("3.2.3 Reservasi oleh Resepsionis", level=2)
p("buat_reservasi() meminta nomor kamar, data tamu, lalu rentang tanggal. Sebelum disimpan, "
  "reservasi calon dibandingkan dengan seluruh reservasi aktif melalui Repository.bentrok(). "
  "Bila ada irisan tanggal, reservasi ditolak dan kode reservasi yang bentrok disebutkan.")

sub("3.2.4 Check-in, Check-out, dan Invoice", level=2)
p("check_in() hanya menerima reservasi berstatus dipesan. check_out() hanya menerima reservasi "
  "berstatus checkin, mencetak invoice, mengubah status menjadi selesai, lalu menyimpannya.")
gambar("reservasi_checkin_checkout.png", 15.5, "Gambar 3.2 Ringkasan reservasi otomatis: biaya dihitung dari harga kamar dan jumlah malam")
gambar("invoice_checkout.png", 15.5, "Gambar 3.3 Invoice check-out sebelum status reservasi diubah menjadi selesai")

sub("3.2.5 Laporan dan Statistik", level=2)
p("laporan.tampil_pendapatan() menghitung total biaya seluruh reservasi berstatus selesai dan "
  "mengelompokkannya per bulan check-in. laporan.okupansi_kamar() menghitung jumlah kamar unik yang "
  "sedang terisi dibagi total kamar dikali 100.")
gambar("laporan_admin.png", 15.5, "Gambar 3.4 Rekap pendapatan diambil dari reservasi berstatus selesai")
gambar("statistik_tipe.png", 15.5, "Gambar 3.5 Statistik per tipe kamar: jumlah kamar, malam terjual, pendapatan")

sub("3.2.6 Antarmuka Web sebagai Antarmuka Kedua", level=2)
p("Selain terminal, sistem dijalankan sebagai aplikasi web melalui perintah "
  "python web_app.py. Web bukan pengganti CLI, melainkan antarmuka kedua yang "
  "memakai berkas data dan aturan bisnis yang sama. Kedua antarmuka tidak pernah "
  "saling menimpa data karena semuanya tersimpan pada data/*.json yang sama.")
gambar("web_login.png", 15.5, "Gambar 3.6 Halaman masuk aplikasi web, dengan dua akun staf yang tersedia")
gambar("web_papan_kamar.png", 15.5, "Gambar 3.7 Papan Kamar: status setiap unit dihitung dari reservasi aktif")
p("Pusat layar web adalah Papan Kamar, karena pekerjaan resepsionis berpusat pada "
  "pertanyaan: kamar mana yang kosong malam ini, dan siapa yang sedang menginap. "
  "Angka okupansi 12,5% pada panel kanan adalah hasil hitung dari satu kamar terisi "
  "dari delapan unit, bukan angka hiasan.")
gambar("web_invoice.png", 15.5, "Gambar 3.8 Invoice yang dapat dicetak dari peramban")
gambar("web_laporan.png", 15.5, "Gambar 3.9 Laporan pendapatan per tipe kamar, dihitung dari reservasi selesai")
gambar("web_kelola_kamar.png", 15.5, "Gambar 3.10 Kelola kamar: tabel unit dan panel sunting untuk Admin")

sub("3.2.7 Aturan Bisnis di Satu Tempat", level=2)
p("Awalnya aturan bisnis hanya ada di menus.py, berkas yang menjalankan menu "
  "terminal. Jika aplikasi web memakai aturannya sendiri, kedua antarmuka akan "
  "menyimpang seiring waktu. Karena itu seluruh aturan yang menentukan benar atau "
  "salah dipindahkan ke layanan.py, lalu dipanggil oleh kedua antarmuka.")
kode("""# layanan.py dipanggil dari terminal dan dari server web
def hitung_biaya(harga_per_malam, checkin, checkout):
    malam = (keluar - masuk).days
    if malam <= 0:
        raise ValueError("Tanggal check-out harus setelah tanggal check-in.")
    return {"malam": malam, "total": harga_per_malam * malam}""")
p("Cara membuktikan kedua antarmuka benar-benar satu sistem: buat reservasi di "
  "terminal, lalu muat halaman web, reservasi itu langsung tampil. Sebaliknya, ubah "
  "harga kamar di halaman web, lalu jalankan menu 1 di terminal, harga baru sudah "
  "terbaca. Pengujian ini tercatat pada test_web.py.")
p("Yang sengaja dibedakan: menu 11 (kelola akun staf) hanya ada di terminal, karena "
  "pembuatan akun melibatkan pembuatan password. Halaman Akun Staf di web hanya "
  "menampilkan jumlah akun dan menjelaskan alasannya kepada Admin.")

sub("3.3 Penerapan Modul Praktikum")
p("Kelompok memilih sembilan modul. Semua penerapan di bawah ini benar-benar dipakai saat program "
  "dijalankan, bukan hanya dicantumkan dalam laporan.")
tabel(["Modul", "Materi", "Berkas", "Fungsi yang membuktikan"], [
    ["2", "Tipe data", "models.py", "atribut harga (int), bisa_dipesan() (bool)"],
    ["4", "Operator", "models.py", "jumlah_malam (pengurangan), total_biaya (perkalian), bentrok_dengan (perbandingan)"],
    ["5", "Kondisi", "menus.py", "percabangan user.role di jalan_menu()"],
    ["6", "Pengulangan", "menus.py", "while pada jalan_menu(), for pada cetak_tabel_kamar()"],
    ["7", "Angka dan string", "ui.py", "rupiah() memakai format ,.0f lalu replace"],
    ["8", "List", "repository.py", "cari_kamar_berdasarkan_tipe() memakai list comprehension"],
    ["11", "Dictionary", "repository.py, laporan.py", "record JSON, rekap.get(bulan, 0)"],
    ["13", "Object dan class", "models.py, repository.py", "class User, Kamar, Reservasi, Repository"],
    ["14", "Error exception", "repository.py, validasi.py", "FileNotFoundError, JSONDecodeError, ValueError"],
], widths=[1.2, 2.8, 3.4, 8])

sub("3.3.1 Modul 2: Tipe Data", level=2)
p("Harga kamar disimpan sebagai bilangan bulat, bukan pecahan, karena rupiah tidak memakai sen. "
  "Status ketersediaan diekspresikan lewat fungsi yang mengembalikan nilai boolean.")
kode("""@dataclass
class Kamar:
    nomor: str
    tipe: str
    harga: int
    kapasitas: int
    status: str = "tersedia"

    def bisa_dipesan(self) -> bool:
        return self.status == "tersedia""")

sub("3.3.2 Modul 4: Operator", level=2)
p("Pengurangan dipakai untuk menghitung jumlah malam, sedangkan perkalian dipakai untuk total biaya. "
  "Perbandingan dipakai untuk memeriksa irisan tanggal.")
kode("""@property
def jumlah_malam(self) -> int:
    selisih = self.tanggal_checkout - self.tanggal_checkin
    return selisih.days

@property
def total_biaya(self) -> int:
    return self.harga_per_malam * self.jumlah_malam""")
p("Pengecekan bentrok memakai tanda lebih-kecil, bukan lebih-kecil-sama-dengan, karena tamu yang "
  "keluar pada pagi hari dan tamu yang masuk siang pada tanggal yang sama tidak dianggap bentrok.")
kode("""return (self.tanggal_checkin < checkout_baru
        and checkin_baru < self.tanggal_checkout)""")

sub("3.3.3 Modul 5: Kondisi", level=2)
p("Percabangan menentukan menu yang ditampilkan, sekaligus menentukan peringatan atau penolakan "
  "pada proses validasi.")
kode("""if user.role == "admin":
    daftar_menu = MENU_ADMIN
else:
    daftar_menu = MENU_RESEPSIONIS""")

sub("3.3.4 Modul 6: Pengulangan", level=2)
p("while menjaga menu tetap tampil sampai pengguna memilih 0. for dipakai untuk mencetak setiap "
  "baris tabel.")
kode("""while True:
    header_menu(user)
    ...
    kode = minta_menu()
    if kode == "0":
        return""")

sub("3.3.5 Modul 7: Angka dan String", level=2)
p("Format rupiah memakai format string bawaan Python, lalu pemisah ribuan koma diganti titik agar "
  "sesuai kebiasaan penulisan di Indonesia.")
kode("""def rupiah(nilai: int) -> str:
    return f"Rp {nilai:,.0f}".replace(",", ".")""")

sub("3.3.6 Modul 8: List", level=2)
p("Seluruh data kamar dan reservasi disimpan sebagai list objek. Penyaringan memakai list "
  "comprehension.")
kode("""def cari_kamar_berdasarkan_tipe(self, tipe: str) -> list[Kamar]:
    tipe_lower = tipe.strip().lower()
    return [k for k in self.kamar if k.tipe.lower() == tipe_lower]""")

sub("3.3.7 Modul 11: Dictionary", level=2)
p("Setiap record pada berkas JSON adalah dictionary kunci-nilai. Rekap pendapatan memakai "
  "dictionary sebagai wadah pengelompokan per bulan.")
kode("""rekap: dict[str, int] = {}
for reservasi in repo.reservasi:
    if reservasi.status != "selesai":
        continue
    bulan = reservasi.checkin[:7]
    rekap[bulan] = rekap.get(bulan, 0) + reservasi.total_biaya""")

sub("3.3.8 Modul 13: Object dan Class", level=2)
p("Ada tiga kelas data (User, Kamar, Reservasi) dan satu kelas layanan (Repository). Setiap kelas "
  "memiliki method, termasuk to_dict() dan from_dict() untuk berhubungan dengan JSON.")
kode("""@dataclass
class Reservasi:
    kode: str
    nama_tamu: str
    ...

    def ubah_status(self, status_baru: str, oleh: str = "") -> None:
        if status_baru not in STATUS_RESERVASI:
            raise ValueError(
                f"Status reservasi tidak dikenal: {status_baru}")
        self.status = status_baru""")

sub("3.3.9 Modul 14: Error dan Exception", level=2)
p("Ada tiga lapis penanganan. ValueError untuk input tidak sah, FileNotFoundError dan "
  "JSONDecodeError untuk berkas data, serta penangkap terakhir pada main.main() agar kesalahan tak "
  "terduga tidak menampilkan traceback kepada pengguna.")
kode("""try:
    with open(path, "r", encoding="utf-8") as berkas:
        isi = json.load(berkas)
except FileNotFoundError:
    return []
except json.JSONDecodeError:
    cadangan = path.with_suffix(".rusak")
    path.replace(cadangan)
    return []""")

sub("3.4 Pembagian Fungsi Program")
tabel(["Berkas", "Baris", "Isi utama", "Penanggung jawab"], [
    ["config.py", "34", "Konstanta dan path", "Wildanun M."],
    ["models.py", "206", "3 kelas data dan aturan bisnis", "Wildanun M."],
    ["main.py", "64", "Titik masuk dan loop login", "Wildanun M."],
    ["repository.py", "259", "Baca/tulis JSON, pencarian", "Ariel K."],
    ["validasi.py", "145", "Validasi input", "Ariel K."],
    ["laporan.py", "159", "Rekap dan statistik", "Rafqa D."],
    ["menus.py", "787", "Seluruh menu terminal (Admin dan Resepsionis)", "Rafqa D. (admin), Nurul I. (resepsionis)"],
    ["layanan.py", "389", "Aturan bisnis bersama CLI dan web", "Ariel K."],
    ["web_app.py", "415", "Server web dan JSON API", "Wildanun M."],
    ["sesi_web.py", "67", "Token sesi web dan CSRF", "Wildanun M."],
    ["web/static/", "3 berkas", "index.html, style.css, app.js", "Nurul I."],
    ["ui.py", "128", "Tabel dan format tampilan", "Nurul I."],
    ["test_sistem.py", "260", "28 pengujian unit", "bersama"],
    ["test_alur_terminal.py", "251", "25 skenario terminal", "bersama"],
], widths=[3.6, 1.2, 6.2, 4.5])
p("Jumlah baris dipakai sebagai gambaran kasar, bukan ukuran kontribusi.")

sub("3.5 Dokumentasi Program Saat Dijalankan")
p("Rekaman layar lengkap tersedia pada lampiran. Potongan alur reservasi sampai check-out:")
kode("""BUAT RESERVASI BARU
  Langkah 1: pilih kamar
  Nomor kamar (ketik b untuk batal): Kamar 202 - Deluxe - Rp 500.000/malam
  ...
  [OK] Reservasi RSV-0003 berhasil dibuat.

CHECK-IN TAMU
  Tamu  : Dewi Lestari
  Kamar : 202
  [OK] Check-in RSV-0003 berhasil.

INVOICE CHECK-OUT
  Kode reservasi : RSV-0003
  Jumlah malam   : 3
  Harga/malam    : Rp 500.000
  TOTAL BIAYA    : Rp 1.500.000
  [OK] Check-out RSV-0003 selesai. Kamar 202 kembali tersedia.""")

# ================= BAB IV =================
bab("BAB IV. PENGUJIAN DAN PEMBAHASAN")
sub("4.1 Metode Pengujian")
p("Pengujian dilakukan pada tiga tingkat. Pertama, pengujian unit pada test_sistem.py yang "
  "menguji model, validasi, repository, dan laporan tanpa antarmuka, sebanyak 28 kasus. Kedua, "
  "pengujian alur terminal pada test_alur_terminal.py yang menjalankan main.py sebagai proses "
  "terpisah, memberi input seperti ketikan pengguna, lalu memeriksa keluaran layar, sebanyak 25 "
  "skenario. Ketiga, pengujian antarmuka web pada test_web.py yang menjalankan server pada port "
  "acak lalu menguji sambungan HTTP, sebanyak 20 kasus. Seluruh pengujian memakai folder data "
  "sementara, sehingga data asli tidak tertimpa. Total 73 kasus uji.")

sub("4.2 Skenario dan Hasil Pengujian")
tabel(["No", "Skenario", "Input", "Hasil yang diharapkan", "Status"], [
    ["1", "Login password salah satu kali", "admin / salahsekali", "pesan gagal, kembali ke prompt login", "Lulus"],
    ["2", "Menu berbeda per role", "login resepsionis", "menu kelola kamar tidak muncul", "Lulus"],
    ["3", "Harga kamar bukan angka", "abc", "ditolak, minta ulang", "Lulus"],
    ["4", "Harga dengan titik ribuan", "400.000", "diterima, tersimpan 400000", "Lulus"],
    ["5", "Hapus kamar bereservasi aktif", "kamar 101", "ditolak dengan kode reservasi", "Lulus"],
    ["6", "Check-out sebelum check-in", "2026-12-20 lalu 2026-12-15", "ditolak", "Lulus"],
    ["7", "Reservasi bentrok kamar sama", "kamar 201, 21 sampai 23 Des", "ditolak, kode bentrok disebut", "Lulus"],
    ["8", "Check-out 3 malam Deluxe", "kamar 202, 20 sampai 23 Des", "total Rp 1.500.000", "Lulus"],
    ["9", "Check-in ulang reservasi selesai", "RSV-0004", "ditolak", "Lulus"],
    ["10", "Menu diisi huruf", "abc", "tidak crash, minta ulang", "Lulus"],
    ["11", "Berkas data rusak", "kamar.json bukan JSON", "program tetap jalan, berkas .rusak dibuat", "Lulus"],
    ["12", "Tiga kali login gagal", "password salah 3 kali", "sesi ditutup", "Lulus"],
    ["13", "Batalkan reservasi", "RSV-0002", "status dibatalkan, kamar bebas", "Lulus"],
    ["14", "Input kosong nomor kamar", "langsung Enter", "ditolak", "Lulus"],
    ["15", "Format tanggal salah", "10-12-2026", "ditolak", "Lulus"],
], widths=[1, 4.3, 3.6, 5.4, 1.4], size=9)
p("Rincian 53 pengujian (28 unit dan 25 skenario terminal) tercantum pada lampiran.")

sub("4.3 Bukti Program Berjalan")
gambar("hasil_pengujian.png", 13, "Gambar 4.1 Hasil pengujian otomatis: 28 unit test dan 25 skenario terminal")

sub("4.3.1 Pengujian Antarmuka Web")
p("Antarmuka web diuji dengan dua cara. Pertama, test_web.py menjalankan server "
  "pada port acak dengan folder data sementara, lalu menguji sambungan HTTP: "
  "penolakan tanpa sesi, penolakan token CSRF salah, login benar dan salah, "
  "CRUD kamar, reservasi bentrok, check-in, check-out, dan invoice. Kedua, "
  "pengujian manual di peramban pada empat lebar layar.")
tabel(["No", "Pengujian web", "Hasil"], [
    ["1", "Halaman memuat token CSRF dan aset CSS", "Lulus"],
    ["2", "Tanpa sesi, peran terbaca publik", "Lulus"],
    ["3", "Login password salah ditolak", "Lulus"],
    ["4", "Login benar memberi cookie HttpOnly", "Lulus"],
    ["5", "Token CSRF salah ditolak (403)", "Lulus"],
    ["6", "Tambah kamar tanpa sesi Admin ditolak", "Lulus"],
    ["7", "Admin menambah dan mengubah kamar, tersimpan ke JSON", "Lulus"],
    ["8", "Tipe kamar asing ditolak", "Lulus"],
    ["9", "Resepsionis membuat reservasi", "Lulus"],
    ["10", "Reservasi bentrok tanggal ditolak", "Lulus"],
    ["11", "Tanggal check-out sebelum check-in ditolak", "Lulus"],
    ["12", "Check-in lalu check-out menghasilkan invoice 3 malam Rp 1.500.000", "Lulus"],
    ["13", "Endpoint invoice mengembalikan total", "Lulus"],
    ["14", "Hapus kamar bereservasi aktif ditolak", "Lulus"],
    ["15", "Data buatan web terbaca oleh Repository baru", "Lulus"],
    ["16", "Logout menghapus sesi", "Lulus"],
], widths=[1, 11, 2.5])
p("Hasil pengujian manual di peramban: 1440, 1024, 768, dan 390 piksel semuanya "
  "tanpa gulir mendatar. Tombol Escape menutup panel detail kamar, laci menu, dan "
  "dialog konfirmasi. Fokus keyboard kembali ke tombol asal setelah dialog ditutup. "
  "Tidak ada galat di konsol peramban pada seluruh alur yang dicoba.")
p("Satu cacat ditemukan lewat pengukuran, bukan penglihatan: pada kartu kamar, "
  "lebar teks harga 162 piksel melebihi lebar kotak 146 piksel sehingga nama tamu "
  "dan kata orang terpotong. Perbaikannya dengan membiarkan teks membungkus, dan "
  "setelah itu pengukuran menunjukkan nol luapan pada kedelapan kartu.")

sub("4.4 Pembahasan Aturan Bentrok Tanggal")
p("Aturan ini paling banyak memakan waktu. Pendekatan pertama memakai perbandingan lebih-kecil-"
  "sama-dengan, sehingga tamu yang check-out tanggal 13 dan tamu baru yang check-in tanggal 13 "
  "dianggap bentrok. Akibatnya kamar terlihat tidak bisa dipesan padahal sebenarnya bisa langsung "
  "dipakai pada hari yang sama. Perbaikan yang dipakai: irisan dihitung memakai tanda lebih-kecil "
  "saja, sesuai kenyataan bahwa tamu keluar pagi dan tamu masuk siang tidak memakai kamar secara "
  "bersamaan. Keputusan ini diuji khusus, dan hasilnya dijelaskan pada Bab IV bagian 4.1.")

sub("4.5 Kendala dan Solusi")
tabel(["No", "Kendala", "Penyebab", "Solusi"], [
    ["1", "Program berhenti dengan EOFError saat dijalankan tanpa input", "input() melempar EOFError bila aliran input habis", "penangkap ditambahkan di minta_input() dan minta_menu(); di menu utama dianggap logout"],
    ["2", "Perintah Enter terdobel setelah pesan error", "pause() dipanggil di blok finally dan juga di menu", "pause() hanya dipanggil pada jalur sukses"],
    ["3", "Data terlihat kosong setelah menyimpan", "data awal dibuat ulang bila daftar pengguna kosong", "syarat data awal diubah memeriksa daftar kamar"],
    ["4", "Perubahan kamar setengah jadi ikut tersimpan", "objek di memori diubah sebelum validasi selesai", "repo.muat() dipanggil ulang bila validasi gagal"],
    ["5", "Berkas data rusak menghentikan program", "json.load melempar JSONDecodeError", "berkas rusak dicadangkan ke .rusak lalu diganti data kosong"],
], widths=[1, 4.2, 4.3, 6.2], size=9)
p("Kendala nomor 1 sampai 3 ditemukan justru karena adanya pengujian otomatis. Hal ini menunjukkan "
  "pengujian membantu menemukan kesalahan yang tidak terlihat saat program dicoba secara manual.")

# ================= BAB V =================
bab("BAB V. PENUTUP")
sub("5.1 Kesimpulan")
bullete([
    "Sistem manajemen hotel berbasis CLI berhasil dibangun dengan dua peran, Admin dan Resepsionis, yang hak aksesnya dibatasi pada tingkat menu dan fungsi, bukan hanya tampilan.",
    "Penyimpanan berbasis JSON membuat data tetap tersedia di antara dua sesi, dan berkas yang rusak ditangani tanpa menghentikan program.",
    "Perhitungan biaya menginap dan pencegahan bentrok tanggal berjalan sesuai aturan hotel, dibuktikan pada 28 pengujian unit dan 25 skenario terminal.",
    "Sembilan modul praktikum diterapkan pada kode yang benar-benar dijalankan, dan setiap penerapannya dapat ditunjukkan pada berkas dan fungsi tertentu.",
    "Sistem yang sama berhasil disajikan lewat dua antarmuka, terminal dan web, dengan satu kumpulan aturan bisnis di layanan.py sehingga hasil keduanya tidak mungkin berbeda.",
], numbered=True)

sub("5.2 Saran Pengembangan")
bullete([
    "Mengubah penyimpanan ke SQLite agar mampu menangani data lebih besar dan pemakaian bersamaan.",
    "Menambahkan fitur pembayaran dan cetak bukti pembayaran berformat PDF.",
    "Menambahkan pencatatan siapa melakukan tindakan apa (audit log).",
    "Menambahkan antarmuka grafis bila dibutuhkan, tanpa mengubah lapisan model dan repository.",
    "Menambahkan pengelolaan beberapa cabang hotel.",
], numbered=True)

# ================= LAMPIRAN =================
bab("LAMPIRAN")
sub("Lampiran 1. Kode Program")
p("Berikut potongan kode dari setiap berkas. Kode lengkap ada pada folder project.")
for f in ["config.py", "models.py", "repository.py", "validasi.py", "ui.py", "laporan.py",
          "layanan.py", "sesi_web.py", "menus.py", "main.py", "web_app.py"]:
    doc.add_page_break()
    kodefile(f, maks=90)

doc.add_page_break()
sub("Lampiran 2. Daftar Fungsi per Berkas")
tabel(["Berkas", "Jumlah fungsi/method", "Rincian"], [
    ["menus.py", "27 fungsi", "minta_input, minta, minta_menu, banner_login, header_menu, hash_password, login, cetak tabel, lihat_daftar_kamar, cek_ketersediaan, tambah/ubah/hapus kamar, ubah_status_kamar, tambah_akun_staf, lihat_akun_staf, buat_reservasi, check_in, check_out, batalkan_reservasi, lihat_riwayat, cari_reservasi_tamu, cari_kamar_menu, menu_kelola_staf, pilih_aksi, jalan_menu"],
    ["layanan.py", "16 fungsi", "login, status_kamar_live, ringkasan_okupansi, tambah/ubah/hapus kamar, hitung_biaya, buat_reservasi, check_in, check_out, batalkan_reservasi, invoice_data, pendapatan_per_tipe, pendapatan_per_bulan, total_pendapatan, kamar_ke_dict, reservasi_ke_dict, bisa_hapus"],
    ["web_app.py", "class Handler + 15 method", "halaman, aset, api_state, api_invoice, api_login, api_logout, api_kamar_tambah/ubah/hapus, api_reservasi_buat/checkin/checkout/batal, jalankan"],
    ["validasi.py", "10 fungsi + 1 kelas pengecualian", "wajib_isi, teks_angka_bulat, pilihan_menu, nomor_kamar, tipe_kamar, kapasitas, tanggal, rentang_tanggal, no_hp, password_kuat; class BatalInput"],
    ["ui.py", "16 fungsi", "rupiah, format_tanggal_indonesia, garis, judul, tabel, pesan, pause"],
    ["laporan.py", "6 fungsi", "pendapatan_per_bulan, tampil_pendapatan, okupansi_kamar, tampil_okupansi, tampil_statistik_kamar, tampil_ringkasan"],
    ["repository.py", "2 fungsi + class Repository (21 method)", "baca_json, tulis_json; muat, cari_kamar, bentrok, tambah_reservasi, dan seterusnya"],
    ["models.py", "3 kelas, 15 method", "User (3), Kamar (3), Reservasi (9)"],
], widths=[3.5, 4, 8])

doc.add_page_break()
sub("Lampiran 3. Tabel Pengujian Lengkap (53 Kasus)")
p("A. Pengujian unit test_sistem.py (28 kasus)", bold=True)
tabel(["No", "Kasus uji", "Hasil"], [
    ["1", "test_biaya_menginap", "Lulus"], ["2", "test_rentang_beririsan_dianggap_bentrok", "Lulus"],
    ["3", "test_kamar_berbeda_tidak_bentrok", "Lulus"], ["4", "test_checkout_sama_dengan_checkin_baru_tidak_bentrok", "Lulus"],
    ["5", "test_status_dibatalkan_tidak_menahan_kamar", "Lulus"], ["6", "test_status_tidak_dikenal_ditolak", "Lulus"],
    ["7", "test_konversi_bolak_balik_dict", "Lulus"], ["8", "test_harga_dengan_titik_ribuan", "Lulus"],
    ["9", "test_harga_negatif_ditolak", "Lulus"], ["10", "test_harga_huruf_ditolak", "Lulus"],
    ["11", "test_tipe_tidak_peduli_huruf", "Lulus"], ["12", "test_tipe_asing_ditolak", "Lulus"],
    ["13", "test_checkout_sebelum_checkin_ditolak", "Lulus"], ["14", "test_checkout_sama_dengan_checkin_ditolak", "Lulus"],
    ["15", "test_format_tanggal_salah_ditolak", "Lulus"], ["16", "test_menginap_lebih_dari_30_malam_ditolak", "Lulus"],
    ["17", "test_nomor_kamar_pendek_ditolak", "Lulus"], ["18", "test_no_hp_terlalu_pendek_ditolak", "Lulus"],
    ["19", "test_password_pendek_ditolak", "Lulus"], ["20", "test_kode_reservasi_berlanjut", "Lulus"],
    ["21", "test_simpan_lalu_muat_kembali", "Lulus"], ["22", "test_simpan_otomatis_membuat_data_awal", "Lulus"],
    ["23", "test_file_rusak_tidak_crash", "Lulus"], ["24", "test_cari_kamar", "Lulus"],
    ["25", "test_filter_tipe", "Lulus"], ["26", "test_reservasi_aktif_untuk_kamar", "Lulus"],
    ["27", "test_okupansi", "Lulus"], ["28", "test_pendapatan_hanya_reservasi_selesai", "Lulus"],
], widths=[1, 10, 2])
p("B. Pengujian alur terminal test_alur_terminal.py (25 skenario)", bold=True)
tabel(["No", "Skenario", "Bukti pada keluaran", "Hasil"], [
    ["1", "Login gagal memberi pesan", "[GAGAL] Password salah.", "Lulus"],
    ["2", "Login benar masuk menu Admin", "MENU ADMIN", "Lulus"],
    ["3", "Tabel kamar tercetak", "baris 101 dan Standard", "Lulus"],
    ["4", "Menu admin memuat CRUD kamar", "tambah/ubah/hapus ada di menu", "Lulus"],
    ["5", "Resepsionis masuk", "MENU RESEPSIONIS", "Lulus"],
    ["6", "Resepsionis tidak melihat menu tambah kamar", "kata Tambah kamar tidak muncul", "Lulus"],
    ["7", "Resepsionis melihat menu reservasi", "Buat reservasi baru, Check-in tamu", "Lulus"],
    ["8", "Harga huruf ditolak", "Harga harus berupa angka bulat", "Lulus"],
    ["9", "Kamar baru tersimpan", "Kamar 105 ... ditambahkan", "Lulus"],
    ["10", "Hapus kamar bereservasi ditolak", "masih terikat reservasi aktif", "Lulus"],
    ["11", "Tanggal terbalik ditolak", "check-out harus setelah", "Lulus"],
    ["12", "Reservasi pertama berhasil", "berhasil dibuat", "Lulus"],
    ["13", "Reservasi bentrok ditolak", "sudah dibooking", "Lulus"],
    ["14", "Check-in berhasil", "Check-in RSV-0004 berhasil", "Lulus"],
    ["15", "Invoice menampilkan total biaya", "TOTAL BIAYA dan Rp 1.050.000", "Lulus"],
    ["16", "Check-out selesai", "Check-out RSV-0004 selesai", "Lulus"],
    ["17", "Check-in ulang ditolak", "tidak bisa check-in", "Lulus"],
    ["18", "Menu bukan angka tidak crash", "Nomor menu tidak ada, tanpa traceback", "Lulus"],
    ["19", "File rusak tidak membuat crash", "tidak ada traceback", "Lulus"],
    ["20", "File rusak dicadangkan", "berkas .rusak terbentuk", "Lulus"],
    ["21", "Rekap pendapatan tampil", "REKAP PENDAPATAN", "Lulus"],
    ["22", "Okupansi tampil", "OKUPANSI", "Lulus"],
    ["23", "Statistik per tipe tampil", "STATISTIK PER TIPE KAMAR", "Lulus"],
    ["24", "Tiga kali gagal menutup sesi", "Terlalu banyak percobaan", "Lulus"],
    ["25", "Reservasi dibatalkan", "status dibatalkan pada riwayat", "Lulus"],
], widths=[1, 5.5, 6, 1.6], size=9)

doc.add_page_break()
sub("Lampiran 4. Link Video Presentasi")
p("Link video presentasi: [ISI LINK VIDEO MAKSIMAL 10 MENIT]")
p("Video memuat identitas kelompok, judul project, cara menjalankan program, demonstrasi fitur "
  "setiap peran, dan penjelasan penerapan modul praktikum.")

out = os.path.join(BASE, "_dokumen_bantuan", "Laporan_UAS_Python_Kelompok8_SIPATEL.docx")
doc.save(out)
print("saved", out, os.path.getsize(out))
