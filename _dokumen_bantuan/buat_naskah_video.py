"""
Ubah naskah video (markdown) menjadi dokumen Word yang siap dicetak.
Dipakai agar anggota kelompok bisa membawa naskah di kertas atau ponsel.

Cara menjalankan (butuh python-docx):
    python _dokumen_bantuan/buat_naskah_video.py
"""

import re
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BASE = Path(__file__).resolve().parent
SUMBER = BASE / "05_NASKAH_DAN_PANDUAN_VIDEO.md"
TUJUAN = BASE / "Naskah_Video_SIPATEL_Kelompok8.docx"

NAVY = (0x1F, 0x35, 0x64)


def dokumen_baru():
    doc = docx.Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(2.5), Cm(2.5)
    s.left_margin, s.right_margin = Cm(2.5), Cm(2.5)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    return doc


def tambah(doc, teks, bold=False, italic=False, size=11, judul=False, after=6):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(after)
    run = par.add_run(teks)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if judul:
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run.font.color.rgb = docx.shared.RGBColor(*NAVY)
    return par


def kutipan(doc, teks):
    """Narasi diberi blok menjorok dengan latar supaya mudah dibaca saat rekam."""
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.8)
    par.paragraph_format.right_indent = Cm(0.5)
    par.paragraph_format.space_before = Pt(4)
    par.paragraph_format.space_after = Pt(10)
    par.paragraph_format.line_spacing = 1.3
    run = par.add_run(teks)
    run.italic = True
    run.font.size = Pt(12)
    return par


def blok_kode(doc, baris):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.8)
    par.paragraph_format.space_after = Pt(2)
    par.paragraph_format.line_spacing = 1.0
    run = par.add_run((baris if baris else " ").replace("`", ""))
    run.font.name = "Consolas"
    run.font.size = Pt(10)
    run.element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")


def tabel(doc, header, isi, lebar):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for i, h in enumerate(header):
        sel = t.rows[0].cells[i]
        sel.text = ""
        r = sel.paragraphs[0].add_run(h.replace("`", ""))
        r.bold = True
        r.font.size = Pt(9.5)
    for baris in isi:
        sel = t.add_row().cells
        for i, nilai in enumerate(baris):
            sel[i].text = ""
            r = sel[i].paragraphs[0].add_run(nilai.replace("`", ""))
            r.font.size = Pt(9.5)
    for row in t.rows:
        for i, w in enumerate(lebar):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def utama():
    doc = dokumen_baru()
    baris = SUMBER.read_text(encoding="utf-8").splitlines()
    tabel_aktif = []
    dalam_tabel = False
    dalam_narasi = False
    narasi = []

    def tutup_narasi():
        nonlocal narasi, dalam_narasi
        if narasi:
            kutipan(doc, " ".join(narasi).replace("> ", "").replace("`", ""))
        narasi = []
        dalam_narasi = False

    for baris_teks in baris:
        s = baris_teks.rstrip()

        if s.startswith("```"):
            tutup_narasi()
            continue
        if s.startswith("    ") or (s and s.startswith("  ") and not s.startswith("  -")):
            # blok perintah
            if s.strip():
                blok_kode(doc, s.strip())
            continue
        if s.startswith("|"):
            tutup_narasi()
            sel = [c.strip() for c in s.strip().strip("|").split("|")]
            if not dalam_tabel:
                dalam_tabel = True
                tabel_aktif = [sel]
            else:
                tabel_aktif.append(sel)
            continue
        if dalam_tabel and not s.startswith("|"):
            isi = [r for r in tabel_aktif[1:] if not all(set(c) <= set("-: ") for c in r)]
            if isi:
                lebar = [max(2, min(8, 15 // len(tabel_aktif[0])))] * len(tabel_aktif[0])
                tabel(doc, tabel_aktif[0], isi, lebar)
            dalam_tabel = False
            tabel_aktif = []

        if s.startswith("> "):
            dalam_narasi = True
            narasi.append(s[2:])
            continue
        if dalam_narasi and s.strip():
            narasi.append(s.strip())
            continue
        if dalam_narasi and not s.strip():
            tutup_narasi()
            continue

        if s.startswith("# "):
            tambah(doc, s[2:].replace("`", ""), bold=True, size=16, judul=True, after=14)
        elif s.startswith("## "):
            # Adegan tidak dipaksa mulai di halaman baru, karena satu adegan
            # boleh terdiri atas aksi lalu narasi yang menyambung.
            tambah(doc, s[3:].replace("`", ""), bold=True, size=13, after=6)
        elif s.startswith("### "):
            tambah(doc, s[4:].replace("`", ""), bold=True, size=12, after=4)
        elif s.startswith("- ") or re.match(r"^\d+\. ", s):
            par = doc.add_paragraph(style="List Bullet" if s.startswith("- ") else "List Number")
            par.paragraph_format.space_after = Pt(2)
            r = par.add_run(re.sub(r"^(- |\d+\. )", "", s).replace("`", ""))
            r.font.size = Pt(11)
        elif s.strip() == "---" or not s.strip():
            continue
        else:
            teks = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
            # Backtick hanya penanda di markdown; di dokumen cetak dibuang
            # supaya tidak mengganggu pembacaan saat rekaman.
            teks = teks.replace("`", "")
            if teks.startswith("Narasi (") or teks.startswith("Aksi"):
                tambah(doc, teks, bold=True, size=11, after=2)
            elif teks.startswith("Yang tampil") or teks.startswith("Catatan"):
                tambah(doc, teks, italic=True, size=10)
            else:
                tambah(doc, teks)

    tutup_narasi()
    if dalam_tabel and tabel_aktif:
        isi = [r for r in tabel_aktif[1:] if not all(set(c) <= set("-: ") for c in r)]
        if isi:
            tabel(doc, tabel_aktif[0], isi, [3] * len(tabel_aktif[0]))

    doc.save(TUJUAN)
    print("tersimpan:", TUJUAN)


if __name__ == "__main__":
    utama()
