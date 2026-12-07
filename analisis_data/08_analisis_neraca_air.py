
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).parent.parent

INPUT = ROOT / "AgroMatch_Hasil_ETc_Harian.xlsx"
OUTPUT = ROOT / "AgroMatch_Analisis_Neraca_Air.xlsx"

# =====================================================
# 1. MEMBACA DATA ETc
# =====================================================

df = pd.read_excel(
    INPUT,
    sheet_name="Data_ETc_Harian"
)

df["Tanggal"] = pd.to_datetime(df["Tanggal"])

df["PRECTOTCORR"] = pd.to_numeric(
    df["PRECTOTCORR"],
    errors="coerce"
)

df["ET0_mm_hari"] = pd.to_numeric(
    df["ET0_mm_hari"],
    errors="coerce"
)

# Pastikan kolom musim tanam tersedia
if "Tahun_Tanam" not in df.columns:
    raise ValueError(
        "Kolom Tahun_Tanam tidak ditemukan. "
        "Jalankan ulang script 07 terlebih dahulu."
    )

tanaman = [
    "Cabai", "Jagung", "Kentang", "Tomat",
    "Kubis", "Wortel", "Padi"
]

# =====================================================
# 2. PERHITUNGAN NERACA AIR SETIAP TANAMAN
# =====================================================

hasil_musim = []

for crop in tanaman:

    kolom_etc = f"ETc_{crop}_mm_hari"

    if kolom_etc not in df.columns:
        raise ValueError(
            f"Kolom {kolom_etc} tidak ditemukan."
        )

    aktif = df.loc[
        df[kolom_etc].notna()
    ].copy()

    aktif["ETc"] = aktif[kolom_etc]
    aktif["Hujan"] = aktif["PRECTOTCORR"]

    # Neraca iklim sederhana
    aktif["Neraca_Iklim_mm"] = (
        aktif["Hujan"] - aktif["ETc"]
    )

    # Defisit harian
    aktif["Defisit_Iklim_mm"] = (
        aktif["ETc"] - aktif["Hujan"]
    ).clip(lower=0)

    # Surplus harian
    aktif["Surplus_Iklim_mm"] = (
        aktif["Hujan"] - aktif["ETc"]
    ).clip(lower=0)

    # Indikator hari ketika hujan < ETc
    aktif["Hari_Defisit"] = (
        aktif["Hujan"] < aktif["ETc"]
    ).astype(int)

    # Ringkasan per musim tanam
    ringkas = (
        aktif.groupby(
            ["Wilayah", "Tahun_Tanam"]
        )
        .agg(
            Jumlah_Hari=("ETc", "count"),
            Curah_Hujan_Total_mm=("Hujan", "sum"),
            ETc_Total_mm=("ETc", "sum"),
            Neraca_Iklim_mm=("Neraca_Iklim_mm", "sum"),
            Defisit_Iklim_mm=("Defisit_Iklim_mm", "sum"),
            Surplus_Iklim_mm=("Surplus_Iklim_mm", "sum"),
            Hari_Defisit=("Hari_Defisit", "sum"),
            Hujan_Hilang=("Hujan", lambda x: x.isna().sum())
        )
        .reset_index()
    )

    ringkas["Tanaman"] = crop

    hasil_musim.append(ringkas)


# =====================================================
# 3. MENGGABUNGKAN HASIL SETIAP MUSIM
# =====================================================

hasil_musim = pd.concat(
    hasil_musim,
    ignore_index=True
)

# =====================================================
# 4. MEMERIKSA KELENGKAPAN MUSIM TANAM
# =====================================================

parameter = pd.read_excel(
    INPUT,
    sheet_name="Parameter_Kc"
)

parameter["Total_umur_hari"] = pd.to_numeric(
    parameter["Total_umur_hari"]
)

hasil_musim = hasil_musim.merge(
    parameter[["Tanaman", "Total_umur_hari"]],
    on="Tanaman",
    how="left"
)

hasil_musim["Musim_Lengkap"] = (
    (hasil_musim["Jumlah_Hari"] == hasil_musim["Total_umur_hari"])
    & (hasil_musim["Hujan_Hilang"] == 0)
)

# =====================================================
# 5. RINGKASAN RATA-RATA MUSIM LENGKAP
# =====================================================

lengkap = hasil_musim[
    hasil_musim["Musim_Lengkap"]
].copy()

rata = (
    lengkap.groupby(["Wilayah", "Tanaman"])
    .agg(
        Rata_ETc_mm_musim=("ETc_Total_mm", "mean"),
        Rata_Hujan_mm_musim=("Curah_Hujan_Total_mm", "mean"),
        Rata_Neraca_Iklim_mm=("Neraca_Iklim_mm", "mean"),
        Rata_Defisit_mm_musim=("Defisit_Iklim_mm", "mean"),
        Rata_Surplus_mm_musim=("Surplus_Iklim_mm", "mean"),
        Rata_Hari_Defisit=("Hari_Defisit", "mean"),
        Jumlah_Musim_Lengkap=("Tahun_Tanam", "nunique")
    )
    .reset_index()
)

# =====================================================
# 6. RINGKASAN TAMBAHAN PER WILAYAH
# =====================================================

ringkasan_wilayah = (
    rata.groupby("Wilayah")
    .agg(
        Jumlah_Komoditas=("Tanaman", "nunique"),
        Rata_Defisit_Seluruh_Komoditas=(
            "Rata_Defisit_mm_musim", "mean"
        ),
        Rata_Hari_Defisit_Seluruh_Komoditas=(
            "Rata_Hari_Defisit", "mean"
        )
    )
    .reset_index()
)

# =====================================================
# 7. MENYIMPAN HASIL
# =====================================================

with pd.ExcelWriter(
    OUTPUT,
    engine="openpyxl"
) as writer:

    hasil_musim.to_excel(
        writer,
        sheet_name="Neraca_Per_Musim",
        index=False
    )

    rata.to_excel(
        writer,
        sheet_name="Rata_Rata_26_Tahun",
        index=False
    )

    ringkasan_wilayah.to_excel(
        writer,
        sheet_name="Ringkasan_Wilayah",
        index=False
    )

print("SELESAI")
print("Jumlah wilayah:", rata["Wilayah"].nunique())
print("Jumlah komoditas:", rata["Tanaman"].nunique())
print("Jumlah baris per musim:", len(hasil_musim))
print("Jumlah musim lengkap:", len(lengkap))
print("File hasil:", OUTPUT)

print("\nContoh hasil:")
print(rata.head(15).to_string(index=False))

print("\nPemeriksaan musim lengkap:")
print(
    hasil_musim.groupby("Tanaman")[
        "Musim_Lengkap"
    ].sum()
)
