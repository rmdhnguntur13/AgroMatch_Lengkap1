/* AgroMatch — prototipe edukasi. Skor bukan rekomendasi agronomis tervalidasi. */
"use strict";

const TANAMAN = {
  "Cabai": { suhu:[24,28], kelembapan:[60,80], hujan:[125,208], tanah:["Latosol","Andosol"], bulan:["Mei","Juni","Juli","Agustus","September"] },
  "Jagung": { suhu:[23,27], kelembapan:[50,80], hujan:[100,125], tanah:["Latosol","Grumosol"], bulan:["Oktober","November","Desember","Januari","Februari","Maret"] },
  "Ubi Jalar": { suhu:[21,27], kelembapan:[50,60], hujan:[62,125], tanah:["Latosol","Regosol"], bulan:["Mei","Juni","Juli","Agustus","September"] },
  "Kedelai": { suhu:[25,27], kelembapan:[50,80], hujan:[100,200], tanah:["Latosol","Regosol","Grumosol"], bulan:["April","Mei","Juni","Juli","Agustus"] }
};

const DATA_DEMO = {
  "Bogor": { suhu:25, kelembapan:70, hujan:120, radiasi:18, tanah:"Latosol" },
  "Jakarta": { suhu:29, kelembapan:75, hujan:100, radiasi:20, tanah:"Latosol" },
  "Bandung": { suhu:23, kelembapan:72, hujan:150, radiasi:17, tanah:"Andosol" }
};

const STORAGE_KEY = "agromatch_riwayat_v2";
const bobot = { suhu:.20, kelembapan:.15, hujan:.25, radiasi:.15, tanah:.25 };

function nilaiRentang(nilai, rentang) {
  if (nilai >= rentang[0] && nilai <= rentang[1]) return 100;
  if (nilai >= rentang[0]-3 && nilai <= rentang[1]+3) return 75;
  if (nilai >= rentang[0]-6 && nilai <= rentang[1]+6) return 50;
  return 25;
}
function nilaiTanah(tanah, daftar) { return daftar.includes(tanah) ? 100 : 40; }
function cariDemo(lokasi) {
  const key = Object.keys(DATA_DEMO).find(k => k.toLowerCase() === lokasi.trim().toLowerCase());
  return key ? { nama:key, ...DATA_DEMO[key] } : null;
}
function skorTanaman(data, tanaman) {
  const k = TANAMAN[tanaman];
  const skor = {
    suhu: nilaiRentang(data.suhu, k.suhu),
    kelembapan: nilaiRentang(data.kelembapan, k.kelembapan),
    hujan: nilaiRentang(data.hujan, k.hujan),
    radiasi: data.radiasi >= 15 ? 100 : data.radiasi >= 12 ? 75 : data.radiasi >= 9 ? 50 : 25,
    tanah: nilaiTanah(data.tanah, k.tanah)
  };
  const total = Math.round(skor.suhu*bobot.suhu + skor.kelembapan*bobot.kelembapan + skor.hujan*bobot.hujan + skor.radiasi*bobot.radiasi + skor.tanah*bobot.tanah);
  return { skor, total };
}
function statusSkor(s) {
  if (s >= 90) return "S1 — Sangat sesuai (simulasi)";
  if (s >= 75) return "S2 — Sesuai (simulasi)";
  if (s >= 60) return "S3 — Sesuai marginal (simulasi)";
  return "N — Tidak sesuai menurut simulasi";
}
function el(id) { return document.getElementById(id); }

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const menu = document.querySelector(".menu");
  if (toggle && menu) toggle.addEventListener("click", () => {
    const open = menu.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
  });

  const formAnalisis = el("form-analisis");
  if (formAnalisis) formAnalisis.addEventListener("submit", event => {
    event.preventDefault();
    jalankanAnalisis();
  });

  const formRekomendasi = el("form-rekomendasi");
  if (formRekomendasi) formRekomendasi.addEventListener("submit", event => {
    event.preventDefault();
    jalankanRekomendasi();
  });

  if (el("daftar-riwayat")) renderRiwayat();
  if (el("hapus-riwayat")) el("hapus-riwayat").addEventListener("click", hapusRiwayat);
});

function jalankanAnalisis() {
  const lokasiInput = el("lokasi").value.trim();
  const tanaman = el("tanaman").value;
  const bulan = el("bulan").value;
  const data = cariDemo(lokasiInput);
  const hasil = el("hasil");
  hasil.hidden = false;

  if (!data) {
    hasil.innerHTML = '<div class="error-message">Lokasi demo belum tersedia. Gunakan Bogor, Jakarta, atau Bandung untuk analisis simulasi. Untuk lokasi lain, coba fitur Rekomendasi untuk mencari prakiraan cuaca.</div>';
    return;
  }
  if (!TANAMAN[tanaman] || !bulan) return;

  const { skor, total } = skorTanaman(data, tanaman);
  el("hasil-tanaman").textContent = tanaman;
  el("hasil-lokasi").textContent = `${data.nama} · Bulan tanam: ${bulan}`;
  el("hasil-skor").textContent = `${total}%`;
  el("hasil-status").textContent = statusSkor(total);
  el("hasil-keterangan").textContent = "Hasil dihitung dari parameter contoh yang tersimpan di prototipe. Data bukan pengukuran aktual di lokasi.";
  const labels = { suhu:"Suhu", kelembapan:"Kelembapan udara", hujan:"Curah hujan", radiasi:"Radiasi (indikator demo)", tanah:"Jenis tanah" };
  el("faktor-analisis").innerHTML = Object.entries(skor).map(([key, value]) =>
    `<div class="factor-row"><strong>${labels[key]}</strong><div class="factor-track"><div class="factor-fill" style="width:${value}%"></div></div><span>${value}%</span></div>`
  ).join("");
  simpanRiwayat({ lokasi:data.nama, tanaman, bulan, skor:total, waktu:new Date().toLocaleString("id-ID") });
}

function jalankanRekomendasi() {
  const lokasi = el("lokasi-rekomendasi").value.trim();
  const bulan = el("bulan-rekomendasi").value;
  const hasil = el("hasil-rekomendasi");
  const daftar = el("daftar-rekomendasi");
  const cuaca = el("kartu-cuaca");
  hasil.hidden = false;
  daftar.innerHTML = "";
  el("grafik-perbandingan").innerHTML = "";
  cuaca.hidden = false;
  cuaca.innerHTML = '<div class="loading-message">Mengambil prakiraan cuaca dari Open-Meteo…</div>';

  const data = cariDemo(lokasi);
  const urutan = Object.keys(TANAMAN).map(nama => {
    let total = 55;
    let alasan = "Skor dasar simulasi";
    if (data) {
      const hasilSkor = skorTanaman(data, nama);
      total = hasilSkor.total;
      alasan = `Kondisi contoh ${data.nama} · `;
    }
    const cocokBulan = TANAMAN[nama].bulan.includes(bulan);
    total = Math.round(total * .8 + (cocokBulan ? 100 : 45) * .2);
    alasan += cocokBulan ? "bulan tanam termasuk rentang demo" : "bulan tanam di luar rentang demo";
    return { nama, total, alasan };
  }).sort((a,b) => b.total-a.total);

  daftar.innerHTML = urutan.map((item, i) =>
    `<article class="recommendation-item"><div class="rank-number">${i+1}</div><div><h3>${item.nama}</h3><p>${item.alasan}</p></div><div class="recommendation-score">${item.total}%</div></article>`
  ).join("");
  el("grafik-perbandingan").innerHTML = `<h3>Grafik skor simulasi</h3>` + urutan.map(item =>
    `<div class="chart-row"><strong>${item.nama}</strong><div class="chart-track"><div class="chart-fill" style="width:${item.total}%"></div></div><span>${item.total}%</span></div>`
  ).join("");

  ambilCuaca(lokasi, cuaca);
}

async function ambilCuaca(namaLokasi, wadah) {
  try {
    const geoUrl = `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(namaLokasi)}&count=1&language=id&format=json`;
    const geoResponse = await fetch(geoUrl);
    if (!geoResponse.ok) throw new Error("Pencarian lokasi gagal.");
    const geo = await geoResponse.json();
    if (!geo.results || !geo.results.length) throw new Error("Lokasi tidak ditemukan.");
    const loc = geo.results[0];

    const forecastUrl = `https://api.open-meteo.com/v1/forecast?latitude=${loc.latitude}&longitude=${loc.longitude}&daily=temperature_2m_mean,precipitation_sum&forecast_days=7&timezone=auto`;
    const forecastResponse = await fetch(forecastUrl);
    if (!forecastResponse.ok) throw new Error("Prakiraan cuaca gagal diambil.");
    const forecast = await forecastResponse.json();
    const daily = forecast.daily;
    const temps = (daily.temperature_2m_mean || []).filter(v => Number.isFinite(v));
    const rain = (daily.precipitation_sum || []).filter(v => Number.isFinite(v));
    if (!temps.length || !rain.length) throw new Error("Data cuaca belum tersedia.");
    const avgTemp = temps.reduce((a,b)=>a+b,0)/temps.length;
    const sumRain = rain.reduce((a,b)=>a+b,0);
    const locText = [loc.name, loc.admin1, loc.country].filter(Boolean).join(", ");
    const days = daily.time.map((date, i) => {
      const d = new Date(date + "T12:00:00");
      const day = d.toLocaleDateString("id-ID",{weekday:"short"});
      return `<div class="weather-day"><strong>${day}</strong><span>${Number.isFinite(daily.temperature_2m_mean[i]) ? daily.temperature_2m_mean[i].toFixed(1)+"°C" : "—"}</span><span>🌧 ${Number.isFinite(daily.precipitation_sum[i]) ? daily.precipitation_sum[i].toFixed(1) : "—"} mm</span></div>`;
    }).join("");
    wadah.innerHTML = `
      <span class="eyebrow">DATA CUACA DARI API</span>
      <h2>🌦️ Prakiraan Cuaca 7 Hari</h2>
      <p class="muted">${escapeHtml(locText)}</p>
      <div class="weather-metrics">
        <div class="weather-metric"><span>Rata-rata suhu</span><strong>${avgTemp.toFixed(1)} °C</strong></div>
        <div class="weather-metric"><span>Total prakiraan hujan</span><strong>${sumRain.toFixed(1)} mm</strong></div>
        <div class="weather-metric"><span>Periode</span><strong>7 hari</strong></div>
      </div>
      <h3>Rincian harian</h3><div class="weather-days">${days}</div>
      <p class="small-note" style="margin-top:16px">Sumber: Open-Meteo. Prakiraan 7 hari bukan data iklim jangka panjang dan tidak dimasukkan ke skor simulasi di bawah.</p>`;
  } catch (error) {
    console.error("Gagal mengambil cuaca:", error);
    wadah.innerHTML = `<div class="error-message">Prakiraan cuaca belum bisa dimuat. Periksa koneksi internet atau coba nama lokasi yang lebih spesifik. Hasil skor di bawah tetap merupakan simulasi.</div>`;
  }
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  }[char]));
}

function bacaRiwayat() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
  catch { return []; }
}
function simpanRiwayat(item) {
  const data = bacaRiwayat();
  data.unshift(item);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data.slice(0,10)));
  renderRiwayat();
}
function renderRiwayat() {
  const wadah = el("daftar-riwayat");
  if (!wadah) return;
  const data = bacaRiwayat();
  if (!data.length) {
    wadah.innerHTML = '<p class="muted">Belum ada riwayat analisis.</p>';
    return;
  }
  wadah.innerHTML = data.map(item => `
    <div class="history-item">
      <div><strong>${escapeHtml(item.tanaman)} — ${escapeHtml(item.lokasi)}</strong><small>${escapeHtml(item.bulan)} · ${escapeHtml(item.waktu)}</small></div>
      <strong>${Number(item.skor)}%</strong>
    </div>`).join("");
}
function hapusRiwayat() {
  if (!confirm("Hapus semua riwayat analisis di browser ini?")) return;
  localStorage.removeItem(STORAGE_KEY);
  renderRiwayat();
}

// ===================================
// TEST DATABASE IKLIM AGROMATCH
// ===================================

async function tesDataIklim() {
    try {
        const response = await fetch("./data/iklim/32.01.csv");

        if (!response.ok) {
            throw new Error("File CSV tidak ditemukan");
        }

        const csv = await response.text();

        console.log("Data iklim berhasil dibaca!");
        console.log(csv.slice(0, 1000));

    } catch (error) {
        console.error("Gagal membaca data:", error);
    }
}


// Mengubah teks CSV menjadi kumpulan data
function parseCSV(csvText) {
  const lines = csvText.trim().split(/\r?\n/);

  const headers = lines[0].split(",").map(h => h.trim());

  const data = lines.slice(1).map(line => {
    const values = line.split(",");
    const row = {};

    headers.forEach((header, index) => {
      row[header] = values[index]?.trim();
    });

    return row;
  });

  return data;
}

// Membaca dan mengolah data iklim Kabupaten Bogor
async function tesOlahDataIklim() {
  try {
    const response = await fetch("./data/iklim/32.01.csv");

    if (!response.ok) {
      throw new Error("CSV tidak ditemukan");
    }

    const csvText = await response.text();
    const dataIklim = parseCSV(csvText);

    console.log("Data berhasil diolah!");
    console.log("Jumlah data:", dataIklim.length);
    console.log("Data pertama:", dataIklim[0]);
    console.log("Data terakhir:", dataIklim[dataIklim.length - 1]);

  } catch (error) {
    console.error("Gagal mengolah data:", error);
  }
}


// ==========================================
// DAFTAR WILAYAH DAN FILE DATA IKLIM
// ==========================================

const DAFTAR_WILAYAH = {
  "Kab. Bogor": "32.01.csv",
  "Kab. Cianjur": "32.02.csv",
  "Kab. Bandung": "32.03.csv",
  "Kab. Bandung Barat": "32.04.csv",
  "Kab. Bekasi": "32.05.csv",
  "Kab. Ciamis": "32.06.csv",
  "Kab. Cirebon": "32.07.csv",
  "Kab. Garut": "32.08.csv",
  "Kab. Indramayu": "32.09.csv",
  "Kab. Karawang": "32.10.csv",
  "Kab. Kuningan": "32.11.csv",
  "Kab. Majalengka": "32.12.csv",
  "Kab. Pangandaran": "32.13.csv",
  "Kab. Purwakarta": "32.14.csv",
  "Kab. Subang": "32.15.csv",
  "Kab. Sukabumi": "32.16.csv",
  "Kab. Sumedang": "32.17.csv",
  "Kab. Tasikmalaya": "32.18.csv",
  "Kota Bandung": "32.19.csv",
  "Kota Banjar": "32.20.csv",
  "Kota Bekasi": "32.21.csv",
  "Kota Bogor": "32.22.csv",
  "Kota Cimahi": "32.23.csv",
  "Kota Cirebon": "32.24.csv",
  "Kota Depok": "32.25.csv",
  "Kota Sukabumi": "32.26.csv",
  "Kota Tasikmalaya": "32.27.csv"
};


// ==========================================
// MEMBACA DATA IKLIM BERDASARKAN NAMA WILAYAH
// ==========================================

async function ambilDataIklimWilayah(namaWilayah) {
  try {
    const namaFile = DAFTAR_WILAYAH[namaWilayah];

    if (!namaFile) {
      throw new Error("Nama wilayah tidak terdaftar");
    }

    const response = await fetch(`./data/iklim/${namaFile}`);

    if (!response.ok) {
      throw new Error(`File ${namaFile} tidak ditemukan`);
    }

    const csvText = await response.text();
    const data = parseCSV(csvText);

    console.log("Wilayah:", namaWilayah);
    console.log("File:", namaFile);
    console.log("Jumlah data:", data.length);

    return data;

  } catch (error) {
    console.error("Gagal memuat data:", error);
    return [];
  }
}
