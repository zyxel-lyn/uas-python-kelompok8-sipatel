# PROMPT UNTUK GEMINI NANO BANANA (jalur A: mockup visual)
# Tempel SELURUH isi berkas ini, tambahkan 1-4 gambar referensi.

---

Kamu berperan sebagai **product designer senior** yang mengerjakan dashboard
aplikasi operasional hotel. Tugasmu satu: menghasilkan **satu gambar mockup
dashboard desktop** yang terlihat dibuat oleh desainer manusia, bukan template AI.

## Ringkasan produk

**SIPATEL** adalah sistem operasional hotel untuk staf. Ada dua peran:

- **Resepsionis**: membuat reservasi, check-in, check-out, membatalkan,
  mencari kamar kosong. Ini pengguna utama.
- **Admin**: mengelola data kamar, laporan pendapatan, akun staf.

Data yang ada di sistem (pakai ini, jangan mengarang): 8 kamar dengan nomor
101 sampai 302, tiga tipe kamar (Standard, Deluxe, Suite), harga 350.000 /
500.000 / 900.000 rupiah per malam. Reservasi punya status: dipesan, check-in,
selesai, dibatalkan. Nama tamu contoh: Budi Santoso, Siti Aminah,
Dewi Lestari, Rina Resepsionis. Mata uang rupiah, ditulis `Rp 1.500.000`
dengan titik sebagai pemisah ribuan.

## Layar yang harus digambar

**Papan Kamar (Room Board) untuk Resepsionis, desktop 1440 lebar.**

Alur kerja yang harus terbaca dari gambar: resepsionis melihat kamar mana yang
kosong malam ini, mana yang sedang diisi tamu, lalu memilih satu kamar untuk
dibuatkan reservasi.

Isi wajib:

1. Sidebar kiri sempit: wordmark `SIPATEL` (huruf saja), grup menu
   `OPERASIONAL` (Papan Kamar, Antrean Reservasi, Tiba & Pulang),
   `ADMIN` (Kelola Kamar, Laporan, Akun Staf), lalu profil staf di bawah
   dengan label peran `Resepsionis`.
2. Kepala halaman: judul `Papan Kamar`, satu baris tanggal hari ini, dan
   tombol utama `Buat reservasi`.
3. **Pusat perhatian**: grid status kamar, 8 kartu kamar, tersusun 4 kolom.
   Tiap kartu berisi nomor kamar besar, tipe kamar, harga per malam, dan
   penanda status. Kartu yang sedang diisi tamu menampilkan nama tamu dan
   tanggal keluar, sehingga jelas bedanya dengan kartu kosong.
4. Panel samping kanan: ringkasan kecil `Tamu tiba hari ini` dan
   `Tamu pulang hari ini`, masing-masing beberapa baris berisi nama tamu dan
   nomor kamar.
5. Satu panel sempit `Okupansi malam ini` dengan satu angka persentase besar
   dan satu batang horizontal.

## Arahan visual (patuhi, ini bukan saran)

**Palet.** Hanya dua warna inti ditambah satu aksen.
- latar halaman `#F4F5F7`
- permukaan kartu `#FFFFFF`
- hijau identitas `#2F6B4F` untuk item menu aktif, tombol utama, dan status terisi
- hijau lembut `#E4EFE7` untuk latar status kamar kosong
- teks `#111827`, teks sekunder `#5B6472`, garis pemisah `#E2E5EA`
- **aksen tunggal: merah bata `#B4342F`**, dan hanya untuk status dibatalkan
  atau tombol hapus. Bukan untuk dekorasi.

Tidak boleh ada biru-ungu, gradasi sebagai latar, orb, glow, atau neon.

**Tipografi.** Plus Jakarta Sans. Judul halaman 26px, judul panel 15px, angka
besar 30px, isi tabel 14px, label kecil 12px. Angka uang memakai angka tabular.
Kepala halaman sengaja lebih tenang daripada angka, bukan lebih besar.

**Bentuk.** Radius panel 14px, radius input dan tombol 9px, radius badge status
6px. Shadow hanya satu level, sangat difus
(`0 1px 2px rgba(16,24,40,.04), 0 12px 32px rgba(16,24,40,.05)`). Kartu di
dalam panel memakai garis 1px, bukan shadow tambahan.

**Kepadatan.** Ini layar kerja, bukan halaman pemasaran. Tinggi baris kartu
kamar rapat, jarak antar-kartu 12px, padding panel 24px. Whitespace dipakai
untuk memisahkan kelompok, bukan untuk mengesankan kekosongan.

**Status sebagai label, bukan blok warna.** Status kamar dan reservasi memakai
badge kecil bertepi dengan latar lembut dan teks gelap, bukan pil warna jenuh.

**Mood.** Tenang, rapi, terasa seperti alat kerja profesional yang dipakai
setiap hari. Sedikit hangat, tidak dingin, tidak futuristik.

## Larangan keras (mockup seperti ini langsung ditolak)

- Gradasi biru ke ungu, latar gelap neon, glow, atau efek kaca di mana-mana.
- Latar berupa grid, garis blueprint, atau pola titik.
- Teks bahasa Inggris, lorem ipsum, atau angka karangan seperti `$912,120`,
  `12,120 bookings`, `99.9% uptime`.
- Tanda pisah panjang karakter dalam teks apa pun.
- Tombol tanpa label, ikon sapu-bersih ala pustaka ikon populer, ikon
  kilat/berlian/robot/percikan.
- Kartu fitur kembar, bento grid, "How It Works" tiga langkah, logo
  "trusted by", angka testimoni.
- Foto orang, ilustrasi 3D, blob, atau avatar wajah.
- Banner promo, harga paket, atau apa pun yang berbau halaman jualan.

## Yang harus terlihat jelas

- **Satu** elemen paling penting di layar: grid status kamar. Semua elemen lain
  jelas lebih tunduk padanya.
- Satu aksen warna yang dipakai hemat.
- Satu motif identitas yang berulang: garis tipis 2px berwarna hijau
  identitas di tepi atas kartu kamar yang sedang diisi tamu. Ini satu-satunya
  penanda tepi yang diizinkan.
- Hierarki angka yang tegas: nomor kamar dan persentase okupansi paling besar,
  label paling kecil dan berwarna abu.

## Output

Satu gambar tunggal, rasio 16:10, tampak depan tanpa perspektif miring,
tanpa tangan atau perangkat. Semua teks dalam bahasa Indonesia dan terbaca
tajam. Tidak ada teks yang keluar dari kartunya.

Sertakan juga satu paragraf pendek berisi alasan keputusan visual utama:
mengapa hijau ini, mengapa grid kartu kamar, dan mengapa aksen merah dibatasi.
