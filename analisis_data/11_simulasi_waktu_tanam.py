
from pathlib import Path
import pandas as pd
import numpy as np
import calendar

ROOT = Path(__file__).parent.parent

FILE_ET0 = ROOT / "AgroMatch_Hasil_ET0_Harian.xlsx"
FILE_ETC = ROOT / "AgroMatch_Hasil_ETc_Harian.xlsx"

OUTPUT = ROOT / "AgroMatch_Simulasi_Waktu_Tanam.xlsx"

TANAMAN = [
    "Cabai", "Jagung", "Kentang", "Tomat",
    "Kubis", "Wortel", "Padi"
]

TAHUN_AWAL = 2000
TAHUN_AKHIR = 2024

# =====================================================
# 1. MEMBACA DATA
# =====================================================

print("Membaca data iklim dan parameter tanaman...")

df = pd.read_excel(
    FILE_ET0,
    sheet_name="Data_Harian_ET0"
)

parameter = pd.read_excel(
    FILE_ETC,
    sheet_name="Parameter_Kc"
)

df["Tanggal"] = pd.to_datetime(df["Tanggal"])

df = df.sort_values(
    ["Wilayah", "Tanggal"]
).reset_index(drop=True)

wilayah_list = sorted(df["Wilayah"].unique())

# =====================================================
# 2. MEMBENTUK PROFIL KC
# =====================================================

def buat_profil_kc(p):

    kc_awal = float(p["Kc_awal"])
    kc_tengah = float(p["Kc_tengah"])
    kc_akhir = float(p["Kc_akhir"])

    awal = int(p["Fase_awal_hari"])
    perkembangan = int(p["Fase_perkembangan_hari"])
    pertengahan = int(p["Fase_pertengahan_hari"])
    akhir = int(p["Fase_akhir_hari"])

    total = awal + perkembangan + pertengahan + akhir

    kc = np.zeros(total)

    # Fase awal
    kc[:awal] = kc_awal

    # Fase perkembangan
    for umur in range(awal, awal + perkembangan):
        proporsi = (umur - awal) / perkembangan

        kc[umur] = (
            kc_awal
            + (kc_tengah - kc_awal) * proporsi
        )

    # Fase pertengahan
    mulai_tengah = awal + perkembangan
    akhir_tengah = mulai_tengah + pertengahan

    kc[mulai_tengah:akhir_tengah] = kc_tengah

    # Fase akhir
    for umur in range(akhir_tengah, total):
        proporsi = (
            umur - akhir_tengah
        ) / akhir

        kc[umur] = (
            kc_tengah
            + (kc_akhir - kc_tengah) * proporsi
        )

    return kc


# =====================================================
# 3. MENYIAPKAN TANGGAL TANAM
# =====================================================

daftar_tanggal = []

for tahun in range(TAHUN_AWAL, TAHUN_AKHIR + 1):

    for doy in range(1, 366):

        # DOY menggunakan kalender 365 hari.
        # Pada tahun kabisat, tanggal setelah Februari
        # digeser satu hari agar DOY 60 tetap 1 Maret.

        tambahan = (
            1 if calendar.isleap(tahun) and doy >= 60
            else 0
        )

        tanggal = (
            pd.Timestamp(year=tahun, month=1, day=1)
            + pd.Timedelta(days=doy - 1 + tambahan)
        )

        daftar_tanggal.append({
            "Tahun_Tanam": tahun,
            "DOY_Tanam": doy,
            "Tanggal_Tanam": tanggal
        })

tanggal_tanam = pd.DataFrame(daftar_tanggal)

# =====================================================
# 4. SIMULASI SETIAP WILAYAH DAN TANAMAN
# =====================================================

hasil = []

total_proses = len(wilayah_list) * len(TANAMAN)
proses = 0

for wilayah in wilayah_list:

    data_wilayah = (
        df[df["Wilayah"] == wilayah]
        .sort_values("Tanggal")
        .reset_index(drop=True)
    )

    tanggal_data = data_wilayah["Tanggal"].to_numpy(
        dtype="datetime64[ns]"
    )

    et0 = data_wilayah["ET0_mm_hari"].to_numpy(
        dtype=float
    )

    hujan = data_wilayah["PRECTOTCORR"].to_numpy(
        dtype=float
    )

    # Memastikan data harian tidak kosong
    if np.isnan(et0).any() or np.isnan(hujan).any():
        raise ValueError(
            f"Data kosong ditemukan pada wilayah {wilayah}"
        )

    # Pemetaan tanggal ke indeks data
    indeks_tanggal = {
        tanggal: i
        for i, tanggal in enumerate(tanggal_data)
    }

    for tanaman in TANAMAN:

        proses += 1

        p = parameter[
            parameter["Tanaman"] == tanaman
        ]

        if p.empty:
            raise ValueError(
                f"Parameter {tanaman} tidak ditemukan"
            )

        kc = buat_profil_kc(p.iloc[0])

        durasi = len(kc)

        # Membentuk jendela data sesuai durasi tanaman
        window_et0 = np.lib.stride_tricks.sliding_window_view(
            et0, durasi
        )

        window_hujan = np.lib.stride_tricks.sliding_window_view(
            hujan, durasi
        )

        # Mengumpulkan indeks awal setiap simulasi
        indeks_mulai = []
        tahun_mulai = []
        doy_mulai = []

        for baris in tanggal_tanam.itertuples():

            tanggal = np.datetime64(
                baris.Tanggal_Tanam,
                "ns"
            )

            idx = indeks_tanggal.get(tanggal)

            if idx is None:
                continue

            if idx + durasi > len(et0):
                continue

            indeks_mulai.append(idx)
            tahun_mulai.append(baris.Tahun_Tanam)
            doy_mulai.append(baris.DOY_Tanam)

        indeks_mulai = np.asarray(
            indeks_mulai, dtype=int
        )

        # Data ET0 dan hujan sepanjang siklus tanaman
        et0_window = window_et0[indeks_mulai]
        hujan_window = window_hujan[indeks_mulai]

        # Menghitung ETc harian
        etc_window = et0_window * kc[np.newaxis, :]

        # Defisit harian
        defisit_harian = np.maximum(
            etc_window - hujan_window,
            0
        )

        # Ringkasan setiap musim tanam
        etc_total = etc_window.sum(axis=1)
        hujan_total = hujan_window.sum(axis=1)
        defisit_total = defisit_harian.sum(axis=1)

        hari_defisit = (
            etc_window > hujan_window
        ).sum(axis=1)

        # Tabel sementara untuk agregasi DOY
        sementara = pd.DataFrame({
            "Tahun_Tanam": tahun_mulai,
            "DOY_Tanam": doy_mulai,
            "ETc_Total_mm": etc_total,
            "Hujan_Total_mm": hujan_total,
            "Defisit_Iklim_mm": defisit_total,
            "Hari_Defisit": hari_defisit
        })

        # Rata-rata seluruh tahun untuk setiap DOY
        ringkasan = (
            sementara.groupby("DOY_Tanam")
            .agg(
                ETc_Rata_rata_mm=("ETc_Total_mm", "mean"),
                Hujan_Rata_rata_mm=("Hujan_Total_mm", "mean"),
                Defisit_Rata_rata_mm=("Defisit_Iklim_mm", "mean"),
                Hari_Defisit_Rata_rata=("Hari_Defisit", "mean"),
                Jumlah_Tahun_Dianalisis=("Tahun_Tanam", "nunique")
            )
            .reset_index()
        )

        ringkasan["Wilayah"] = wilayah
        ringkasan["Tanaman"] = tanaman

        hasil.append(ringkasan)

    print(
        f"Proses {proses}/{total_proses}: {wilayah}"
    )

# =====================================================
# 5. MENGGABUNGKAN HASIL
# =====================================================

hasil_simulasi = pd.concat(
    hasil,
    ignore_index=True
)

# Mengurutkan kolom
hasil_simulasi = hasil_simulasi[
    [
        "Wilayah",
        "Tanaman",
        "DOY_Tanam",
        "ETc_Rata_rata_mm",
        "Hujan_Rata_rata_mm",
        "Defisit_Rata_rata_mm",
        "Hari_Defisit_Rata_rata",
        "Jumlah_Tahun_Dianalisis"
    ]
]

# =====================================================
# 6. MENENTUKAN REKOMENDASI DOY TERBAIK
# =====================================================

hasil_simulasi = hasil_simulasi.sort_values(
    [
        "Wilayah",
        "Tanaman",
        "Defisit_Rata_rata_mm",
        "Hari_Defisit_Rata_rata",
        "DOY_Tanam"
    ]
)

hasil_simulasi["Peringkat"] = (
    hasil_simulasi.groupby(
        ["Wilayah", "Tanaman"]
    ).cumcount() + 1
)

# Rekomendasi per wilayah dan komoditas
rekomendasi = hasil_simulasi[
    hasil_simulasi["Peringkat"] == 1
].copy()

# Lima tanggal tanam terbaik
top_5 = hasil_simulasi[
    hasil_simulasi["Peringkat"] <= 5
].copy()

# =====================================================
# 7. MENAMBAHKAN INFORMASI PERIODE TANAM
# =====================================================

nama_bulan = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]

def konversi_doy(doy):

    tanggal = (
        pd.Timestamp("2001-01-01")
        + pd.Timedelta(days=int(doy) - 1)
    )

    return (
        f"{tanggal.day} {nama_bulan[tanggal.month - 1]}"
    )

for tabel in [hasil_simulasi, rekomendasi, top_5]:

    tabel["Periode_Tanam"] = tabel["DOY_Tanam"].apply(
        konversi_doy
    )

# =====================================================
# 8. RINGKASAN GLOBAL
# =====================================================

ringkasan_global = (
    rekomendasi.groupby("Tanaman")
    .agg(
        Rata_Defisit_Terendah=("Defisit_Rata_rata_mm", "mean"),
        Rata_Hari_Defisit=("Hari_Defisit_Rata_rata", "mean"),
        Jumlah_Wilayah=("Wilayah", "nunique")
    )
    .reset_index()
)

# =====================================================
# 9. MENYIMPAN HASIL
# =====================================================

with pd.ExcelWriter(
    OUTPUT,
    engine="openpyxl"
) as writer:

    rekomendasi.to_excel(
        writer,
        sheet_name="Rekomendasi_DOY",
        index=False
    )

    top_5.to_excel(
        writer,
        sheet_name="Top_5_Waktu_Tanam",
        index=False
    )

    hasil_simulasi.to_excel(
        writer,
        sheet_name="Seluruh_Simulasi",
        index=False
    )

    ringkasan_global.to_excel(
        writer,
        sheet_name="Ringkasan_Komoditas",
        index=False
    )

print("\n================================")
print("SIMULASI WAKTU TANAM SELESAI")
print("================================")

print("Jumlah wilayah:", len(wilayah_list))
print("Jumlah komoditas:", len(TANAMAN))
print("Jumlah DOY:", 365)
print("Jumlah kombinasi wilayah-komoditas:", len(rekomendasi))

print("\n=== CONTOH REKOMENDASI ===")

print(
    rekomendasi[
        [
            "Wilayah",
            "Tanaman",
            "DOY_Tanam",
            "Periode_Tanam",
            "Defisit_Rata_rata_mm",
            "Hari_Defisit_Rata_rata"
        ]
    ].head(20).to_string(index=False)
)

print("\nFile hasil:", OUTPUT)
