
"use strict";

/* =========================================================
   AGROMATCH - SCRIPT.JS TERPADU
   Analisis agroklimat berdasarkan siklus pertumbuhan tanaman
   Periode data: 2000-2025
   ========================================================= */

const STORAGE_KEY = "agromatch_riwayat_v4";
const STORAGE_KEY_LAMA = "agromatch_riwayat_v3";

const NAMA_BULAN = [
  "Januari", "Februari", "Maret", "April", "Mei", "Juni",
  "Juli", "Agustus", "September", "Oktober", "November", "Desember"
];

/* =========================================================
   1. DAFTAR WILAYAH DAN FILE CSV
   ========================================================= */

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

/* =========================================================
   2. PARAMETER TANAMAN
   ========================================================= */

const PARAMETER_TANAMAN = {
  "Cabai": {
    suhu: [15, 21, 27, 32],
    rh: [50, 60, 75, 85],
    hujan: [600, 1250],
    elevasi: [0, 1200],
    umur: 130
  },

  "Jagung": {
    suhu: [10, 24, 30, 35],
    rh: [50, 60, 80, 85],
    hujan: [500, 800],
    elevasi: [0, 1000],
    umur: 135
  },

  "Kentang": {
    suhu: [7, 15, 20, 25],
    rh: [60, 75, 85, 90],
    hujan: [500, 700],
    elevasi: [1000, 2000],
    umur: 130
  },

  "Tomat": {
    suhu: [12, 20, 25, 30],
    rh: [50, 65, 80, 85],
    hujan: [400, 600],
    elevasi: [200, 1500],
    umur: 130
  },

  "Kubis": {
    suhu: [7, 15, 20, 25],
    rh: [60, 75, 85, 90],
    hujan: [380, 500],
    elevasi: [800, 2000],
    umur: 110
  },

  "Wortel": {
    suhu: [7, 16, 21, 26],
    rh: [60, 70, 85, 90],
    hujan: [400, 600],
    elevasi: [1000, 1800],
    umur: 110
  },

  "Padi": {
    suhu: [15, 25, 30, 35],
    rh: [65, 75, 85, 90],
    hujan: [1000, 1500],
    elevasi: [0, 800],
    umur: 150
  }
};

/* =========================================================
   3. DATA TANAH DAN ELEVASI WILAYAH
   ========================================================= */

const DATA_LINGKUNGAN_WILAYAH = {
  "Kab. Bogor": {
    elevasiMin: 15, elevasiMaks: 3019,
    tanah: ["Latosol", "Andosol", "Podsolik Merah Kuning", "Aluvial", "Regosol"],
    tekstur: "Liat hingga lempung berpasir"
  },
  "Kab. Sukabumi": {
    elevasiMin: 0, elevasiMaks: 2958,
    tanah: ["Latosol", "Podsolik Merah Kuning", "Andosol", "Aluvial", "Regosol"],
    tekstur: "Lempung berliat hingga liat"
  },
  "Kab. Cianjur": {
    elevasiMin: 0, elevasiMaks: 2962,
    tanah: ["Andosol", "Latosol", "Podsolik Merah Kuning", "Aluvial", "Grumusol"],
    tekstur: "Lempung berpasir hingga liat berat"
  },
  "Kab. Bandung": {
    elevasiMin: 500, elevasiMaks: 2600,
    tanah: ["Andosol", "Latosol", "Aluvial", "Regosol", "Gleisol"],
    tekstur: "Lempung berdebu hingga liat"
  },
  "Kab. Bandung Barat": {
    elevasiMin: 110, elevasiMaks: 2242,
    tanah: ["Andosol", "Latosol", "Podsolik", "Grumusol", "Regosol"],
    tekstur: "Lempung berpasir gembur hingga liat"
  },
  "Kab. Garut": {
    elevasiMin: 0, elevasiMaks: 2821,
    tanah: ["Andosol", "Regosol", "Latosol", "Podsolik Merah Kuning", "Aluvial"],
    tekstur: "Lempung berpasir vulkanik hingga berliat"
  },
  "Kab. Tasikmalaya": {
    elevasiMin: 0, elevasiMaks: 2168,
    tanah: ["Podsolik Merah Kuning", "Latosol", "Regosol", "Andosol", "Aluvial"],
    tekstur: "Lempung berpasir hingga liat berdebu"
  },
  "Kab. Ciamis": {
    elevasiMin: 30, elevasiMaks: 1784,
    tanah: ["Latosol", "Podsolik Merah Kuning", "Aluvial", "Regosol", "Grumusol"],
    tekstur: "Lempung berliat hingga liat"
  },
  "Kab. Kuningan": {
    elevasiMin: 35, elevasiMaks: 3078,
    tanah: ["Andosol", "Latosol", "Podsolik Merah Kuning", "Regosol", "Grumusol"],
    tekstur: "Lempung berpasir hingga liat"
  },
  "Kab. Cirebon": {
    elevasiMin: 0, elevasiMaks: 1300,
    tanah: ["Aluvial", "Grumusol", "Mediteran", "Latosol", "Regosol"],
    tekstur: "Liat hingga lempung berliat"
  },
  "Kab. Majalengka": {
    elevasiMin: 19, elevasiMaks: 3078,
    tanah: ["Aluvial", "Latosol", "Andosol", "Grumusol", "Podsolik Merah Kuning"],
    tekstur: "Liat hingga lempung gembur vulkanik"
  },
  "Kab. Sumedang": {
    elevasiMin: 25, elevasiMaks: 1684,
    tanah: ["Latosol", "Podsolik Merah Kuning", "Grumusol", "Regosol", "Aluvial"],
    tekstur: "Lempung berliat hingga liat"
  },
  "Kab. Indramayu": {
    elevasiMin: 0, elevasiMaks: 100,
    tanah: ["Aluvial", "Gleisol", "Grumusol", "Regosol Pantai"],
    tekstur: "Liat hingga lempung berdebu"
  },
  "Kab. Subang": {
    elevasiMin: 0, elevasiMaks: 2084,
    tanah: ["Aluvial", "Latosol", "Podsolik Merah Kuning", "Andosol", "Gleisol"],
    tekstur: "Liat hingga lempung berpasir"
  },
  "Kab. Purwakarta": {
    elevasiMin: 35, elevasiMaks: 2036,
    tanah: ["Latosol", "Podsolik Merah Kuning", "Grumusol", "Andosol", "Aluvial"],
    tekstur: "Liat hingga lempung berliat"
  },
  "Kab. Karawang": {
    elevasiMin: 0, elevasiMaks: 1291,
    tanah: ["Aluvial", "Gleisol", "Grumusol", "Latosol", "Regosol"],
    tekstur: "Liat berat hingga lempung berliat"
  },
  "Kab. Bekasi": {
    elevasiMin: 0, elevasiMaks: 115,
    tanah: ["Aluvial", "Gleisol", "Latosol", "Podsolik Merah Kuning"],
    tekstur: "Liat hingga lempung berdebu"
  },
  "Kab. Pangandaran": {
    elevasiMin: 0, elevasiMaks: 1000,
    tanah: ["Podsolik Merah Kuning", "Mediteran", "Latosol", "Aluvial"],
    tekstur: "Liat hingga lempung berliat"
  },
  "Kota Bogor": {
    elevasiMin: 190, elevasiMaks: 330,
    tanah: ["Latosol Coklat Kemerahan", "Regosol", "Aluvial"],
    tekstur: "Liat hingga lempung berliat"
  },
  "Kota Sukabumi": {
    elevasiMin: 500, elevasiMaks: 700,
    tanah: ["Latosol", "Andosol", "Regosol"],
    tekstur: "Lempung berliat hingga lempung berpasir"
  },
  "Kota Bandung": {
    elevasiMin: 675, elevasiMaks: 1050,
    tanah: ["Aluvial", "Gleisol", "Latosol", "Andosol"],
    tekstur: "Liat berdebu hingga lempung berpasir"
  },
  "Kota Cirebon": {
    elevasiMin: 0, elevasiMaks: 148,
    tanah: ["Aluvial", "Regosol", "Grumusol", "Mediteran"],
    tekstur: "Liat hingga lempung berpasir"
  },
  "Kota Bekasi": {
    elevasiMin: 11, elevasiMaks: 81,
    tanah: ["Aluvial", "Latosol", "Podsolik Merah Kuning"],
    tekstur: "Liat hingga lempung berliat"
  },
  "Kota Depok": {
    elevasiMin: 50, elevasiMaks: 140,
    tanah: ["Latosol Merah/Coklat", "Aluvial", "Podsolik"],
    tekstur: "Liat hingga lempung berliat"
  },
  "Kota Cimahi": {
    elevasiMin: 685, elevasiMaks: 1040,
    tanah: ["Latosol", "Andosol", "Aluvial"],
    tekstur: "Lempung berliat hingga lempung berpasir"
  },
  "Kota Tasikmalaya": {
    elevasiMin: 200, elevasiMaks: 503,
    tanah: ["Regosol", "Latosol", "Podsolik Merah Kuning", "Aluvial"],
    tekstur: "Lempung berpasir hingga lempung berliat"
  },
  "Kota Banjar": {
    elevasiMin: 18, elevasiMaks: 250,
    tanah: ["Aluvial", "Podsolik Merah Kuning", "Latosol"],
    tekstur: "Liat hingga lempung berliat"
  }
};

/* =========================================================
   4. PREFERENSI TANAH TANAMAN
   ========================================================= */

const PARAMETER_TANAH_TANAMAN = {
  "Cabai": {
    tanah: ["Andosol", "Regosol", "Latosol", "Aluvial"],
    tekstur: ["lempung berpasir", "lempung", "lempung berliat"]
  },
  "Jagung": {
    tanah: ["Andosol", "Latosol", "Grumusol", "Aluvial", "Regosol"],
    tekstur: ["lempung", "lempung berdebu", "lempung berliat", "lempung berpasir"]
  },
  "Kentang": {
    tanah: ["Andosol", "Regosol"],
    tekstur: ["lempung berpasir", "lempung berdebu", "lempung"]
  },
  "Tomat": {
    tanah: ["Andosol", "Regosol", "Latosol", "Aluvial"],
    tekstur: ["lempung berpasir", "lempung", "lempung berdebu"]
  },
  "Kubis": {
    tanah: ["Andosol", "Regosol", "Latosol"],
    tekstur: ["lempung", "lempung berdebu", "lempung berliat"]
  },
  "Wortel": {
    tanah: ["Andosol", "Regosol"],
    tekstur: ["lempung berpasir", "lempung berdebu"]
  },
  "Padi": {
    tanah: ["Aluvial", "Gleisol", "Latosol", "Grumusol", "Regosol"],
    tekstur: ["liat", "lempung berliat", "lempung berdebu"]
  }
};

/* =========================================================
   5. BOBOT PENILAIAN IKLIM
   ========================================================= */

const BOBOT = {
  suhu: 35,
  kelembapan: 25,
  hujan: 40
};

/* =========================================================
   6. FUNGSI DASAR
   ========================================================= */

function escapeHtml(nilai) {
  return String(nilai ?? "").replace(/[&<>"']/g, karakter => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  })[karakter]);
}

function formatAngka(nilai, desimal = 2) {
  if (nilai === null || nilai === undefined || !Number.isFinite(nilai)) {
    return "—";
  }

  return nilai.toLocaleString("id-ID", {
    minimumFractionDigits: desimal,
    maximumFractionDigits: desimal
  });
}

function ambilRataRata(nilai) {
  const valid = nilai.filter(Number.isFinite);

  return valid.length
    ? valid.reduce((a, b) => a + b, 0) / valid.length
    : null;
}

function ambilMinimum(nilai) {
  const valid = nilai.filter(Number.isFinite);
  return valid.length ? Math.min(...valid) : null;
}

function ambilMaksimum(nilai) {
  const valid = nilai.filter(Number.isFinite);
  return valid.length ? Math.max(...valid) : null;
}

function normalisasiNama(nilai) {
  return String(nilai ?? "")
    .trim()
    .toLowerCase()
    .replace(/\s+/g, " ");
}

function normalisasiTeks(nilai) {
  return String(nilai ?? "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function ambilNilaiBaris(baris, namaKolom) {
  const kunci = Object.keys(baris).find(
    item => item.trim().toUpperCase() === namaKolom.toUpperCase()
  );

  if (!kunci) return null;

  const nilai = String(baris[kunci] ?? "").trim();

  if (!nilai || nilai === "-") return null;

  const angka = Number(nilai.replace(",", "."));

  // Nilai -999 dan kode negatif ekstrem dianggap data hilang.
  if (!Number.isFinite(angka) || angka <= -900) return null;

  return angka;
}

/* =========================================================
   7. PEMBACA CSV
   ========================================================= */

function parseCSV(teks) {
  const baris = [];
  let kolom = [];
  let nilai = "";
  let dalamKutip = false;

  for (let i = 0; i < teks.length; i++) {
    const karakter = teks[i];
    const berikutnya = teks[i + 1];

    if (karakter === '"') {
      if (dalamKutip && berikutnya === '"') {
        nilai += '"';
        i++;
      } else {
        dalamKutip = !dalamKutip;
      }
    } else if (karakter === "," && !dalamKutip) {
      kolom.push(nilai.trim());
      nilai = "";
    } else if (
      (karakter === "\n" || karakter === "\r") &&
      !dalamKutip
    ) {
      if (karakter === "\r" && berikutnya === "\n") i++;

      kolom.push(nilai.trim());

      if (kolom.some(item => item !== "")) {
        baris.push(kolom);
      }

      kolom = [];
      nilai = "";
    } else {
      nilai += karakter;
    }
  }

  if (nilai !== "" || kolom.length) {
    kolom.push(nilai.trim());

    if (kolom.some(item => item !== "")) {
      baris.push(kolom);
    }
  }

  if (baris.length < 2) {
    throw new Error("CSV tidak memiliki data yang cukup.");
  }

  const header = baris[0].map(item =>
    item.replace(/^\uFEFF/, "").trim()
  );

  return baris.slice(1).map(item => {
    const objek = {};

    header.forEach((nama, indeks) => {
      objek[nama] = item[indeks] ?? "";
    });

    return objek;
  });
}

/* =========================================================
   8. PEMBACA TANGGAL
   ========================================================= */

function parseTanggal(nilai) {
  if (!nilai) return null;

  const teks = String(nilai).trim();
  let hasil;
  let tahun;
  let bulan;
  let hari;

  const iso = teks.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
  const mdy = teks.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);

  if (iso) {
    tahun = Number(iso[1]);
    bulan = Number(iso[2]);
    hari = Number(iso[3]);
  } else if (mdy) {
    bulan = Number(mdy[1]);
    hari = Number(mdy[2]);
    tahun = Number(mdy[3]);
  } else {
    return null;
  }

  if (
    bulan < 1 || bulan > 12 ||
    hari < 1 || hari > 31
  ) {
    return null;
  }

  hasil = new Date(tahun, bulan - 1, hari);

  // Mencegah tanggal tidak valid seperti 30 Februari.
  if (
    hasil.getFullYear() !== tahun ||
    hasil.getMonth() !== bulan - 1 ||
    hasil.getDate() !== hari
  ) {
    return null;
  }

  return hasil;
}

function formatTanggal(tanggal) {
  return tanggal.toLocaleDateString("id-ID", {
    day: "2-digit",
    month: "long",
    year: "numeric"
  });
}

/* =========================================================
   9. PEMBERSIHAN DATA IKLIM
   ========================================================= */

function bersihkanDataIklim(dataMentah) {
  return dataMentah.map(baris => {
    const tanggal = parseTanggal(
      baris.Tanggal ?? baris.DATE ?? baris.date
    );

    if (!tanggal) return null;

    const suhuMax = ambilNilaiBaris(baris, "T2M_MAX");
    const suhuMin = ambilNilaiBaris(baris, "T2M_MIN");

    let suhuRata = ambilNilaiBaris(baris, "T2M");

    if (suhuRata === null && suhuMax !== null && suhuMin !== null) {
      suhuRata = (suhuMax + suhuMin) / 2;
    }

    return {
      tahun: tanggal.getFullYear(),
      bulan: tanggal.getMonth() + 1,
      tanggal,
      doy: ambilNilaiBaris(baris, "DOY"),
      radiasi: ambilNilaiBaris(baris, "ALLSKY_SFC_SW_DWN"),
      rentangSuhu: ambilNilaiBaris(baris, "T2M_RANGE"),
      suhuMax,
      suhuMin,
      suhuRata,
      kelembapan: ambilNilaiBaris(baris, "RH2M"),
      angin: ambilNilaiBaris(baris, "WS2M"),
      hujan: ambilNilaiBaris(baris, "PRECTOTCORR")
    };
  })
  .filter(Boolean)
  .sort((a, b) => a.tanggal - b.tanggal);
}

/* =========================================================
   10. MENGAMBIL DATA WILAYAH
   ========================================================= */

async function ambilDataIklimWilayah(namaWilayah) {
  const pasangan = Object.entries(DAFTAR_WILAYAH).find(
    ([nama]) =>
      normalisasiNama(nama) === normalisasiNama(namaWilayah)
  );

  if (!pasangan) {
    throw new Error("Wilayah tidak ditemukan dalam daftar AgroMatch.");
  }

  const respons = await fetch(`./data/iklim/${pasangan[1]}`);

  if (!respons.ok) {
    throw new Error(`File ${pasangan[1]} tidak ditemukan.`);
  }

  const data = bersihkanDataIklim(
    parseCSV(await respons.text())
  );

  if (!data.length) {
    throw new Error("Tidak ditemukan data tanggal yang valid.");
  }

  return data;
}

/* =========================================================
   11. STATISTIK IKLIM KESELURUHAN
   ========================================================= */

function hitungStatistikIklim(data) {
  const tahun = data.map(d => d.tahun);

  const dataHujanValid = data.filter(
    d => d.hujan !== null
  );

  return {
    jumlahHari: data.length,
    tahunAwal: Math.min(...tahun),
    tahunAkhir: Math.max(...tahun),

    suhuRata: ambilRataRata(data.map(d => d.suhuRata)),
    suhuMax: ambilRataRata(data.map(d => d.suhuMax)),
    suhuMin: ambilRataRata(data.map(d => d.suhuMin)),

    kelembapan: ambilRataRata(data.map(d => d.kelembapan)),
    radiasi: ambilRataRata(data.map(d => d.radiasi)),
    angin: ambilRataRata(data.map(d => d.angin)),

    hujanTotal: dataHujanValid.reduce(
      (total, d) => total + d.hujan, 0
    ),

    hujanRata: ambilRataRata(data.map(d => d.hujan)),
    hujanMax: ambilMaksimum(data.map(d => d.hujan))
  };
}

/* =========================================================
   12. REKAP KLIMATOLOGI BULANAN
   ========================================================= */

function hitungRekapBulanan(data) {
  return NAMA_BULAN.map((namaBulan, indeks) => {
    const bulan = indeks + 1;

    const kelompok = data.filter(
      d => d.bulan === bulan
    );

    const perTahun = {};

    kelompok.forEach(d => {
      if (d.hujan === null) return;

      if (!perTahun[d.tahun]) {
        perTahun[d.tahun] = 0;
      }

      perTahun[d.tahun] += d.hujan;
    });

    const totalHujan = Object.values(perTahun);

    return {
      bulan,
      namaBulan,
      jumlahHari: kelompok.length,

      suhuRata: ambilRataRata(
        kelompok.map(d => d.suhuRata)
      ),

      suhuMax: ambilRataRata(
        kelompok.map(d => d.suhuMax)
      ),

      suhuMin: ambilRataRata(
        kelompok.map(d => d.suhuMin)
      ),

      kelembapan: ambilRataRata(
        kelompok.map(d => d.kelembapan)
      ),

      radiasi: ambilRataRata(
        kelompok.map(d => d.radiasi)
      ),

      angin: ambilRataRata(
        kelompok.map(d => d.angin)
      ),

      hujan: ambilRataRata(totalHujan)
    };
  });
}

/* =========================================================
   13. ANALISIS SIKLUS PERTUMBUHAN TANAMAN

   Siklus dimulai tanggal 1 bulan terpilih.
   Satu siklus harus memiliki data harian lengkap untuk:
   - Curah hujan
   - Suhu rata-rata
   - Kelembapan relatif

   Radiasi dan angin bersifat informasi tambahan.
   ========================================================= */

/* =========================================================
   13. ANALISIS SIKLUS PERTUMBUHAN TANAMAN
   Siklus dimulai pada tanggal dan bulan yang dipilih.
   Tanggal tersebut diterapkan pada setiap tahun historis.
   Hanya siklus dengan data harian lengkap yang dihitung.
   ========================================================= */

function buatPetaTanggal(data) {
  const peta = new Map();

  data.forEach(item => {
    const tanggal = new Date(
      item.tanggal.getFullYear(),
      item.tanggal.getMonth(),
      item.tanggal.getDate()
    );

    peta.set(tanggal.getTime(), item);
  });

  return peta;
}

function hitungSiklusTanam(data, tanggalReferensi, umurTanaman) {
  if (!data.length) return [];

  if (!(tanggalReferensi instanceof Date) ||
      Number.isNaN(tanggalReferensi.getTime())) {
    throw new Error("Tanggal mulai tanam tidak valid.");
  }

  const hariMulai = tanggalReferensi.getDate();
  const bulanMulai = tanggalReferensi.getMonth();

  const petaTanggal = buatPetaTanggal(data);

  const tahunAwal = Math.min(...data.map(d => d.tahun));
  const tahunAkhir = Math.max(...data.map(d => d.tahun));

  const hasilSiklus = [];

  for (let tahun = tahunAwal; tahun <= tahunAkhir; tahun++) {
    // Membuat tanggal mulai dengan hari dan bulan yang sama.
    const tanggalMulai = new Date(
      tahun,
      bulanMulai,
      hariMulai
    );

    // Melewati tanggal yang tidak tersedia pada tahun tertentu,
    // misalnya 29 Februari pada tahun bukan kabisat.
    if (
      tanggalMulai.getFullYear() !== tahun ||
      tanggalMulai.getMonth() !== bulanMulai ||
      tanggalMulai.getDate() !== hariMulai
    ) {
      continue;
    }

    const tanggalAkhir = new Date(tanggalMulai);
    tanggalAkhir.setDate(
      tanggalAkhir.getDate() + umurTanaman - 1
    );

    const kelompok = [];
    let lengkap = true;

    for (let hari = 0; hari < umurTanaman; hari++) {
      const tanggal = new Date(tanggalMulai);
      tanggal.setDate(tanggal.getDate() + hari);

      const item = petaTanggal.get(tanggal.getTime());

      if (
        !item ||
        item.hujan === null ||
        item.suhuRata === null ||
        item.kelembapan === null
      ) {
        lengkap = false;
        break;
      }

      kelompok.push(item);
    }

    if (!lengkap || kelompok.length !== umurTanaman) {
      continue;
    }

    hasilSiklus.push({
      tahunTanam: tahun,
      tanggalMulai,
      tanggalAkhir,
      jumlahHari: kelompok.length,

      suhuRata: ambilRataRata(
        kelompok.map(d => d.suhuRata)
      ),

      suhuMin: ambilRataRata(
        kelompok.map(d => d.suhuMin)
      ),

      suhuMax: ambilRataRata(
        kelompok.map(d => d.suhuMax)
      ),

      kelembapan: ambilRataRata(
        kelompok.map(d => d.kelembapan)
      ),

      radiasi: ambilRataRata(
        kelompok.map(d => d.radiasi)
      ),

      angin: ambilRataRata(
        kelompok.map(d => d.angin)
      ),

      hujanTotal: kelompok.reduce(
        (total, d) => total + d.hujan, 0
      )
    });
  }

  return hasilSiklus;
}

/* =========================================================
   14. RINGKASAN ANTARSIKLUS TANAM
   ========================================================= */

function ringkasSiklusTanam(siklus) {
  if (!siklus.length) return null;

  return {
    jumlahSiklus: siklus.length,

    tahunAwal: Math.min(
      ...siklus.map(d => d.tahunTanam)
    ),

    tahunAkhir: Math.max(
      ...siklus.map(d => d.tahunTanam)
    ),

    suhuRata: ambilRataRata(
      siklus.map(d => d.suhuRata)
    ),

    suhuMin: ambilRataRata(
      siklus.map(d => d.suhuMin)
    ),

    suhuMax: ambilRataRata(
      siklus.map(d => d.suhuMax)
    ),

    kelembapan: ambilRataRata(
      siklus.map(d => d.kelembapan)
    ),

    radiasi: ambilRataRata(
      siklus.map(d => d.radiasi)
    ),

    angin: ambilRataRata(
      siklus.map(d => d.angin)
    ),

    hujanRata: ambilRataRata(
      siklus.map(d => d.hujanTotal)
    ),

    hujanMinimum: ambilMinimum(
      siklus.map(d => d.hujanTotal)
    ),

    hujanMaksimum: ambilMaksimum(
      siklus.map(d => d.hujanTotal)
    )
  };
}

/* =========================================================
   15. KLASIFIKASI PARAMETER
   ========================================================= */

function klasifikasiRentang(nilai, batas) {
  if (nilai === null || !Number.isFinite(nilai)) {
    return {
      kelas: "Belum dinilai",
      skor: null
    };
  }

  const [bawah, optimumBawah, optimumAtas, atas] = batas;

  if (nilai >= optimumBawah && nilai <= optimumAtas) {
    return { kelas: "S1", skor: 100 };
  }

  if (nilai >= bawah && nilai <= atas) {
    return { kelas: "S2", skor: 80 };
  }

  const toleransiBawah =
    bawah - (optimumBawah - bawah);

  const toleransiAtas =
    atas + (atas - optimumAtas);

  if (
    nilai >= toleransiBawah &&
    nilai <= toleransiAtas
  ) {
    return { kelas: "S3", skor: 60 };
  }

  return { kelas: "N", skor: 0 };
}

function klasifikasiRentangSederhana(nilai, batas) {
  if (nilai === null || !Number.isFinite(nilai)) {
    return {
      kelas: "Belum dinilai",
      skor: null
    };
  }

  const [bawah, atas] = batas;
  const lebar = atas - bawah;

  if (nilai >= bawah && nilai <= atas) {
    return { kelas: "S1", skor: 100 };
  }

  if (
    nilai >= bawah - lebar * 0.2 &&
    nilai <= atas + lebar * 0.2
  ) {
    return { kelas: "S2", skor: 80 };
  }

  if (
    nilai >= bawah - lebar * 0.4 &&
    nilai <= atas + lebar * 0.4
  ) {
    return { kelas: "S3", skor: 60 };
  }

  return { kelas: "N", skor: 0 };
}

/* =========================================================
   16. ANALISIS TANAH DAN ELEVASI
   ========================================================= */

function analisisTanahWilayah(namaWilayah, namaTanaman) {
  const lingkungan = DATA_LINGKUNGAN_WILAYAH[namaWilayah];
  const kriteria = PARAMETER_TANAH_TANAMAN[namaTanaman];
  const parameter = PARAMETER_TANAMAN[namaTanaman];

  if (!lingkungan || !kriteria) {
    return {
      tanahCocok: [],
      elevasiCocok: false,
      statusTanah: "Data belum tersedia",
      statusElevasi: "Data belum tersedia"
    };
  }

  const tanahCocok = lingkungan.tanah.filter(jenis =>
    kriteria.tanah.some(preferensi =>
      normalisasiTeks(jenis).includes(
        normalisasiTeks(preferensi)
      )
    )
  );

  const teksTekstur = normalisasiTeks(
    lingkungan.tekstur
  );

  const teksturCocok = kriteria.tekstur.filter(tekstur =>
    teksTekstur.includes(normalisasiTeks(tekstur))
  );

  const elevasiCocok =
    lingkungan.elevasiMaks >= parameter.elevasi[0] &&
    lingkungan.elevasiMin <= parameter.elevasi[1];

  return {
    tanahWilayah: lingkungan.tanah,
    tanahCocok,
    teksturWilayah: lingkungan.tekstur,
    teksturCocok,

    elevasiMin: lingkungan.elevasiMin,
    elevasiMaks: lingkungan.elevasiMaks,

    elevasiTanaman: parameter.elevasi,
    elevasiCocok,

    statusTanah: tanahCocok.length
      ? "Terdapat jenis tanah yang sesuai"
      : "Tidak ditemukan kecocokan pada daftar tanah",

    statusTekstur: teksturCocok.length
      ? "Terdapat indikasi tekstur yang sesuai"
      : "Belum ditemukan kecocokan tekstur",

    statusElevasi: elevasiCocok
      ? "Rentang elevasi wilayah beririsan dengan rentang acuan tanaman"
      : "Rentang elevasi wilayah tidak beririsan dengan rentang acuan tanaman"
  };
}

/* =========================================================
   17. ANALISIS KESESUAIAN AGROKLIMAT

   Setiap siklus dinilai secara terpisah.
   Skor akhir merupakan rata-rata skor seluruh siklus.
   ========================================================= */

function hitungKesesuaian(
  namaWilayah,
  namaTanaman,
  siklus
) {
  const parameter = PARAMETER_TANAMAN[namaTanaman];

  if (!parameter || !siklus || !siklus.length) {
    throw new Error("Parameter atau data siklus belum tersedia.");
  }

  const hasilPerSiklus = siklus.map(item => {
    const hasilParameter = {
      suhu: klasifikasiRentang(
        item.suhuRata,
        parameter.suhu
      ),

      kelembapan: klasifikasiRentang(
        item.kelembapan,
        parameter.rh
      ),

      hujan: klasifikasiRentangSederhana(
        item.hujanTotal,
        parameter.hujan
      )
    };

    let totalSkor = 0;
    let totalBobot = 0;

    Object.entries(hasilParameter).forEach(([nama, hasil]) => {
      if (hasil.skor !== null) {
        totalSkor += hasil.skor * BOBOT[nama];
        totalBobot += BOBOT[nama];
      }
    });

    return {
      tahunTanam: item.tahunTanam,
      skor: totalBobot > 0
        ? totalSkor / totalBobot
        : null,
      parameter: hasilParameter
    };
  });

  const skorValid = hasilPerSiklus
    .map(item => item.skor)
    .filter(Number.isFinite);

  const skor = ambilRataRata(skorValid);

  const hasilParameter = {};

  ["suhu", "kelembapan", "hujan"].forEach(nama => {
    const skorParameter = hasilPerSiklus
      .map(item => item.parameter[nama].skor)
      .filter(Number.isFinite);

    const rataSkor = ambilRataRata(skorParameter);

    let kelas = "Belum dinilai";

    if (rataSkor !== null) {
      if (rataSkor >= 90) kelas = "S1";
      else if (rataSkor >= 75) kelas = "S2";
      else if (rataSkor >= 60) kelas = "S3";
      else kelas = "N";
    }

    hasilParameter[nama] = {
      skor: rataSkor,
      kelas: kelas
    };
  });

  let kelas = "Belum dapat ditentukan";

  if (skor !== null) {
    if (skor >= 90) kelas = "S1";
    else if (skor >= 75) kelas = "S2";
    else if (skor >= 60) kelas = "S3";
    else kelas = "N";
  }

  return {
    skor,
    kelas,
    parameter: hasilParameter,
    hasilPerSiklus,

    skorMinimum: ambilMinimum(skorValid),
    skorMaksimum: ambilMaksimum(skorValid),

    tanah: analisisTanahWilayah(
      namaWilayah,
      namaTanaman
    )
  };
}

/* =========================================================
   18. TAMPILAN HASIL ANALISIS
   ========================================================= */

function tampilkanHasilAnalisis(
  namaWilayah,
  namaTanaman,
  tanggalMulai,
  statistik,
  rekap,
  siklus,
  statistikSiklus
) {
  const elemenHasil = document.getElementById("hasil");
  const hasilTanaman = document.getElementById("hasil-tanaman");
  const hasilLokasi = document.getElementById("hasil-lokasi");
  const hasilSkor = document.getElementById("hasil-skor");
  const hasilStatus = document.getElementById("hasil-status");
  const hasilKeterangan = document.getElementById("hasil-keterangan");
  const faktorAnalisis = document.getElementById("faktor-analisis");

  const parameterTanaman = PARAMETER_TANAMAN[namaTanaman];

  const kesesuaian = hitungKesesuaian(
    namaWilayah,
    namaTanaman,
    siklus
  );

  if (elemenHasil) elemenHasil.hidden = false;

  if (hasilTanaman) {
    hasilTanaman.textContent = namaTanaman;
  }

  if (hasilLokasi) {
    hasilLokasi.textContent = namaWilayah;
  }

  if (hasilSkor) {
    hasilSkor.textContent = kesesuaian.skor === null
      ? "—"
      : `${formatAngka(kesesuaian.skor)} / 100`;
  }

  if (hasilStatus) {
    hasilStatus.textContent = kesesuaian.kelas;
  }

  if (hasilKeterangan) {
    const tanggalTampilan = tanggalMulai.toLocaleDateString(
      "id-ID",
      {
        day: "numeric",
        month: "long"
      }
    );

    hasilKeterangan.innerHTML = `
      Analisis kesesuaian iklim untuk <strong>${escapeHtml(namaTanaman)}</strong>
      di <strong>${escapeHtml(namaWilayah)}</strong>, dengan tanggal awal
      <strong>${tanggalTampilan}</strong>. Tanggal dan bulan ini diterapkan
      pada setiap tahun dalam data historis. Perhitungan mencakup satu
      siklus pertumbuhan selama <strong>${parameterTanaman.umur} hari</strong>.
      Hasil diringkas dari <strong>${statistikSiklus.jumlahSiklus} siklus tanam
      historis</strong> yang memiliki data lengkap pada periode
      <strong>${statistikSiklus.tahunAwal}–${statistikSiklus.tahunAkhir}</strong>.
      Skor akhir merupakan rata-rata skor dari seluruh siklus tersebut.
    `;
  }

  if (!faktorAnalisis) return;

  /* -----------------------------------------
     TABEL KESESUAIAN IKLIM
     ----------------------------------------- */

  const namaParameter = {
    suhu: "Suhu rata-rata selama siklus",
    kelembapan: "Kelembapan relatif rata-rata",
    hujan: "Akumulasi curah hujan siklus"
  };

  const nilaiParameter = {
    suhu: `${formatAngka(statistikSiklus.suhuRata)} °C`,
    kelembapan: `${formatAngka(statistikSiklus.kelembapan)} %`,
    hujan: `${formatAngka(statistikSiklus.hujanRata)} mm/siklus`
  };

  const tabelKesesuaian = `
    <h3>Hasil Kesesuaian Agroklimat</h3>

    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Parameter</th>
            <th>Nilai rata-rata</th>
            <th>Kelas</th>
            <th>Skor rata-rata</th>
          </tr>
        </thead>

        <tbody>
          ${Object.entries(kesesuaian.parameter).map(([nama, hasil]) => `
            <tr>
              <td>${namaParameter[nama]}</td>
              <td>${nilaiParameter[nama]}</td>
              <td>${hasil.kelas}</td>
              <td>${hasil.skor === null ? "—" : formatAngka(hasil.skor)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>

    <p>
      <strong>Skor kesesuaian iklim:</strong>
      ${kesesuaian.skor === null
        ? "Belum tersedia"
        : formatAngka(kesesuaian.skor) + " / 100"}
    </p>

    <p>
      <strong>Kelas kesesuaian iklim:</strong>
      ${kesesuaian.kelas}
    </p>

    <p>
      <strong>Rentang skor antarsiklus:</strong>
      ${formatAngka(kesesuaian.skorMinimum)}–
      ${formatAngka(kesesuaian.skorMaksimum)}
    </p>

    <p class="disclaimer">
      Skor akhir merupakan rata-rata skor setiap siklus historis. Penilaian menggunakan suhu (35%), kelembapan relatif (25%), dan curah hujan (40%). Kelas S1 berarti sangat sesuai, S2 cukup sesuai, S3 sesuai marginal, dan N tidak sesuai berdasarkan rentang acuan yang digunakan. Informasi tanah dan elevasi ditampilkan terpisah dan tidak masuk ke dalam skor kesesuaian iklim.
    </p>
  `;

  /* -----------------------------------------
     TABEL TANAH DAN ELEVASI
     ----------------------------------------- */

  const tanah = kesesuaian.tanah;

  const tabelTanah = `
    <h3>Informasi Tanah dan Elevasi</h3>

    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Parameter</th>
            <th>Informasi Wilayah</th>
            <th>Hasil Pemeriksaan</th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td>Jenis tanah dominan</td>
            <td>${escapeHtml(
              (tanah.tanahWilayah || []).join(", ")
            )}</td>
            <td>${escapeHtml(
              (tanah.tanahCocok || []).join(", ") || "Tidak ditemukan"
            )}</td>
          </tr>

          <tr>
            <td>Tekstur tanah</td>
            <td>${escapeHtml(tanah.teksturWilayah || "—")}</td>
            <td>${escapeHtml(
              (tanah.teksturCocok || []).join(", ") || "Belum ditemukan"
            )}</td>
          </tr>

          <tr>
            <td>Rentang elevasi wilayah</td>
            <td>
              ${formatAngka(tanah.elevasiMin, 0)}–
              ${formatAngka(tanah.elevasiMaks, 0)} mdpl
            </td>
            <td>${escapeHtml(tanah.statusElevasi || "—")}</td>
          </tr>

          <tr>
            <td>Rentang elevasi acuan tanaman</td>
            <td>
              ${parameterTanaman.elevasi[0]}–
              ${parameterTanaman.elevasi[1]} mdpl
            </td>
            <td>
              ${tanah.elevasiCocok ? "Beririsan" : "Tidak beririsan"}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="disclaimer">
      Informasi tanah dan elevasi merupakan gambaran umum tingkat
      kabupaten/kota. Kecocokan jenis tanah dan irisan elevasi
      belum membuktikan kesesuaian pada setiap lahan pertanian.
      Tekstur dan drainase perlu diverifikasi melalui data lapangan
      atau peta tanah yang lebih terperinci.
    </p>
  `;

  /* -----------------------------------------
     RINGKASAN SIKLUS TANAM
     ----------------------------------------- */

  const tabelSiklus = `
    <h3>Ringkasan Siklus Tanam Historis</h3>

    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Parameter</th>
            <th>Rata-rata antarsiklus</th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td>Jumlah siklus lengkap</td>
            <td>${statistikSiklus.jumlahSiklus} siklus</td>
          </tr>

          <tr>
            <td>Periode tahun tanam</td>
            <td>
              ${statistikSiklus.tahunAwal}–
              ${statistikSiklus.tahunAkhir}
            </td>
          </tr>

          <tr>
            <td>Suhu rata-rata</td>
            <td>${formatAngka(statistikSiklus.suhuRata)} °C</td>
          </tr>

          <tr>
            <td>Suhu minimum rata-rata</td>
            <td>${formatAngka(statistikSiklus.suhuMin)} °C</td>
          </tr>

          <tr>
            <td>Suhu maksimum rata-rata</td>
            <td>${formatAngka(statistikSiklus.suhuMax)} °C</td>
          </tr>

          <tr>
            <td>Kelembapan relatif</td>
            <td>${formatAngka(statistikSiklus.kelembapan)} %</td>
          </tr>

          <tr>
            <td>Curah hujan rata-rata per siklus</td>
            <td>${formatAngka(statistikSiklus.hujanRata)} mm</td>
          </tr>

          <tr>
            <td>Curah hujan minimum antarsiklus</td>
            <td>${formatAngka(statistikSiklus.hujanMinimum)} mm</td>
          </tr>

          <tr>
            <td>Curah hujan maksimum antarsiklus</td>
            <td>${formatAngka(statistikSiklus.hujanMaksimum)} mm</td>
          </tr>

          <tr>
            <td>Radiasi matahari rata-rata</td>
            <td>${formatAngka(statistikSiklus.radiasi)} kWh/m²/hari</td>
          </tr>

          <tr>
            <td>Kecepatan angin rata-rata</td>
            <td>${formatAngka(statistikSiklus.angin)} m/s</td>
          </tr>
        </tbody>
      </table>
    </div>

    <p class="disclaimer">
      Nilai merupakan rata-rata dari seluruh siklus tanam historis
      yang memiliki data lengkap, bukan rata-rata seluruh data
      harian selama 2000–2025.
    </p>
  `;

  /* -----------------------------------------
     TABEL DETAIL PER TAHUN
     ----------------------------------------- */

  const tabelDetailSiklus = `
    <h3>Data Setiap Siklus Tanam</h3>

    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Tahun tanam</th>
            <th>Tanggal mulai</th>
            <th>Tanggal akhir</th>
            <th>Suhu (°C)</th>
            <th>RH (%)</th>
            <th>Hujan (mm)</th>
            <th>Skor</th>
            <th>Kelas</th>
          </tr>
        </thead>

        <tbody>
          ${siklus.map(item => {
            const hasil = kesesuaian.hasilPerSiklus.find(
              data => data.tahunTanam === item.tahunTanam
            );

            let kelasSiklus = "—";

            if (hasil && hasil.skor !== null) {
              if (hasil.skor >= 90) kelasSiklus = "S1";
              else if (hasil.skor >= 75) kelasSiklus = "S2";
              else if (hasil.skor >= 60) kelasSiklus = "S3";
              else kelasSiklus = "N";
            }

            return `
              <tr>
                <td>${item.tahunTanam}</td>
                <td>${formatTanggal(item.tanggalMulai)}</td>
                <td>${formatTanggal(item.tanggalAkhir)}</td>
                <td>${formatAngka(item.suhuRata)}</td>
                <td>${formatAngka(item.kelembapan)}</td>
                <td>${formatAngka(item.hujanTotal)}</td>
                <td>${hasil ? formatAngka(hasil.skor) : "—"}</td>
                <td>${kelasSiklus}</td>
              </tr>
            `;
          }).join("")}
        </tbody>
      </table>
    </div>
  `;

  /* -----------------------------------------
     STATISTIK IKLIM KESELURUHAN
     ----------------------------------------- */

  const daftarStatistik = [
    ["Jumlah data harian", `${statistik.jumlahHari.toLocaleString("id-ID")} hari`],
    ["Periode data", `${statistik.tahunAwal}–${statistik.tahunAkhir}`],
    ["Suhu rata-rata keseluruhan", `${formatAngka(statistik.suhuRata)} °C`],
    ["Suhu maksimum rata-rata", `${formatAngka(statistik.suhuMax)} °C`],
    ["Suhu minimum rata-rata", `${formatAngka(statistik.suhuMin)} °C`],
    ["Kelembapan relatif", `${formatAngka(statistik.kelembapan)} %`],
    ["Radiasi matahari", `${formatAngka(statistik.radiasi)} kWh/m²/hari`],
    ["Kecepatan angin", `${formatAngka(statistik.angin)} m/s`],
    ["Curah hujan kumulatif", `${formatAngka(statistik.hujanTotal)} mm`],
    ["Curah hujan harian rata-rata", `${formatAngka(statistik.hujanRata)} mm/hari`],
    ["Curah hujan harian maksimum", `${formatAngka(statistik.hujanMax)} mm`]
  ];

  const tabelStatistik = `
    <h3>Statistik Iklim Keseluruhan</h3>

    <div class="table-responsive">
      <table>
        <thead>
          <tr><th>Parameter</th><th>Nilai</th></tr>
        </thead>

        <tbody>
          ${daftarStatistik.map(item => `
            <tr>
              <td>${escapeHtml(item[0])}</td>
              <td>${escapeHtml(item[1])}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;

  /* -----------------------------------------
     KLIMATOLOGI BULANAN
     ----------------------------------------- */

  const tabelBulanan = `
    <h3>Rata-rata Klimatologi Bulanan</h3>

    <div class="table-responsive">
      <table>
        <thead>
          <tr>
            <th>Bulan</th>
            <th>Suhu (°C)</th>
            <th>RH (%)</th>
            <th>Hujan (mm/bulan)</th>
            <th>Radiasi</th>
            <th>Angin (m/s)</th>
          </tr>
        </thead>

        <tbody>
          ${rekap.map(item => `
            <tr>
              <td>${item.namaBulan}</td>
              <td>${formatAngka(item.suhuRata)}</td>
              <td>${formatAngka(item.kelembapan)}</td>
              <td>${formatAngka(item.hujan)}</td>
              <td>${formatAngka(item.radiasi)}</td>
              <td>${formatAngka(item.angin)}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>

    <p class="disclaimer">
      Curah hujan bulanan merupakan rata-rata akumulasi hujan
      bulanan antar tahun. Parameter lainnya merupakan rata-rata
      harian pada bulan yang sama.
    </p>
  `;

  faktorAnalisis.innerHTML = [
    ["01", "Kesesuaian agroklimat", tabelKesesuaian],
    ["02", "Kondisi tanah dan elevasi", tabelTanah],
    ["03", "Ringkasan siklus tanam", tabelSiklus],
    ["04", "Rincian setiap tahun", tabelDetailSiklus],
    ["05", "Statistik iklim keseluruhan", tabelStatistik],
    ["06", "Pola klimatologi bulanan", tabelBulanan]
  ].map(([nomor, judul, konten]) => `
    <section class="result-block">
      <div class="result-block-heading">
        <span>${nomor}</span>
        <div><h3>${judul}</h3></div>
      </div>
      <div class="result-block-content">${konten}</div>
    </section>
  `).join("");
}


/* =========================================================
   20. MEMBACA PILIHAN BULAN
   ========================================================= */

function bacaBulanMulai(nilai) {
  const teks = String(nilai ?? "").trim();

  if (!teks) return null;

  const angka = Number(teks);

  if (
    Number.isInteger(angka) &&
    angka >= 1 &&
    angka <= 12
  ) {
    return angka;
  }

  const indeks = NAMA_BULAN.findIndex(
    bulan => normalisasiNama(bulan) === normalisasiNama(teks)
  );

  return indeks >= 0 ? indeks + 1 : null;
}


/* =========================================================
   20. MEMBACA TANGGAL MULAI TANAM
   ========================================================= */

function bacaTanggalMulai(nilai) {
    if (!nilai) return null;

    const cocok = String(nilai).match(
        /^(\d{4})-(\d{2})-(\d{2})$/
    );

    if (!cocok) return null;

    const tahun = Number(cocok[1]);
    const bulan = Number(cocok[2]);
    const hari = Number(cocok[3]);

    const tanggal = new Date(tahun, bulan - 1, hari);

    if (
        tanggal.getFullYear() !== tahun ||
        tanggal.getMonth() !== bulan - 1 ||
        tanggal.getDate() !== hari
    ) {
        return null;
    }

    return tanggal;
}


/* =========================================================
   21. PROSES ANALISIS UTAMA
   ========================================================= */

async function jalankanAnalisis() {
    const lokasi = document.getElementById("lokasi");
    const tanaman = document.getElementById("tanaman");
    const tanggalInput = document.getElementById("tanggal-tanam");

    const tombol = document.querySelector(
        '#form-analisis button[type="submit"]'
    );

    if (!lokasi || !tanaman || !tanggalInput) {
        console.error("Elemen form analisis tidak ditemukan.");
        return;
    }

    const namaWilayah = lokasi.value.trim();
    const namaTanaman = tanaman.value.trim();
    const tanggalMulai = bacaTanggalMulai(tanggalInput.value);

    if (!namaWilayah || !namaTanaman || !tanggalMulai) {
        alert("Silakan pilih wilayah, komoditas, dan tanggal mulai tanam.");
        return;
    }

    const parameter = PARAMETER_TANAMAN[namaTanaman];

    if (!parameter) {
        alert("Parameter tanaman belum tersedia.");
        return;
    }

    const teksTombol = tombol?.textContent ?? "";

    if (tombol) {
        tombol.disabled = true;
        tombol.textContent = "Menganalisis data...";
    }

    try {
        const data = await ambilDataIklimWilayah(namaWilayah);

        const statistik = hitungStatistikIklim(data);
        const rekap = hitungRekapBulanan(data);

        const siklus = hitungSiklusTanam(
            data,
            tanggalMulai,
            parameter.umur
        );

        if (!siklus.length) {
            throw new Error(
                "Tidak ditemukan siklus tanam dengan data harian lengkap. " +
                "Periksa kelengkapan data CSV atau pilih tanggal lainnya."
            );
        }

        const statistikSiklus = ringkasSiklusTanam(siklus);

        const kesesuaian = hitungKesesuaian(
            namaWilayah,
            namaTanaman,
            siklus
        );

        tampilkanHasilAnalisis(
            namaWilayah,
            namaTanaman,
            tanggalMulai,
            statistik,
            rekap,
            siklus,
            statistikSiklus
        );

        simpanRiwayat(
            namaWilayah,
            namaTanaman,
            tanggalMulai,
            statistik,
            statistikSiklus,
            kesesuaian
        );

        document.getElementById("hasil")?.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {
        console.error("Kesalahan analisis AgroMatch:", error);
        alert("Analisis gagal: " + error.message);

    } finally {
        if (tombol) {
            tombol.disabled = false;
            tombol.textContent = teksTombol || "Tampilkan Analisis Data";
        }
    }
}


/* =========================================================
   22. FUNGSI PENGUJIAN CONSOLE
   ========================================================= */

async function tesDataIklim(namaWilayah = "Kab. Bogor") {
  try {
    const data = await ambilDataIklimWilayah(namaWilayah);

    console.log("Wilayah:", namaWilayah);
    console.log("Jumlah data:", data.length);
    console.log("Data pertama:", data[0]);
    console.log("Data terakhir:", data[data.length - 1]);

    return data;
  } catch (error) {
    console.error("Tes data gagal:", error);
    return null;
  }
}

async function tesOlahDataIklim(namaWilayah = "Kab. Bogor") {
  const data = await tesDataIklim(namaWilayah);

  if (!data) return null;

  const statistik = hitungStatistikIklim(data);
  const rekap = hitungRekapBulanan(data);

  console.log("Statistik iklim:", statistik);
  console.table(rekap);

  return { statistik, rekap };
}

async function tesSiklusTanam(
  namaWilayah = "Kab. Bogor",
  namaTanaman = "Cabai",
  tanggalMulaiInput = "2000-01-15"
) {
  try {
    const data = await ambilDataIklimWilayah(namaWilayah);

    const parameter = PARAMETER_TANAMAN[namaTanaman];

    if (!parameter) {
      throw new Error("Tanaman tidak ditemukan.");
    }

    let tanggalMulai;

    if (tanggalMulaiInput instanceof Date) {
      tanggalMulai = tanggalMulaiInput;
    } else if (typeof tanggalMulaiInput === "number") {
      // Kompatibilitas dengan pengujian lama yang memakai angka bulan.
      tanggalMulai = new Date(
        2000,
        tanggalMulaiInput - 1,
        1
      );
    } else {
      tanggalMulai = bacaTanggalMulai(tanggalMulaiInput);
    }

    if (!tanggalMulai) {
      throw new Error("Tanggal mulai tanam tidak valid.");
    }

    const siklus = hitungSiklusTanam(
      data,
      tanggalMulai,
      parameter.umur
    );

    const ringkasan = ringkasSiklusTanam(siklus);

    if (!siklus.length) {
      throw new Error("Tidak ditemukan siklus dengan data lengkap.");
    }

    const kesesuaian = hitungKesesuaian(
      namaWilayah,
      namaTanaman,
      siklus
    );

    console.log("Tanggal mulai:", formatTanggal(tanggalMulai));
    console.log("Siklus tanam:", siklus);
    console.log("Ringkasan siklus:", ringkasan);
    console.log("Hasil kesesuaian:", kesesuaian);

    console.table(siklus);
    console.table(kesesuaian.hasilPerSiklus);

    return {
      siklus,
      ringkasan,
      kesesuaian
    };

  } catch (error) {
    console.error("Pengujian siklus gagal:", error);
    return null;
  }
}


/* =========================================================
   22. PENYIMPANAN DAN TAMPILAN RIWAYAT
   ========================================================= */

function ambilRiwayat() {
    try {
        let riwayat = JSON.parse(
            localStorage.getItem(STORAGE_KEY) || "null"
        );

        if (!Array.isArray(riwayat)) {
            const riwayatLama = JSON.parse(
                localStorage.getItem(STORAGE_KEY_LAMA) || "[]"
            );

            riwayat = Array.isArray(riwayatLama)
                ? riwayatLama
                : [];

            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(riwayat)
            );
        }

        return riwayat;

    } catch (error) {
        console.error("Gagal membaca riwayat:", error);
        return [];
    }
}

function simpanRiwayat(
    namaWilayah,
    namaTanaman,
    tanggalMulai,
    statistik,
    statistikSiklus,
    kesesuaian
) {
    const riwayat = ambilRiwayat();

    const tanggalISO = [
        tanggalMulai.getFullYear(),
        String(tanggalMulai.getMonth() + 1).padStart(2, "0"),
        String(tanggalMulai.getDate()).padStart(2, "0")
    ].join("-");

    riwayat.unshift({
        wilayah: namaWilayah,
        tanaman: namaTanaman,
        tanggalMulai: tanggalISO,
        skor: kesesuaian.skor,
        kelas: kesesuaian.kelas,
        jumlahSiklus: statistikSiklus.jumlahSiklus,
        waktu: new Date().toISOString()
    });

    // Menyimpan maksimal 30 riwayat terakhir.
    const riwayatTerbaru = riwayat.slice(0, 30);

    localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify(riwayatTerbaru)
    );

    tampilkanRiwayat();
}

function tampilkanRiwayat() {
    const daftar = document.getElementById("daftar-riwayat");

    if (!daftar) return;

    const riwayat = ambilRiwayat();

    if (!riwayat.length) {
        daftar.innerHTML = `
            <p class="muted">Belum ada riwayat analisis.</p>
        `;
        return;
    }

    daftar.innerHTML = riwayat.map(item => {
        const tanggal = bacaTanggalMulai(item.tanggalMulai);

        return `
            <div class="history-item">
                <div>
                    <strong>${escapeHtml(item.tanaman || "Tanaman")}</strong>
                    <p>${escapeHtml(item.wilayah || "Wilayah")}</p>
                    <small>
                        Tanggal tanam:
                        ${tanggal ? formatTanggal(tanggal) : "—"}
                    </small>
                </div>

                <div>
                    <strong>
                        ${item.skor == null ? "—" : formatAngka(Number(item.skor))}
                    </strong>
                    <small>${escapeHtml(item.kelas || "—")}</small>
                </div>
            </div>
        `;
    }).join("");
}


/* =========================================================
   23. HAPUS RIWAYAT
   ========================================================= */

function hapusRiwayat() {
    const konfirmasi = confirm(
        "Apakah kamu yakin ingin menghapus seluruh riwayat analisis?"
    );

    if (!konfirmasi) return;

    localStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(STORAGE_KEY_LAMA);

    tampilkanRiwayat();

    alert("Riwayat analisis berhasil dihapus.");
}


/* =========================================================
   24. EVENT LISTENER
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("form-analisis");

    if (form) {
        form.addEventListener("submit", event => {
            event.preventDefault();
            jalankanAnalisis();
        });
    }

    const tombolHapus = document.getElementById("hapus-riwayat");

    if (tombolHapus) {
        tombolHapus.addEventListener("click", hapusRiwayat);
    }

    tampilkanRiwayat();

    const menuToggle = document.querySelector(".menu-toggle");
    const menu = document.querySelector(".menu");

    if (menuToggle && menu) {
        menuToggle.addEventListener("click", () => {
            menu.classList.toggle("active");

            menuToggle.setAttribute(
                "aria-expanded",
                menu.classList.contains("active") ? "true" : "false"
            );
        });
    }

});

