/*
 * app.js: antarmuka SIPATEL di peramban.
 *
 * Prinsip: lapisan ini hanya menampilkan dan mengirim permintaan. Aturan
 * bisnis (bentrok tanggal, biaya, status) seluruhnya dihitung di server
 * melalui layanan.py, sehingga terminal dan web tidak bisa berbeda aturan.
 *
 * Tidak ada framework, tidak ada CDN. Semua elemen yang tampil berasal dari
 * data server, bukan angka karangan.
 */
(function () {
  "use strict";

  const CSRF = window.SIPATEL_CSRF || "";

  const state = {
    pengguna: { username: "publik", peran: "publik" },
    kamar: [],
    reservasi: [],
    okupansi: null,
    laporanTipe: [],
    laporanBulan: [],
    totalPendapatan: "Rp 0",
    ringkasan: { kamar: 0, reservasi: 0, staf: 0 },
    akun: [],
    layar: "papan-kamar",
    filterKamar: "semua",
    filterReservasi: "semua",
    cariReservasi: "",
    memuat: false,
    galat: "",
    feedback: null,
    invoiceKode: "",
    kamarTersunting: "",
    draf: { kamar: "", tamu: "", noHp: "", checkin: "", checkout: "" },
    fokusTerakhir: null,
    aksiKonfirmasi: null,
    infoServer: ""
  };

  const el = (id) => document.getElementById(id);

  // ------------------------------------------------------------------
  // Utilitas
  // ------------------------------------------------------------------
  function esc(value) {
    return String(value === null || value === undefined ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function labelPeran(peran) {
    if (peran === "admin") return "Admin";
    if (peran === "resepsionis") return "Resepsionis";
    return "Belum masuk";
  }

  function sudahMasuk() {
    return state.pengguna.peran === "admin" || state.pengguna.peran === "resepsionis";
  }

  function isoHariIni(geserHari) {
    const d = new Date();
    d.setDate(d.getDate() + (geserHari || 0));
    return d.toISOString().slice(0, 10);
  }

  function tanggalTeks(iso) {
    if (!iso) return "Belum dipilih";
    const bagian = iso.split("-");
    if (bagian.length !== 3) return iso;
    const bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
    return Number(bagian[2]) + " " + bulan[Number(bagian[1]) - 1] + " " + bagian[0];
  }

  function rupiah(nilai) {
    const angka = Math.round(Number(nilai) || 0);
    return "Rp " + angka.toLocaleString("id-ID");
  }

  function malamAntara(masuk, keluar) {
    if (!masuk || !keluar) return 0;
    const a = new Date(masuk + "T00:00:00");
    const b = new Date(keluar + "T00:00:00");
    if (Number.isNaN(a.getTime()) || Number.isNaN(b.getTime())) return 0;
    return Math.round((b - a) / 86400000);
  }

  function kamarBerdasarkanNomor(nomor) {
    return state.kamar.find((k) => k.nomor === nomor) || null;
  }

  function reservasiBerdasarkanKode(kode) {
    return state.reservasi.find((r) => r.kode === kode) || null;
  }

  // ------------------------------------------------------------------
  // Komunikasi server
  // ------------------------------------------------------------------
  async function ambil(alamat, opsi) {
    const konfigurasi = Object.assign({ headers: { "Accept": "application/json" } }, opsi || {});
    const respons = await fetch(alamat, konfigurasi);
    let data;
    try {
      data = await respons.json();
    } catch (error) {
      throw new Error("Jawaban server tidak dapat dibaca.");
    }
    return data;
  }

  async function kirim(alamat, isi) {
    const data = await ambil(alamat, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(Object.assign({ csrf: CSRF }, isi || {}))
    });
    return data;
  }

  async function muatState(pertahankanFeedback) {
    state.memuat = !pertahankanFeedback;
    if (!pertahankanFeedback) render();
    try {
      const respons = await fetch("/api/state", { headers: { "Accept": "application/json" } });
      if (respons.status === 401) {
        state.memuat = false;
        tampilkanAplikasi(false);
        beriPesan("Sesi berakhir. Silakan masuk kembali.", "peringatan");
        return;
      }
      const data = await respons.json();
      if (!data.ok) throw new Error(data.pesan || "Data gagal dimuat.");
      state.pengguna = data.pengguna;
      state.kamar = data.kamar;
      state.reservasi = data.reservasi;
      state.okupansi = data.okupansi;
      state.laporanTipe = data.laporan_tipe;
      state.laporanBulan = data.laporan_bulan;
      state.totalPendapatan = data.total_pendapatan_teks;
      state.ringkasan = data.ringkasan;
      state.galat = "";
      state.memuat = false;
      el("topbar-tanggal").textContent = "Data dimuat " + new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" });
      if (!state.draf.kamar && state.kamar.length) {
        const pertama = state.kamar.find((k) => k.status === "tersedia");
        state.draf.kamar = pertama ? pertama.nomor : state.kamar[0].nomor;
      }
      if (!state.draf.checkin) {
        state.draf.checkin = isoHariIni(1);
        state.draf.checkout = isoHariIni(3);
      }
      if (!state.invoiceKode && state.reservasi.length) {
        state.invoiceKode = state.reservasi[0].kode;
      }
      if (!state.kamarTersunting && state.kamar.length) {
        state.kamarTersunting = state.kamar[0].nomor;
      }
    } catch (error) {
      state.memuat = false;
      state.galat = String(error.message || error);
    }
    render();
  }

  // ------------------------------------------------------------------
  // Umpan balik dan dialog
  // ------------------------------------------------------------------
  function beriPesan(pesan, tone) {
    state.feedback = { pesan: pesan, tone: tone || "utama" };
    renderFeedback();
  }

  function hapusPesan() {
    state.feedback = null;
    renderFeedback();
  }

  function renderFeedback() {
    const wadah = el("feedback-container");
    if (!state.feedback) {
      wadah.innerHTML = "";
      return;
    }
    const nada = state.feedback.tone === "bahaya" ? "danger" : state.feedback.tone === "peringatan" ? "warning" : "primary";
    wadah.innerHTML =
      '<div class="feedback-bar" data-tone="' + nada + '" role="status">' +
        "<span>" + esc(state.feedback.pesan) + "</span>" +
        '<div class="feedback-actions">' +
          '<button type="button" id="btn-fb-tutup" class="btn btn-compact" aria-label="Tutup pemberitahuan">Tutup</button>' +
        "</div>" +
      "</div>";
    el("btn-fb-tutup").addEventListener("click", hapusPesan);
  }

  function bukaKonfirmasi(opsi) {
    state.fokusTerakhir = document.activeElement;
    state.aksiKonfirmasi = opsi.onConfirm;
    el("confirm-title").textContent = opsi.judul;
    el("confirm-message").textContent = opsi.pesan;
    el("btn-confirm-ok").textContent = opsi.label;
    el("btn-confirm-ok").className = opsi.utama ? "btn btn-primary" : "btn btn-danger-solid";
    el("confirm-overlay").hidden = false;
    el("btn-confirm-cancel").focus();
  }

  function tutupKonfirmasi() {
    if (el("confirm-overlay").hidden) return;
    el("confirm-overlay").hidden = true;
    state.aksiKonfirmasi = null;
    if (state.fokusTerakhir && state.fokusTerakhir.isConnected) {
      state.fokusTerakhir.focus();
    }
    state.fokusTerakhir = null;
  }

  // ------------------------------------------------------------------
  // Navigasi
  // ------------------------------------------------------------------
  const MENU = {
    umum: [
      { id: "papan-kamar", label: "Papan Kamar", ikon: "kamar" },
      { id: "antrean", label: "Antrean Reservasi", ikon: "daftar" },
      { id: "buat-reservasi", label: "Buat Reservasi", ikon: "tambah" },
      { id: "invoice", label: "Invoice", ikon: "kertas" }
    ],
    admin: [
      { id: "kelola-kamar", label: "Kelola Kamar", ikon: "kamar" },
      { id: "laporan", label: "Laporan", ikon: "grafik" },
      { id: "akun-staf", label: "Akun Staf", ikon: "orang" }
    ]
  };

  const IKON = {
    kamar: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M3 8.5h14M5.5 8.5V15M14.5 8.5V15M3 15h14M10 3.5v5M8 5l2-1.5L12 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    daftar: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 5h12M4 10h12M4 15h8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    tambah: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M10 4v12M4 10h12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    kertas: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M5 3h7l3 3v11H5V3z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8 10h4M8 13.5h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    grafik: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 16V10M10 16V5M16 16V8M2.5 16.5h15" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    orang: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" aria-hidden="true"><circle cx="10" cy="7" r="3" stroke="currentColor" stroke-width="1.8"/><path d="M4 16.5c0-3 2.7-4.5 6-4.5s6 1.5 6 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
  };

  function layarTersedia() {
    const daftar = MENU.umum.slice();
    if (state.pengguna.peran === "admin") {
      return daftar.concat(MENU.admin);
    }
    return daftar;
  }

  function menuBoleh(id) {
    return layarTersedia().some((m) => m.id === id);
  }

  function pindah(nama) {
    if (!menuBoleh(nama)) return;
    state.layar = nama;
    hapusPesan();
    tutupLaci();
    render();
  }

  function renderSidebar() {
    const daftar = layarTersedia();
    const grup = [
      { nama: "Operasional", item: daftar.filter((m) => MENU.umum.some((u) => u.id === m.id)) },
      { nama: "Administrasi", item: daftar.filter((m) => !MENU.umum.some((u) => u.id === m.id)) }
    ];

    let html = "";
    grup.forEach((g) => {
      if (!g.item.length) return;
      html += '<div><p class="sidebar-group-label">' + esc(g.nama) + '</p><ul class="nav-list">';
      g.item.forEach((m) => {
        const aktif = state.layar === m.id ? ' aria-current="page"' : "";
        html +=
          "<li>" +
            '<button type="button" class="nav-btn" data-nav="' + esc(m.id) + '"' + aktif + ">" +
              (IKON[m.ikon] || "") +
              "<span>" + esc(m.label) + "</span>" +
            "</button>" +
          "</li>";
      });
      html += "</ul></div>";
    });
    el("sidebar-nav").innerHTML = html;
    el("sidebar-nav").querySelectorAll("[data-nav]").forEach((btn) => {
      btn.addEventListener("click", () => pindah(btn.getAttribute("data-nav")));
    });
  }

  function renderKepala() {
    const peran = state.pengguna.peran;
    const nama = state.pengguna.nama || "";
    const masuk = peran === "admin" || peran === "resepsionis";
    el("staff-avatar").textContent = masuk ? inisial(nama) : "?";
    el("staff-name").textContent = masuk ? nama : "Belum masuk";
    el("staff-role").textContent = labelPeran(peran);
    el("topbar-role-info").textContent = masuk
      ? "Staf aktif: " + nama + " (" + labelPeran(peran) + ")"
      : "Belum ada staf yang masuk";
  }

  function inisial(nama) {
    return String(nama || "?")
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((kata) => kata[0].toUpperCase())
      .join("");
  }

  function tutupLaci() {
    el("sidebar").classList.remove("is-open");
    el("sidebar-backdrop").hidden = true;
    el("btn-open-sidebar").setAttribute("aria-expanded", "false");
  }

  function bukaLaci() {
    el("sidebar").classList.add("is-open");
    el("sidebar-backdrop").hidden = false;
    el("btn-open-sidebar").setAttribute("aria-expanded", "true");
    el("btn-close-sidebar").focus();
  }

  // ------------------------------------------------------------------
  // Render kerangka
  // ------------------------------------------------------------------
  function render() {
    const layarAktif = layarTersedia()[0].id;
    if (!menuBoleh(state.layar)) {
      state.layar = layarAktif;
    }

    renderKepala();
    renderSidebar();
    renderFeedback();

    const akar = el("screen-root");

    if (state.galat) {
      akar.innerHTML =
        '<div class="empty-state">' +
          '<h1 class="page-title">Data belum dapat dimuat</h1>' +
          "<p>" + esc(state.galat) + "</p>" +
          '<button type="button" id="btn-muat-ulang" class="btn btn-primary">Muat ulang data</button>' +
        "</div>";
      el("btn-muat-ulang").addEventListener("click", () => muatState());
      return;
    }

    if (state.memuat) {
      akar.innerHTML =
        '<div class="panel">' +
          '<p class="small-label" style="margin:0 0 12px 0;">Memuat data kamar dan reservasi</p>' +
          '<span class="skeleton-bar" style="width: 60%;"></span>' +
          '<div style="height:12px"></div>' +
          '<span class="skeleton-bar" style="width: 40%;"></span>' +
        "</div>";
      return;
    }

    if (state.layar === "papan-kamar") renderPapanKamar(akar);
    else if (state.layar === "antrean") renderAntrean(akar);
    else if (state.layar === "buat-reservasi") renderFormReservasi(akar);
    else if (state.layar === "invoice") renderInvoice(akar);
    else if (state.layar === "kelola-kamar") renderKelolaKamar(akar);
    else if (state.layar === "laporan") renderLaporan(akar);
    else if (state.layar === "akun-staf") renderAkunStaf(akar);
  }

  // ------------------------------------------------------------------
  // Layar: Papan Kamar
  // ------------------------------------------------------------------
  function renderPapanKamar(akar) {
    const occ = state.okupansi || { total: 0, tersedia: 0, terisi: 0, dipesan: 0, maintenance: 0, persen_teks: "0" };
    const filter = [
      { id: "semua", label: "Semua (" + occ.total + ")" },
      { id: "tersedia", label: "Tersedia (" + occ.tersedia + ")" },
      { id: "checkin", label: "Terisi (" + occ.terisi + ")" },
      { id: "dipesan", label: "Dipesan (" + occ.dipesan + ")" },
      { id: "maintenance", label: "Maintenance (" + occ.maintenance + ")" }
    ];

    const daftar = state.kamar.filter((k) => state.filterKamar === "semua" || k.status_live === state.filterKamar);

    let chip = "";
    filter.forEach((f) => {
      chip += '<button type="button" class="filter-btn" data-filter-kamar="' + f.id + '" aria-pressed="' + (state.filterKamar === f.id) + '">' + esc(f.label) + "</button>";
    });

    let isi;
    if (!daftar.length) {
      isi =
        '<div class="empty-state">' +
          "<h2 class=\"panel-title\">Tidak ada kamar dengan status ini</h2>" +
          "<p>Semua kamar sedang berada pada status lain. Tampilkan seluruh unit untuk melihat kondisi terkini.</p>" +
          '<button type="button" id="btn-semua-kamar" class="btn btn-primary">Tampilkan semua kamar</button>' +
        "</div>";
    } else {
      isi = '<div class="room-grid">';
      daftar.forEach((k) => {
        const kelas = k.status_live === "checkin" ? " is-occupied" : "";
        let catatan = "Siap ditempati";
        if (k.status_live === "checkin") catatan = "Tamu: <strong>" + esc(k.tamu) + "</strong> sampai " + esc(tanggalTeks(k.checkout));
        else if (k.status_live === "dipesan") catatan = "Menunggu: <strong>" + esc(k.tamu) + "</strong> pada " + esc(tanggalTeks(k.checkout));
        else if (k.status_live === "maintenance") catatan = "Unit sedang diperbaiki";

        isi +=
          '<button type="button" class="room-card' + kelas + '" data-room="' + esc(k.nomor) + '" aria-label="Detail kamar ' + esc(k.nomor) + ', status ' + esc(k.status_label) + '">' +
            '<div class="room-card-top">' +
              '<span class="room-number">' + esc(k.nomor) + "</span>" +
              '<span class="badge badge-' + esc(k.status_live) + '">' + esc(k.status_label) + "</span>" +
            "</div>" +
            '<div class="room-meta">' +
              '<span class="room-type">' + esc(k.tipe) + "</span>" +
              '<span class="room-price">' + esc(k.harga_teks) + " / malam, " + esc(k.kapasitas) + " orang</span>" +
            "</div>" +
            '<div class="room-foot">' + catatan + "</div>" +
          "</button>";
      });
      isi += "</div>";
    }

    const bolehBuat = state.pengguna.peran === "admin" || state.pengguna.peran === "resepsionis";

    akar.innerHTML =
      '<div class="screen-header">' +
        "<div>" +
          '<h1 class="page-title">Papan Kamar</h1>' +
          '<p class="screen-subtitle">Status unit hari ini disusun dari reservasi aktif, bukan dari kolom status manual.</p>' +
        "</div>" +
        (bolehBuat ? '<button type="button" id="btn-baru" class="btn btn-primary">Buat reservasi</button>' : "") +
      "</div>" +
      '<div class="filter-bar" role="group" aria-label="Saring status kamar">' + chip + "</div>" +
      '<div class="board-layout">' +
        '<section class="panel" aria-label="Daftar unit kamar">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Unit Kamar (' + state.kamar.length + " unit)</h2>" +
          isi +
        "</section>" +
        '<aside class="panel occupancy-panel" aria-label="Ringkasan okupansi hari ini">' +
          "<div>" +
            '<h2 class="panel-title">Okupansi Hari Ini</h2>' +
            '<p class="small-label" style="margin:4px 0 0 0;">Dihitung dari kamar yang sedang diisi tamu</p>' +
          "</div>" +
          "<div>" +
            '<p class="big-number">' + esc(occ.persen_teks) + "%</p>" +
            '<p class="small-label" style="margin:6px 0 0 0;">' + esc(occ.terisi) + " dari " + esc(occ.total) + " kamar terisi</p>" +
          "</div>" +
          '<div class="occupancy-bar-track" aria-hidden="true"><div class="occupancy-bar-fill" style="width:' + esc(occ.persen) + '%;"></div></div>' +
          '<dl class="summary-rows">' +
            '<div class="summary-row"><dt>Siap dijual</dt><dd>' + esc(occ.tersedia) + " unit</dd></div>" +
            '<div class="summary-row"><dt>Terisi tamu</dt><dd>' + esc(occ.terisi) + " unit</dd></div>" +
            '<div class="summary-row"><dt>Menunggu kedatangan</dt><dd>' + esc(occ.dipesan) + " unit</dd></div>" +
            '<div class="summary-row"><dt>Maintenance</dt><dd>' + esc(occ.maintenance) + " unit</dd></div>" +
          "</dl>" +
        "</aside>" +
      "</div>";

    if (bolehBuat) {
      el("btn-baru").addEventListener("click", () => pindah("buat-reservasi"));
    }
    akar.querySelectorAll("[data-filter-kamar]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.filterKamar = btn.getAttribute("data-filter-kamar");
        render();
      });
    });
    const btnSemua = el("btn-semua-kamar");
    if (btnSemua) {
      btnSemua.addEventListener("click", () => {
        state.filterKamar = "semua";
        render();
      });
    }
    akar.querySelectorAll("[data-room]").forEach((kartu) => {
      kartu.addEventListener("click", () => bukaDetailKamar(kartu.getAttribute("data-room"), kartu));
    });
  }

  // ------------------------------------------------------------------
  // Panel detail kamar
  // ------------------------------------------------------------------
  function bukaDetailKamar(nomor, pemicu) {
    const kamar = kamarBerdasarkanNomor(nomor);
    if (!kamar) return;
    state.fokusTerakhir = pemicu || document.activeElement;
    el("drawer-title").textContent = "Kamar " + kamar.nomor + " (" + kamar.tipe + ")";

    const reservasi = kamar.kode_reservasi ? reservasiBerdasarkanKode(kamar.kode_reservasi) : null;
    let blokReservasi = '<p class="small-label" style="margin:0;">Tidak ada tamu aktif pada unit ini.</p>';
    let aksi = "";

    if (reservasi) {
      blokReservasi =
        '<div class="subcard">' +
          '<p class="panel-title" style="margin-bottom:10px;">Reservasi aktif</p>' +
          '<dl class="summary-rows">' +
            '<div class="summary-row"><dt>Kode</dt><dd class="tabular">' + esc(reservasi.kode) + "</dd></div>" +
            '<div class="summary-row"><dt>Tamu</dt><dd>' + esc(reservasi.tamu) + "</dd></div>" +
            '<div class="summary-row"><dt>Jadwal</dt><dd class="tabular">' + esc(reservasi.checkin_teks) + " sampai " + esc(reservasi.checkout_teks) + "</dd></div>" +
            '<div class="summary-row"><dt>Lama</dt><dd class="tabular">' + esc(reservasi.malam) + " malam</dd></div>" +
            '<div class="summary-row"><dt>Total</dt><dd class="tabular">' + esc(reservasi.total_teks) + "</dd></div>" +
          "</dl>" +
        "</div>";

      if (reservasi.status === "checkin") {
        aksi = '<button type="button" id="drawer-invoice" class="btn btn-primary" style="width:100%;">Buka invoice</button>';
      } else if (reservasi.status === "dipesan") {
        aksi = '<button type="button" id="drawer-checkin" class="btn btn-primary" style="width:100%;">Proses check-in</button>';
      }
    } else if (kamar.status_live === "tersedia" && (state.pengguna.peran === "admin" || state.pengguna.peran === "resepsionis")) {
      aksi = '<button type="button" id="drawer-buat" class="btn btn-primary" style="width:100%;">Buat reservasi unit ini</button>';
    } else {
      aksi = '<button type="button" class="btn" disabled style="width:100%;">Unit tidak dapat dibooking</button>';
    }

    el("drawer-body").innerHTML =
      '<div style="display:flex;flex-direction:column;gap:16px;">' +
        '<div><span class="badge badge-' + esc(kamar.status_live) + '">' + esc(kamar.status_label) + "</span></div>" +
        '<dl class="summary-rows">' +
          '<div class="summary-row"><dt>Nomor</dt><dd class="tabular">' + esc(kamar.nomor) + "</dd></div>" +
          '<div class="summary-row"><dt>Tipe</dt><dd>' + esc(kamar.tipe) + "</dd></div>" +
          '<div class="summary-row"><dt>Tarif</dt><dd class="tabular">' + esc(kamar.harga_teks) + " / malam</dd></div>" +
          '<div class="summary-row"><dt>Kapasitas</dt><dd class="tabular">' + esc(kamar.kapasitas) + " orang</dd></div>" +
        "</dl>" +
        blokReservasi +
        aksi +
      "</div>";

    const btnBuat = el("drawer-buat");
    if (btnBuat) {
      btnBuat.addEventListener("click", () => {
        state.draf.kamar = kamar.nomor;
        tutupDetailKamar();
        pindah("buat-reservasi");
      });
    }
    const btnCheckin = el("drawer-checkin");
    if (btnCheckin && reservasi) {
      btnCheckin.addEventListener("click", async () => {
        const jawab = await kirim("/api/reservasi/checkin", { kode: reservasi.kode });
        tutupDetailKamar();
        if (jawab.ok) beriPesan(jawab.pesan, "utama");
        else beriPesan(jawab.pesan || "Check-in gagal.", "bahaya");
        muatState(true);
      });
    }
    const btnInvoice = el("drawer-invoice");
    if (btnInvoice && reservasi) {
      btnInvoice.addEventListener("click", () => {
        state.invoiceKode = reservasi.kode;
        tutupDetailKamar();
        pindah("invoice");
      });
    }

    el("room-drawer-overlay").hidden = false;
    el("btn-close-drawer").focus();
  }

  function tutupDetailKamar() {
    if (el("room-drawer-overlay").hidden) return;
    el("room-drawer-overlay").hidden = true;
    if (state.fokusTerakhir && state.fokusTerakhir.isConnected) state.fokusTerakhir.focus();
    state.fokusTerakhir = null;
  }

  // ------------------------------------------------------------------
  // Layar: Antrean Reservasi
  // ------------------------------------------------------------------
  const LABEL_STATUS = { dipesan: "Dipesan", checkin: "Check-in", selesai: "Selesai", dibatalkan: "Dibatalkan" };

  function renderAntrean(akar) {
    const cari = state.cariReservasi.trim().toLowerCase();
    const daftar = state.reservasi.filter((r) => {
      const cocokStatus = state.filterReservasi === "semua" || r.status === state.filterReservasi;
      const cocokCari = !cari ||
        r.kode.toLowerCase().indexOf(cari) !== -1 ||
        r.tamu.toLowerCase().indexOf(cari) !== -1 ||
        r.kamar.toLowerCase().indexOf(cari) !== -1;
      return cocokStatus && cocokCari;
    });

    const bisaUbah = state.pengguna.peran === "admin" || state.pengguna.peran === "resepsionis";

    let opsi = "";
    [["semua", "Semua status"], ["dipesan", "Dipesan"], ["checkin", "Check-in"], ["selesai", "Selesai"], ["dibatalkan", "Dibatalkan"]]
      .forEach((pasangan) => {
        opsi += '<option value="' + pasangan[0] + '"' + (state.filterReservasi === pasangan[0] ? " selected" : "") + ">" + pasangan[1] + "</option>";
      });

    let isiTabel;
    if (!daftar.length) {
      isiTabel =
        '<div class="empty-state">' +
          '<h2 class="panel-title">Belum ada reservasi yang cocok</h2>' +
          "<p>Tidak ada data untuk saringan atau kata kunci ini. Atur ulang saringan, atau catat reservasi baru untuk tamu yang datang.</p>" +
          '<div style="display:flex;flex-wrap:wrap;gap:10px;">' +
            '<button type="button" id="btn-reset-antrean" class="btn">Atur ulang saringan</button>' +
            (bisaUbah ? '<button type="button" id="btn-antrean-baru" class="btn btn-primary">Buat reservasi</button>' : "") +
          "</div>" +
        "</div>";
    } else {
      let baris = "";
      daftar.forEach((r) => {
        let aksi = "";
        if (bisaUbah) {
          if (r.status === "dipesan") {
            aksi =
              '<button type="button" class="btn btn-primary btn-compact" data-checkin="' + esc(r.kode) + '">Proses check-in</button>' +
              '<button type="button" class="btn btn-danger btn-compact" data-batal="' + esc(r.kode) + '">Batalkan</button>';
          } else if (r.status === "checkin") {
            aksi = '<button type="button" class="btn btn-primary btn-compact" data-checkout="' + esc(r.kode) + '">Proses check-out</button>';
          } else if (r.status === "selesai") {
            aksi = '<button type="button" class="btn btn-compact" data-invoice="' + esc(r.kode) + '">Lihat invoice</button>';
          } else {
            aksi = '<button type="button" class="btn btn-compact" disabled>Tidak ada tindakan</button>';
          }
        } else {
          aksi = '<button type="button" class="btn btn-compact" disabled>Masuk sebagai staf</button>';
        }

        baris +=
          "<tr>" +
            '<td data-label="Kode" class="tabular"><strong>' + esc(r.kode) + "</strong></td>" +
            '<td data-label="Tamu">' + esc(r.tamu) + "</td>" +
            '<td data-label="Kamar" class="tabular">' + esc(r.kamar) + " (" + esc(r.tipe) + ")</td>" +
            '<td data-label="Jadwal" class="tabular">' + esc(r.checkin_teks) + " sampai " + esc(r.checkout_teks) +
              '<br><span class="small-label">' + esc(r.malam) + " malam</span></td>" +
            '<td data-label="Total" class="tabular align-right">' + esc(r.total_teks) + "</td>" +
            '<td data-label="Status"><span class="badge badge-' + esc(r.status) + '">' + esc(LABEL_STATUS[r.status] || r.status) + "</span></td>" +
            '<td data-label="Aksi" class="actions-cell"><div class="row-actions">' + aksi + "</div></td>" +
          "</tr>";
      });

      isiTabel =
        '<table class="data-table">' +
          "<thead><tr>" +
            '<th scope="col">Kode</th><th scope="col">Tamu</th><th scope="col">Kamar</th>' +
            '<th scope="col">Jadwal</th><th scope="col" class="align-right">Total</th>' +
            '<th scope="col">Status</th><th scope="col" class="align-right">Tindakan</th>' +
          "</tr></thead>" +
          "<tbody>" + baris + "</tbody>" +
        "</table>";
    }

    akar.innerHTML =
      '<div class="screen-header">' +
        "<div>" +
          '<h1 class="page-title">Antrean Reservasi</h1>' +
          '<p class="screen-subtitle">Seluruh reservasi dari terminal dan peramban tampil di sini.</p>' +
        "</div>" +
        (bisaUbah ? '<button type="button" id="btn-antrean-baru-atas" class="btn btn-primary">Buat reservasi</button>' : "") +
      "</div>" +
      '<section class="panel" aria-label="Tabel reservasi">' +
        '<div class="table-toolbar">' +
          '<div class="table-toolbar-left">' +
            '<div class="field" style="flex:1 1 220px;">' +
              '<label for="cari-reservasi">Cari kode, nama tamu, atau kamar</label>' +
              '<input id="cari-reservasi" type="search" class="input" placeholder="Contoh: RSV-0001 atau Budi" value="' + esc(state.cariReservasi) + '">' +
            "</div>" +
            '<div class="field" style="min-width:190px;">' +
              '<label for="filter-reservasi">Saring status</label>' +
              '<select id="filter-reservasi" class="select">' + opsi + "</select>" +
            "</div>" +
          "</div>" +
          '<button type="button" id="btn-segarkan" class="btn">Muat ulang data</button>' +
        "</div>" +
        isiTabel +
      "</section>";

    const tombolBaru = el("btn-antrean-baru-atas");
    if (tombolBaru) tombolBaru.addEventListener("click", () => pindah("buat-reservasi"));

    el("btn-segarkan").addEventListener("click", () => muatState());

    const inputCari = el("cari-reservasi");
    inputCari.addEventListener("input", () => {
      state.cariReservasi = inputCari.value;
      render();
      const ulang = el("cari-reservasi");
      ulang.focus();
      ulang.setSelectionRange(ulang.value.length, ulang.value.length);
    });

    el("filter-reservasi").addEventListener("change", (event) => {
      state.filterReservasi = event.target.value;
      render();
    });

    const btnReset = el("btn-reset-antrean");
    if (btnReset) {
      btnReset.addEventListener("click", () => {
        state.filterReservasi = "semua";
        state.cariReservasi = "";
        render();
      });
    }
    const btnEmptyBaru = el("btn-antrean-baru");
    if (btnEmptyBaru) btnEmptyBaru.addEventListener("click", () => pindah("buat-reservasi"));

    akar.querySelectorAll("[data-checkin]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const jawab = await kirim("/api/reservasi/checkin", { kode: btn.getAttribute("data-checkin") });
        beriPesan(jawab.ok ? jawab.pesan : (jawab.pesan || "Check-in gagal."), jawab.ok ? "utama" : "bahaya");
        muatState(true);
      });
    });

    akar.querySelectorAll("[data-checkout]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const kode = btn.getAttribute("data-checkout");
        const r = reservasiBerdasarkanKode(kode);
        bukaKonfirmasi({
          judul: "Selesaikan check-out " + kode + "?",
          pesan: "Tamu " + r.tamu + " di kamar " + r.kamar + " akan ditandai selesai dengan total " + r.total_teks + ".",
          label: "Proses check-out",
          utama: true,
          onConfirm: async () => {
            const jawab = await kirim("/api/reservasi/checkout", { kode: kode });
            beriPesan(jawab.ok ? jawab.pesan : (jawab.pesan || "Check-out gagal."), jawab.ok ? "utama" : "bahaya");
            if (jawab.ok) state.invoiceKode = kode;
            muatState(true);
          }
        });
      });
    });

    akar.querySelectorAll("[data-batal]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const kode = btn.getAttribute("data-batal");
        const r = reservasiBerdasarkanKode(kode);
        bukaKonfirmasi({
          judul: "Batalkan " + kode + "?",
          pesan: "Reservasi atas nama " + r.tamu + " untuk kamar " + r.kamar + " akan dibatalkan dan unitnya kembali bisa dipesan.",
          label: "Batalkan reservasi",
          utama: false,
          onConfirm: async () => {
            const jawab = await kirim("/api/reservasi/batal", { kode: kode });
            beriPesan(jawab.ok ? jawab.pesan : (jawab.pesan || "Pembatalan gagal."), jawab.ok ? "peringatan" : "bahaya");
            muatState(true);
          }
        });
      });
    });

    akar.querySelectorAll("[data-invoice]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.invoiceKode = btn.getAttribute("data-invoice");
        pindah("invoice");
      });
    });
  }

  // ------------------------------------------------------------------
  // Layar: Buat Reservasi
  // ------------------------------------------------------------------
  function renderFormReservasi(akar) {
    const bisaUbah = state.pengguna.peran === "admin" || state.pengguna.peran === "resepsionis";
    if (!bisaUbah) {
      akar.innerHTML =
        '<div class="screen-header"><h1 class="page-title">Buat Reservasi</h1></div>' +
        '<div class="empty-state">' +
          '<h2 class="panel-title">Perlu masuk sebagai staf</h2>' +
          "<p>Pembuatan reservasi hanya untuk Resepsionis atau Admin. Keluar dari peran publik melalui tombol di sidebar kiri.</p>" +
        "</div>";
      return;
    }

    const pilihan = state.kamar.filter((k) => k.status === "tersedia");
    if (pilihan.length && !pilihan.some((k) => k.nomor === state.draf.kamar)) {
      state.draf.kamar = pilihan[0].nomor;
    }

    let opsiKamar = "";
    pilihan.forEach((k) => {
      opsiKamar += '<option value="' + esc(k.nomor) + '"' + (state.draf.kamar === k.nomor ? " selected" : "") + ">" +
        "Kamar " + esc(k.nomor) + " (" + esc(k.tipe) + ", " + esc(k.harga_teks) + " / malam)" +
      "</option>";
    });

    akar.innerHTML =
      '<div class="screen-header"><div>' +
        '<h1 class="page-title">Buat Reservasi</h1>' +
        '<p class="screen-subtitle">Angka biaya dihitung oleh server, sama persis dengan perhitungan di terminal.</p>' +
      "</div></div>" +
      '<div class="split-layout">' +
        '<section class="panel" aria-label="Formulir reservasi">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Data tamu dan jadwal</h2>' +
          '<form id="form-reservasi" novalidate>' +
            '<div class="form-grid">' +
              '<div class="field span-2">' +
                '<label for="f-kamar">Unit kamar yang dijual</label>' +
                '<select id="f-kamar" class="select">' + (opsiKamar || '<option value="">Tidak ada kamar tersedia</option>') + "</select>" +
              "</div>" +
              '<div class="field span-2">' +
                '<label for="f-tamu">Nama tamu</label>' +
                '<input id="f-tamu" type="text" class="input" placeholder="Nama lengkap sesuai identitas" value="' + esc(state.draf.tamu) + '" aria-describedby="galat-tamu">' +
                '<p id="galat-tamu" class="form-error" role="alert"></p>' +
              "</div>" +
              '<div class="field span-2">' +
                '<label for="f-hp">Nomor HP tamu</label>' +
                '<input id="f-hp" type="tel" class="input tabular" placeholder="08xxxxxxxxxx" value="' + esc(state.draf.noHp) + '">' +
              "</div>" +
              '<div class="field">' +
                '<label for="f-checkin">Tanggal check-in</label>' +
                '<input id="f-checkin" type="date" class="input tabular" value="' + esc(state.draf.checkin) + '" aria-describedby="galat-tanggal">' +
              "</div>" +
              '<div class="field">' +
                '<label for="f-checkout">Tanggal check-out</label>' +
                '<input id="f-checkout" type="date" class="input tabular" value="' + esc(state.draf.checkout) + '" aria-describedby="galat-tanggal">' +
              "</div>" +
              '<div class="field span-2"><p id="galat-tanggal" class="form-error" role="alert"></p></div>' +
            "</div>" +
            '<div class="form-footer">' +
              '<button type="submit" class="btn btn-primary">Simpan reservasi</button>' +
              '<button type="button" id="btn-bersih" class="btn">Atur ulang formulir</button>' +
            "</div>" +
          "</form>" +
        "</section>" +
        '<aside class="panel sticky-panel" aria-label="Ringkasan biaya">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Ringkasan biaya</h2>' +
          '<div id="ringkasan-biaya"></div>' +
        "</aside>" +
      "</div>";

    const fKamar = el("f-kamar");
    const fTamu = el("f-tamu");
    const fHp = el("f-hp");
    const fIn = el("f-checkin");
    const fOut = el("f-checkout");
    const galatTanggal = el("galat-tanggal");
    const galatTamu = el("galat-tamu");
    const kotak = el("ringkasan-biaya");

    function segarkanRingkasan() {
      const kamar = kamarBerdasarkanNomor(fKamar.value);
      const malam = malamAntara(fIn.value, fOut.value);
      const sah = malam > 0;
      const total = kamar && sah ? kamar.harga * malam : 0;

      if (!sah && fIn.value && fOut.value) {
        fOut.setAttribute("aria-invalid", "true");
        galatTanggal.textContent = "Tanggal check-out harus setelah tanggal check-in.";
      } else {
        fOut.removeAttribute("aria-invalid");
        galatTanggal.textContent = "";
      }

      kotak.innerHTML =
        '<dl class="summary-rows">' +
          '<div class="summary-row"><dt>Kamar</dt><dd>' + (kamar ? "Kamar " + esc(kamar.nomor) + " (" + esc(kamar.tipe) + ")" : "Belum dipilih") + "</dd></div>" +
          '<div class="summary-row"><dt>Tarif</dt><dd class="tabular">' + (kamar ? esc(kamar.harga_teks) : "Rp 0") + " / malam</dd></div>" +
          '<div class="summary-row"><dt>Check-in</dt><dd class="tabular">' + esc(tanggalTeks(fIn.value)) + "</dd></div>" +
          '<div class="summary-row"><dt>Check-out</dt><dd class="tabular">' + esc(tanggalTeks(fOut.value)) + "</dd></div>" +
          '<div class="summary-row"><dt>Lama menginap</dt><dd class="tabular">' + (sah ? esc(malam) + " malam" : "Belum sah") + "</dd></div>" +
        "</dl>" +
        '<div class="total-block">' +
          '<span class="small-label">Total biaya</span>' +
          '<p class="big-number">' + esc(rupiah(total)) + "</p>" +
        "</div>";
    }

    [fKamar, fIn, fOut].forEach((input) => {
      input.addEventListener("change", segarkanRingkasan);
      input.addEventListener("input", segarkanRingkasan);
    });
    fTamu.addEventListener("input", () => {
      state.draf.tamu = fTamu.value;
      if (fTamu.value.trim() !== "") {
        fTamu.removeAttribute("aria-invalid");
        galatTamu.textContent = "";
      }
    });
    fHp.addEventListener("input", () => { state.draf.noHp = fHp.value; });
    fIn.addEventListener("change", () => { state.draf.checkin = fIn.value; });
    fOut.addEventListener("change", () => { state.draf.checkout = fOut.value; });
    fKamar.addEventListener("change", () => { state.draf.kamar = fKamar.value; });

    el("btn-bersih").addEventListener("click", () => {
      fTamu.value = "";
      fHp.value = "";
      state.draf.tamu = "";
      state.draf.noHp = "";
      segarkanRingkasan();
    });

    el("form-reservasi").addEventListener("submit", async (event) => {
      event.preventDefault();
      let salah = null;

      if (fTamu.value.trim() === "") {
        fTamu.setAttribute("aria-invalid", "true");
        galatTamu.textContent = "Nama tamu wajib diisi.";
        salah = fTamu;
      }
      if (malamAntara(fIn.value, fOut.value) <= 0) {
        fOut.setAttribute("aria-invalid", "true");
        galatTanggal.textContent = "Tanggal check-out harus setelah tanggal check-in.";
        salah = salah || fOut;
      }
      if (salah) {
        salah.focus();
        return;
      }

      const jawab = await kirim("/api/reservasi/buat", {
        kamar: fKamar.value,
        tamu: fTamu.value,
        no_hp: fHp.value,
        checkin: fIn.value,
        checkout: fOut.value
      });

      if (!jawab.ok) {
        beriPesan(jawab.pesan || "Reservasi gagal disimpan.", "bahaya");
        return;
      }

      state.draf.tamu = "";
      state.draf.noHp = "";
      await muatState(true);
      beriPesan(jawab.pesan, "utama");
    });

    segarkanRingkasan();
  }

  // ------------------------------------------------------------------
  // Layar: Invoice
  // ------------------------------------------------------------------
  async function renderInvoice(akar) {
    const bisaUbah = state.pengguna.peran === "admin" || state.pengguna.peran === "resepsionis";
    const pilihan = state.reservasi;
    if (pilihan.length && !pilihan.some((r) => r.kode === state.invoiceKode)) {
      state.invoiceKode = pilihan[0].kode;
    }

    let opsi = "";
    pilihan.forEach((r) => {
      opsi += '<option value="' + esc(r.kode) + '"' + (state.invoiceKode === r.kode ? " selected" : "") + ">" +
        esc(r.kode) + " (" + esc(r.tamu) + ", kamar " + esc(r.kamar) + ")" +
      "</option>";
    });

    akar.innerHTML =
      '<div class="screen-header"><div>' +
        '<h1 class="page-title">Invoice</h1>' +
        '<p class="screen-subtitle">Bukti menginap yang bisa dicetak. Angka diambil dari reservasi tersimpan.</p>' +
      "</div></div>" +
      (pilihan.length
        ? '<div class="invoice-controls">' +
            '<div class="field" style="min-width:280px;">' +
              '<label for="pilih-invoice">Pilih reservasi</label>' +
              '<select id="pilih-invoice" class="select">' + opsi + "</select>" +
            "</div>" +
            '<div style="display:flex;flex-wrap:wrap;gap:10px;">' +
              '<button type="button" id="btn-cetak" class="btn">Cetak invoice</button>' +
            "</div>" +
          "</div>" +
          '<div id="isi-invoice"><p class="small-label">Memuat rincian invoice</p></div>'
        : '<div class="empty-state">' +
            '<h2 class="panel-title">Belum ada reservasi</h2>' +
            "<p>Invoice dibuat setelah ada reservasi. Buat reservasi terlebih dahulu dari menu Buat Reservasi.</p>" +
          "</div>");

    if (!pilihan.length) return;

    el("pilih-invoice").addEventListener("change", (event) => {
      state.invoiceKode = event.target.value;
      render();
    });
    el("btn-cetak").addEventListener("click", () => window.print());

    const jawab = await ambil("/api/invoice?kode=" + encodeURIComponent(state.invoiceKode));
    const wadah = el("isi-invoice");
    if (!wadah) return;

    if (!jawab.ok) {
      wadah.innerHTML = '<div class="empty-state"><p>' + esc(jawab.pesan || "Invoice tidak ditemukan.") + "</p></div>";
      return;
    }

    const inv = jawab.invoice;
    let aksi = "";
    if (inv.status === "checkin" && bisaUbah) {
      aksi = '<button type="button" id="btn-dari-invoice-checkout" class="btn btn-primary" style="width:100%;">Selesaikan check-out</button>';
    }

    wadah.innerHTML =
      '<article class="invoice-paper" aria-label="Dokumen invoice">' +
        '<div class="invoice-head">' +
          "<div>" +
            '<span class="brand-mark">SIPATEL</span>' +
            '<p class="small-label" style="margin:4px 0 0 0;">Bukti menginap dan tagihan</p>' +
          "</div>" +
          '<div style="text-align:right;">' +
            '<p class="panel-title tabular">' + esc(inv.nomor_invoice) + "</p>" +
            '<div style="margin-top:8px;"><span class="badge badge-' + esc(inv.status) + '">' + esc(LABEL_STATUS[inv.status] || inv.status) + "</span></div>" +
          "</div>" +
        "</div>" +
        '<div class="invoice-meta-grid">' +
          '<div class="invoice-meta-item"><span class="small-label">Nama tamu</span><strong>' + esc(inv.tamu) + "</strong></div>" +
          '<div class="invoice-meta-item"><span class="small-label">Kode reservasi</span><strong class="tabular">' + esc(inv.kode) + "</strong></div>" +
          '<div class="invoice-meta-item"><span class="small-label">Unit</span><strong class="tabular">Kamar ' + esc(inv.kamar) + " (" + esc(inv.tipe) + ")</strong></div>" +
          '<div class="invoice-meta-item"><span class="small-label">Nomor HP</span><strong class="tabular">' + esc(inv.no_hp || "Tidak dicatat") + "</strong></div>" +
          '<div class="invoice-meta-item"><span class="small-label">Check-in</span><strong class="tabular">' + esc(inv.checkin_teks) + "</strong></div>" +
          '<div class="invoice-meta-item"><span class="small-label">Check-out</span><strong class="tabular">' + esc(inv.checkout_teks) + "</strong></div>" +
        "</div>" +
        '<table class="data-table" style="margin-top:16px;">' +
          "<thead><tr>" +
            '<th scope="col">Uraian</th><th scope="col" class="align-right">Lama</th>' +
            '<th scope="col" class="align-right">Tarif per malam</th><th scope="col" class="align-right">Jumlah</th>' +
          "</tr></thead>" +
          "<tbody><tr>" +
            '<td data-label="Uraian">Sewa kamar ' + esc(inv.kamar) + " tipe " + esc(inv.tipe) + "</td>" +
            '<td data-label="Lama" class="tabular align-right">' + esc(inv.malam) + " malam</td>" +
            '<td data-label="Tarif per malam" class="tabular align-right">' + esc(inv.harga_malam_teks) + "</td>" +
            '<td data-label="Jumlah" class="tabular align-right"><strong>' + esc(inv.total_teks) + "</strong></td>" +
          "</tr></tbody>" +
        "</table>" +
        '<div class="invoice-total-box">' +
          "<div>" +
            '<span class="small-label">Total tagihan</span>' +
            '<p style="margin:2px 0 0 0; font-size:13px; color:var(--muted);">' +
              (inv.status === "selesai" ? "Reservasi sudah selesai pada " + esc(inv.selesai_pada || "waktu check-out") + "." : "Tagihan ini belum final sampai tamu check-out.") +
            "</p>" +
          "</div>" +
          '<p class="big-number">' + esc(inv.total_teks) + "</p>" +
        "</div>" +
        aksi +
        '<div class="invoice-sign">' +
          "<span>Dicetak dari SIPATEL, sistem operasional internal hotel.</span>" +
          "<span>Tanda terima meja depan</span>" +
        "</div>" +
      "</article>";

    const btnCheckout = el("btn-dari-invoice-checkout");
    if (btnCheckout) {
      btnCheckout.addEventListener("click", () => {
        bukaKonfirmasi({
          judul: "Selesaikan check-out " + inv.kode + "?",
          pesan: "Kamar " + inv.kamar + " atas nama " + inv.tamu + " akan ditandai selesai dengan total " + inv.total_teks + ".",
          label: "Proses check-out",
          utama: true,
          onConfirm: async () => {
            const hasil = await kirim("/api/reservasi/checkout", { kode: inv.kode });
            beriPesan(hasil.ok ? hasil.pesan : (hasil.pesan || "Check-out gagal."), hasil.ok ? "utama" : "bahaya");
            await muatState(true);
            render();
          }
        });
      });
    }
  }

  // ------------------------------------------------------------------
  // Layar: Kelola Kamar (Admin)
  // ------------------------------------------------------------------
  function renderKelolaKamar(akar) {
    if (state.pengguna.peran !== "admin") {
      akar.innerHTML =
        '<div class="screen-header"><h1 class="page-title">Kelola Kamar</h1></div>' +
        '<div class="empty-state">' +
          '<h2 class="panel-title">Hanya untuk Admin</h2>' +
          "<p>Beralih ke peran Admin melalui tombol di sidebar untuk menambah, mengubah, atau menghapus kamar.</p>" +
        "</div>";
      return;
    }

    if (state.kamar.length && !kamarBerdasarkanNomor(state.kamarTersunting)) {
      state.kamarTersunting = state.kamar[0].nomor;
    }
    const aktif = kamarBerdasarkanNomor(state.kamarTersunting);
    const punyaAktif = aktif ? (aktif.status_live === "checkin" || aktif.status_live === "dipesan") : false;

    let baris = "";
    state.kamar.forEach((k) => {
      const terpilih = aktif && k.nomor === aktif.nomor ? ' class="is-selected"' : "";
      baris +=
        "<tr" + terpilih + ">" +
          '<td data-label="Nomor" class="tabular"><strong>' + esc(k.nomor) + "</strong></td>" +
          '<td data-label="Tipe">' + esc(k.tipe) + "</td>" +
          '<td data-label="Kapasitas" class="tabular">' + esc(k.kapasitas) + " orang</td>" +
          '<td data-label="Tarif" class="tabular align-right">' + esc(k.harga_teks) + "</td>" +
          '<td data-label="Status"><span class="badge badge-' + esc(k.status) + '">' + (k.status === "tersedia" ? "Tersedia" : "Maintenance") + "</span></td>" +
          '<td data-label="Aksi" class="actions-cell"><div class="row-actions">' +
            '<button type="button" class="btn btn-compact" data-sunting="' + esc(k.nomor) + '">Sunting</button>' +
          "</div></td>" +
        "</tr>";
    });

    let panel;
    if (!aktif) {
      panel = '<div class="empty-state"><h2 class="panel-title">Belum ada kamar</h2><p>Tambahkan kamar pertama melalui formulir di bawah.</p></div>';
    } else {
      panel =
        '<h2 class="panel-title" style="margin-bottom:16px;">Sunting kamar ' + esc(aktif.nomor) + "</h2>" +
        '<form id="form-sunting" novalidate style="display:flex;flex-direction:column;gap:14px;">' +
          '<div class="field"><label for="s-tipe">Tipe kamar</label>' +
            '<select id="s-tipe" class="select">' +
              ["Standard", "Deluxe", "Suite"].map((t) => '<option value="' + t + '"' + (aktif.tipe === t ? " selected" : "") + ">" + t + "</option>").join("") +
            "</select></div>" +
          '<div class="field"><label for="s-harga">Tarif per malam (Rp)</label>' +
            '<input id="s-harga" type="number" min="50000" step="50000" class="input tabular" value="' + esc(aktif.harga) + '"></div>' +
          '<div class="field"><label for="s-kapasitas">Kapasitas (orang)</label>' +
            '<input id="s-kapasitas" type="number" min="1" max="6" class="input tabular" value="' + esc(aktif.kapasitas) + '"></div>' +
          '<div class="field"><label for="s-status">Status unit</label>' +
            '<select id="s-status" class="select">' +
              '<option value="tersedia"' + (aktif.status === "tersedia" ? " selected" : "") + ">Tersedia</option>" +
              '<option value="maintenance"' + (aktif.status === "maintenance" ? " selected" : "") + ">Maintenance</option>" +
            "</select></div>" +
          (punyaAktif ? '<p class="inline-note">Unit ini masih punya reservasi aktif, jadi tidak bisa dihapus atau dijadikan maintenance.</p>' : "") +
          '<div class="form-footer" style="margin-top:4px;">' +
            '<button type="submit" class="btn btn-primary" style="flex:1 1 auto;">Simpan perubahan</button>' +
            '<button type="button" id="btn-hapus-kamar" class="btn btn-danger"' + (punyaAktif ? " disabled" : "") + ">Hapus kamar</button>" +
          "</div>" +
        "</form>";
    }

    akar.innerHTML =
      '<div class="screen-header"><div>' +
        '<h1 class="page-title">Kelola Kamar</h1>' +
        '<p class="screen-subtitle">Perubahan di sini langsung tersimpan ke berkas data yang sama dengan terminal.</p>' +
      "</div></div>" +
      '<div class="split-layout">' +
        '<section class="panel" aria-label="Tabel kamar">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Daftar unit (' + state.kamar.length + " kamar)</h2>" +
          '<table class="data-table"><thead><tr>' +
            '<th scope="col">Nomor</th><th scope="col">Tipe</th><th scope="col">Kapasitas</th>' +
            '<th scope="col" class="align-right">Tarif</th><th scope="col">Status</th>' +
            '<th scope="col" class="align-right">Aksi</th>' +
          "</tr></thead><tbody>" + baris + "</tbody></table>" +
        "</section>" +
        '<aside class="panel sticky-panel" aria-label="Panel sunting kamar">' + panel + "</aside>" +
      "</div>" +
      '<section class="panel" style="margin-top:20px;" aria-label="Formulir tambah kamar">' +
        '<h2 class="panel-title" style="margin-bottom:16px;">Tambah kamar baru</h2>' +
        '<form id="form-tambah" novalidate>' +
          '<div class="form-grid">' +
            '<div class="field"><label for="t-nomor">Nomor kamar</label>' +
              '<input id="t-nomor" type="text" class="input tabular" placeholder="Contoh: 105" aria-describedby="galat-tambah"></div>' +
            '<div class="field"><label for="t-tipe">Tipe</label>' +
              '<select id="t-tipe" class="select"><option>Standard</option><option>Deluxe</option><option>Suite</option></select></div>' +
            '<div class="field"><label for="t-harga">Tarif per malam (Rp)</label>' +
              '<input id="t-harga" type="number" min="50000" step="50000" class="input tabular" placeholder="350000"></div>' +
            '<div class="field"><label for="t-kapasitas">Kapasitas (orang)</label>' +
              '<input id="t-kapasitas" type="number" min="1" max="6" class="input tabular" placeholder="2"></div>' +
            '<div class="field span-2"><p id="galat-tambah" class="form-error" role="alert"></p></div>' +
          "</div>" +
          '<div class="form-footer"><button type="submit" class="btn btn-primary">Tambahkan kamar</button></div>' +
        "</form>" +
      "</section>";

    akar.querySelectorAll("[data-sunting]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.kamarTersunting = btn.getAttribute("data-sunting");
        render();
      });
    });

    const formSunting = el("form-sunting");
    if (formSunting && aktif) {
      formSunting.addEventListener("submit", async (event) => {
        event.preventDefault();
        const jawab = await kirim("/api/kamar/ubah", {
          nomor: aktif.nomor,
          tipe: el("s-tipe").value,
          harga: Number(el("s-harga").value),
          kapasitas: Number(el("s-kapasitas").value),
          status: el("s-status").value
        });
        beriPesan(jawab.ok ? jawab.pesan : (jawab.pesan || "Perubahan gagal."), jawab.ok ? "utama" : "bahaya");
        muatState(true);
      });

      const btnHapus = el("btn-hapus-kamar");
      if (btnHapus && !punyaAktif) {
        btnHapus.addEventListener("click", () => {
          bukaKonfirmasi({
            judul: "Hapus kamar " + aktif.nomor + "?",
            pesan: "Unit " + aktif.nomor + " (" + aktif.tipe + ") akan dihapus dari daftar operasional. Riwayat reservasi lamanya tetap tersimpan.",
            label: "Hapus kamar",
            utama: false,
            onConfirm: async () => {
              const jawab = await kirim("/api/kamar/hapus", { nomor: aktif.nomor });
              beriPesan(jawab.ok ? jawab.pesan : (jawab.pesan || "Penghapusan gagal."), jawab.ok ? "peringatan" : "bahaya");
              state.kamarTersunting = "";
              muatState(true);
            }
          });
        });
      }
    }

    el("form-tambah").addEventListener("submit", async (event) => {
      event.preventDefault();
      const galat = el("galat-tambah");
      const nomor = el("t-nomor").value.trim().toUpperCase();
      if (nomor.length < 2 || nomor.length > 4) {
        galat.textContent = "Nomor kamar harus 2 sampai 4 karakter.";
        el("t-nomor").focus();
        return;
      }
      galat.textContent = "";
      const jawab = await kirim("/api/kamar/tambah", {
        nomor: nomor,
        tipe: el("t-tipe").value,
        harga: Number(el("t-harga").value),
        kapasitas: Number(el("t-kapasitas").value)
      });
      if (!jawab.ok) {
        galat.textContent = jawab.pesan || "Kamar gagal ditambahkan.";
        return;
      }
      el("t-nomor").value = "";
      el("t-harga").value = "";
      el("t-kapasitas").value = "";
      beriPesan(jawab.pesan, "utama");
      muatState(true);
    });
  }

  // ------------------------------------------------------------------
  // Layar: Laporan (Admin)
  // ------------------------------------------------------------------
  function renderLaporan(akar) {
    if (state.pengguna.peran !== "admin") {
      akar.innerHTML =
        '<div class="screen-header"><h1 class="page-title">Laporan</h1></div>' +
        '<div class="empty-state">' +
          '<h2 class="panel-title">Hanya untuk Admin</h2>' +
          "<p>Laporan pendapatan menampilkan data seluruh hotel, jadi dibatasi untuk peran Admin.</p>" +
        "</div>";
      return;
    }

    const occ = state.okupansi || { persen_teks: "0", terisi: 0, total: 0 };
    const tipe = state.laporanTipe;
    const maks = tipe.reduce((maksimal, t) => Math.max(maksimal, t.pendapatan), 0);

    let batang = "";
    let tabelTipe = "";
    if (!tipe.length) {
      batang = '<p class="small-label" style="margin:0;">Belum ada kamar, sehingga belum ada yang bisa dilaporkan.</p>';
    } else {
      tipe.forEach((t) => {
        const lebar = maks > 0 ? Math.round((t.pendapatan / maks) * 100) : 0;
        batang +=
          '<div class="bar-row">' +
            '<div class="bar-row-head"><strong>' + esc(t.tipe) + "</strong>" +
              '<span class="tabular">' + esc(t.pendapatan_teks) + "</span></div>" +
            '<div class="bar-track" role="img" aria-label="Pendapatan tipe ' + esc(t.tipe) + " sebesar " + esc(t.pendapatan_teks) + '">' +
              '<div class="bar-fill" style="width:' + lebar + '%;"></div>' +
            "</div>" +
            '<p class="small-label" style="margin:0;">' + esc(t.malam) + " malam terjual dari " + esc(t.unit) + " unit</p>" +
          "</div>";
        tabelTipe +=
          "<tr>" +
            '<td data-label="Tipe"><strong>' + esc(t.tipe) + "</strong></td>" +
            '<td data-label="Unit" class="tabular align-right">' + esc(t.unit) + "</td>" +
            '<td data-label="Tarif" class="tabular align-right">' + esc(t.harga_teks) + "</td>" +
            '<td data-label="Tersedia" class="tabular align-right">' + esc(t.tersedia) + "</td>" +
            '<td data-label="Maintenance" class="tabular align-right">' + esc(t.maintenance) + "</td>" +
            '<td data-label="Malam terjual" class="tabular align-right">' + esc(t.malam) + "</td>" +
            '<td data-label="Pendapatan" class="tabular align-right"><strong>' + esc(t.pendapatan_teks) + "</strong></td>" +
          "</tr>";
      });
    }

    let tabelBulan = "";
    if (!state.laporanBulan.length) {
      tabelBulan = '<p class="small-label" style="margin:0;">Belum ada reservasi selesai. Pendapatan muncul setelah tamu check-out.</p>';
    } else {
      state.laporanBulan.forEach((b) => {
        tabelBulan +=
          "<tr>" +
            '<td data-label="Bulan" class="tabular">' + esc(b.bulan) + "</td>" +
            '<td data-label="Reservasi selesai" class="tabular align-right">' + esc(b.jumlah) + "</td>" +
            '<td data-label="Pendapatan" class="tabular align-right"><strong>' + esc(b.total_teks) + "</strong></td>" +
          "</tr>";
      });
    }

    akar.innerHTML =
      '<div class="screen-header"><div>' +
        '<h1 class="page-title">Laporan</h1>' +
        '<p class="screen-subtitle">Pendapatan hanya dihitung dari reservasi yang sudah check-out, sama seperti di terminal.</p>' +
      "</div></div>" +
      '<div class="report-stack">' +
        '<div class="report-top-grid">' +
          '<section class="panel" aria-label="Pendapatan per tipe kamar">' +
            '<h2 class="panel-title">Pendapatan per tipe kamar</h2>' +
            '<p class="small-label" style="margin:4px 0 0 0;">Total tercatat ' + esc(state.totalPendapatan) + "</p>" +
            '<div class="bar-chart">' + batang + "</div>" +
          "</section>" +
          '<aside class="panel occupancy-panel" aria-label="Okupansi hari ini">' +
            '<h2 class="panel-title">Okupansi hari ini</h2>' +
            '<div><p class="big-number">' + esc(occ.persen_teks) + "%</p>" +
              '<p class="small-label" style="margin:6px 0 0 0;">' + esc(occ.terisi) + " dari " + esc(occ.total) + " kamar terisi</p></div>" +
            '<div class="occupancy-bar-track" aria-hidden="true"><div class="occupancy-bar-fill" style="width:' + esc(occ.persen) + '%;"></div></div>' +
            '<dl class="summary-rows">' +
              '<div class="summary-row"><dt>Kamar terdaftar</dt><dd class="tabular">' + esc(state.ringkasan.kamar) + " unit</dd></div>" +
              '<div class="summary-row"><dt>Reservasi tersimpan</dt><dd class="tabular">' + esc(state.ringkasan.reservasi) + "</dd></div>" +
              '<div class="summary-row"><dt>Akun staf</dt><dd class="tabular">' + esc(state.ringkasan.staf) + "</dd></div>" +
            "</dl>" +
          "</aside>" +
        "</div>" +
        '<section class="panel" aria-label="Tabel per tipe kamar">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Rincian per tipe kamar</h2>' +
          '<table class="data-table"><thead><tr>' +
            '<th scope="col">Tipe</th><th scope="col" class="align-right">Unit</th>' +
            '<th scope="col" class="align-right">Tarif</th><th scope="col" class="align-right">Tersedia</th>' +
            '<th scope="col" class="align-right">Maintenance</th><th scope="col" class="align-right">Malam terjual</th>' +
            '<th scope="col" class="align-right">Pendapatan</th>' +
          "</tr></thead><tbody>" + tabelTipe + "</tbody></table>" +
        "</section>" +
        '<section class="panel" aria-label="Rekap pendapatan bulanan">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Rekap bulanan</h2>' +
          '<table class="data-table"><thead><tr>' +
            '<th scope="col">Bulan</th><th scope="col" class="align-right">Reservasi selesai</th>' +
            '<th scope="col" class="align-right">Pendapatan</th>' +
          "</tr></thead><tbody>" + tabelBulan + "</tbody></table>" +
        "</section>" +
      "</div>";
  }

  // ------------------------------------------------------------------
  // Layar: Akun Staf (Admin)
  // ------------------------------------------------------------------
  async function renderAkunStaf(akar) {
    if (state.pengguna.peran !== "admin") {
      akar.innerHTML =
        '<div class="screen-header"><h1 class="page-title">Akun Staf</h1></div>' +
        '<div class="empty-state">' +
          '<h2 class="panel-title">Hanya untuk Admin</h2>' +
          "<p>Daftar akun staf hanya dapat dibuka oleh Admin hotel.</p>" +
        "</div>";
      return;
    }

    akar.innerHTML =
      '<div class="screen-header"><div>' +
        '<h1 class="page-title">Akun Staf</h1>' +
        '<p class="screen-subtitle">Akun di sini berlaku untuk aplikasi web dan terminal sekaligus.</p>' +
      "</div></div>" +
      '<div class="split-layout">' +
        '<section class="panel" aria-label="Daftar akun staf">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Akun terdaftar</h2>' +
          '<div id="daftar-staf"><p class="small-label">Memuat daftar akun</p></div>' +
        "</section>" +
        '<aside class="panel sticky-panel" aria-label="Formulir tambah staf">' +
          '<h2 class="panel-title" style="margin-bottom:16px;">Tambah staf</h2>' +
          '<form id="form-staf" novalidate style="display:flex;flex-direction:column;gap:14px;">' +
            '<div class="field"><label for="a-nama">Nama lengkap</label>' +
              '<input id="a-nama" type="text" class="input" placeholder="Nama staf" aria-describedby="galat-staf"></div>' +
            '<div class="field"><label for="a-username">Nama pengguna</label>' +
              '<input id="a-username" type="text" class="input" placeholder="Huruf dan angka saja" autocomplete="off"></div>' +
            '<div class="field"><label for="a-peran">Peran</label>' +
              '<select id="a-peran" class="select"><option value="resepsionis">Resepsionis</option><option value="admin">Admin</option></select></div>' +
            '<div class="field"><label for="a-sandi">Kata sandi awal (minimal 6 karakter)</label>' +
              '<input id="a-sandi" type="password" class="input" autocomplete="new-password"></div>' +
            '<p id="galat-staf" class="form-error" role="alert"></p>' +
            '<div class="form-footer" style="margin-top:0;">' +
              '<button type="submit" class="btn btn-primary" style="flex:1 1 auto;">Buat akun staf</button>' +
            "</div>" +
          "</form>" +
          '<p class="inline-note" style="margin-top:12px;">Sampaikan kata sandi awal kepada staf yang bersangkutan. Mereka dapat menggantinya sendiri lewat tombol Ganti kata sandi.</p>' +
        "</aside>" +
      "</div>";

    const jawab = await ambil("/api/akun");
    const wadah = el("daftar-staf");
    if (!wadah) return;

    if (!jawab.ok) {
      wadah.innerHTML = '<div class="empty-state"><p>' + esc(jawab.pesan || "Daftar akun gagal dimuat.") + "</p></div>";
      return;
    }

    if (!jawab.akun.length) {
      wadah.innerHTML =
        '<div class="empty-state">' +
          '<h3 class="panel-title">Belum ada akun staf</h3>' +
          "<p>Tambahkan akun pertama melalui formulir di samping. Beri peran Resepsionis untuk staf meja depan.</p>" +
        "</div>";
    } else {
      let baris = "";
      jawab.akun.forEach((a) => {
        const saya = a.username === state.pengguna.username;
        baris +=
          '<div class="staff-row">' +
            '<span class="avatar" aria-hidden="true">' + esc(a.inisial) + "</span>" +
            '<div class="staff-row-info">' +
              '<span class="staff-row-name">' + esc(a.nama) + (saya ? " (anda)" : "") + "</span>" +
              '<span class="staff-row-meta">' + esc(a.username) + " &middot; " + esc(a.peran_label) + "</span>" +
            "</div>" +
            '<span class="badge badge-' + (a.peran === "admin" ? "dipesan" : "tersedia") + '">' + esc(a.peran_label) + "</span>" +
          "</div>";
      });
      wadah.innerHTML = baris;
    }

    el("form-staf").addEventListener("submit", async (event) => {
      event.preventDefault();
      const galat = el("galat-staf");
      galat.textContent = "";

      const nama = el("a-nama").value.trim();
      const username = el("a-username").value.trim().toLowerCase();
      const sandi = el("a-sandi").value;

      if (nama === "") {
        galat.textContent = "Nama staf wajib diisi.";
        el("a-nama").focus();
        return;
      }
      if (!/^[a-z0-9]+$/.test(username)) {
        galat.textContent = "Nama pengguna hanya boleh huruf kecil dan angka, tanpa spasi.";
        el("a-username").focus();
        return;
      }
      if (sandi.length < 6) {
        galat.textContent = "Kata sandi awal minimal 6 karakter.";
        el("a-sandi").focus();
        return;
      }

      const hasil = await kirim("/api/akun/tambah", {
        nama: nama, username: username, peran: el("a-peran").value, sandi: sandi
      });
      if (!hasil.ok) {
        galat.textContent = hasil.pesan || "Akun gagal dibuat.";
        return;
      }
      beriPesan(hasil.pesan, "utama");
      render();
    });
  }

  // ------------------------------------------------------------------
  // Masuk, keluar, beralih peran
  // ------------------------------------------------------------------
  async function masuk(username, password) {
    const tombol = el("login-form").querySelector('button[type="submit"]');
    tombol.disabled = true;
    tombol.textContent = "Memeriksa akun";

    let jawab;
    try {
      jawab = await kirim("/api/login", { username: username, password: password });
    } catch (error) {
      jawab = { ok: false, pesan: "Server tidak dapat dihubungi. Coba lagi sebentar lagi." };
    }

    tombol.disabled = false;
    tombol.textContent = "Masuk";

    if (!jawab.ok) {
      const galat = el("login-error");
      galat.textContent = jawab.pesan || "Nama pengguna atau kata sandi tidak sesuai.";
      galat.hidden = false;
      el("login-username").setAttribute("aria-invalid", "true");
      el("login-password").setAttribute("aria-invalid", "true");
      el("login-password").select();
      el("login-password").focus();
      return;
    }

    el("login-error").hidden = true;
    el("login-username").removeAttribute("aria-invalid");
    el("login-password").removeAttribute("aria-invalid");
    el("login-password").value = "";
    tampilkanAplikasi(true);
    await muatState();
    beriPesan(jawab.pesan, "utama");
  }

  async function keluar() {
    try {
      await kirim("/api/logout", {});
    } catch (error) {
      // Tidak masalah bila server tidak menjawab, sesi tetap dibuang di sisi peramban.
    }
    tampilkanAplikasi(false);
    state.pengguna = { username: "publik", peran: "publik" };
    state.kamar = [];
    state.reservasi = [];
    state.akun = [];
    state.cariReservasi = "";
    state.filterReservasi = "semua";
    state.filterKamar = "semua";
    state.feedback = null;
    state.galat = "";
    el("login-username").value = "";
    el("login-password").value = "";
    el("login-error").hidden = true;
    el("login-username").focus();
  }

  function tampilkanAplikasi(masuk) {
    el("login-view").hidden = masuk;
    el("app-shell").hidden = !masuk;
    if (masuk) {
      el("app-shell").removeAttribute("hidden");
    }
  }

  // ------------------------------------------------------------------
  // Pemasangan peristiwa
  // ------------------------------------------------------------------
  el("login-form").addEventListener("submit", (event) => {
    event.preventDefault();
    masuk(el("login-username").value.trim(), el("login-password").value);
  });

  el("btn-logout").addEventListener("click", keluar);

  // Ganti kata sandi sendiri. Sandi lama tetap wajib diisi di server,
  // supaya perangkat yang ditinggal terbuka tidak bisa dipakai menukar sandi.
  function bukaDialogSandi() {
    state.fokusTerakhir = document.activeElement;
    el("sandi-galat").textContent = "";
    el("sandi-lama").value = "";
    el("sandi-baru").value = "";
    el("sandi-ulang").value = "";
    el("sandi-overlay").hidden = false;
    el("sandi-lama").focus();
  }

  function tutupDialogSandi() {
    if (el("sandi-overlay").hidden) return;
    el("sandi-overlay").hidden = true;
    if (state.fokusTerakhir && state.fokusTerakhir.isConnected) state.fokusTerakhir.focus();
    state.fokusTerakhir = null;
  }

  el("btn-ganti-sandi").addEventListener("click", bukaDialogSandi);
  el("btn-close-sandi").addEventListener("click", tutupDialogSandi);
  el("btn-sandi-batal").addEventListener("click", tutupDialogSandi);
  el("sandi-overlay").addEventListener("click", (event) => {
    if (event.target === el("sandi-overlay")) tutupDialogSandi();
  });

  el("form-sandi").addEventListener("submit", async (event) => {
    event.preventDefault();
    const galat = el("sandi-galat");
    galat.textContent = "";

    if (!el("sandi-lama").value) {
      galat.textContent = "Sandi sekarang wajib diisi.";
      el("sandi-lama").focus();
      return;
    }
    if (el("sandi-baru").value.length < 6) {
      galat.textContent = "Sandi baru minimal 6 karakter.";
      el("sandi-baru").focus();
      return;
    }
    if (el("sandi-baru").value !== el("sandi-ulang").value) {
      galat.textContent = "Ulangi sandi baru dengan isian yang sama.";
      el("sandi-ulang").focus();
      return;
    }

    const jawab = await kirim("/api/sandi/ganti", {
      sandi_lama: el("sandi-lama").value,
      sandi_baru: el("sandi-baru").value
    });
    if (!jawab.ok) {
      galat.textContent = jawab.pesan || "Sandi gagal diganti.";
      return;
    }
    tutupDialogSandi();
    beriPesan(jawab.pesan, "utama");
  });

  el("btn-open-sidebar").addEventListener("click", bukaLaci);
  el("btn-close-sidebar").addEventListener("click", tutupLaci);
  el("sidebar-backdrop").addEventListener("click", tutupLaci);

  el("btn-close-drawer").addEventListener("click", tutupDetailKamar);
  el("room-drawer-overlay").addEventListener("click", (event) => {
    if (event.target === el("room-drawer-overlay")) tutupDetailKamar();
  });

  el("btn-confirm-cancel").addEventListener("click", tutupKonfirmasi);
  el("btn-confirm-ok").addEventListener("click", () => {
    const aksi = state.aksiKonfirmasi;
    tutupKonfirmasi();
    if (typeof aksi === "function") aksi();
  });
  el("confirm-overlay").addEventListener("click", (event) => {
    if (event.target === el("confirm-overlay")) tutupKonfirmasi();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    if (!el("sandi-overlay").hidden) {
      event.preventDefault();
      tutupDialogSandi();
      return;
    }
    if (!el("confirm-overlay").hidden) {
      event.preventDefault();
      tutupKonfirmasi();
    } else if (!el("room-drawer-overlay").hidden) {
      event.preventDefault();
      tutupDetailKamar();
    } else if (el("sidebar").classList.contains("is-open")) {
      event.preventDefault();
      tutupLaci();
    }
  });

  // Muat awal. Tanpa sesi, server menjawab 401 sehingga halaman masuk tampil.
  // Sesi yang masih berlaku langsung membuka aplikasi tanpa perlu mengisi formulir.
  (async function mulai() {
    try {
      const respons = await fetch("/api/state", { headers: { "Accept": "application/json" } });
      if (respons.status === 401) {
        tampilkanAplikasi(false);
        el("login-username").focus();
        return;
      }
      const data = await respons.json();
      if (data.ok && data.pengguna && (data.pengguna.peran === "admin" || data.pengguna.peran === "resepsionis")) {
        tampilkanAplikasi(true);
        await muatState();
        return;
      }
      tampilkanAplikasi(false);
    } catch (error) {
      tampilkanAplikasi(false);
      beriPesan("Server tidak dapat dihubungi. Pastikan python web_app.py masih berjalan.", "bahaya");
    }
    el("login-username").focus();
  })();
})();
