
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# 1. LOKASI DATA
# ==========================================

file_data = Path(
    r"C:\Users\Muhammad Guntur R\Documents\Kuliah\Capstone\AgroMatch_Lengkap1\Data Asli\AgroMatch_Data_Iklim_Final_2000-2025_UPDATED.xlsx"
)

print("Membaca data iklim AgroMatch...")
df = pd.read_excel(file_data)

df["Tanggal"] = pd.to_datetime(df["Tanggal"])

# ==========================================
# 2. PEMERIKSAAN DASAR
# ==========================================

print("\n=== PEMERIKSAAN DASAR ===")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df.columns))
print("Jumlah wilayah:", df["Wilayah"].nunique())

tanggal_awal = pd.Timestamp("2000-01-01")
tanggal_akhir = pd.Timestamp("2025-12-31")

tanggal_harapan = pd.date_range(
    start=tanggal_awal,
    end=tanggal_akhir,
    freq="D"
)

print("Jumlah hari yang diharapkan:", len(tanggal_harapan))

# ==========================================
# 3. KELENGKAPAN TANGGAL SETIAP WILAYAH
# ==========================================

hasil_tanggal = []

for wilayah, data in df.groupby("Wilayah"):

    tanggal_ada = pd.DatetimeIndex(
        data["Tanggal"].dropna().unique()
    ).sort_values()

    tanggal_hilang = tanggal_harapan.difference(tanggal_ada)

    hasil_tanggal.append({
        "Wilayah": wilayah,
        "Jumlah_Baris": len(data),
        "Tanggal_Unik": len(tanggal_ada),
        "Tanggal_Awal": data["Tanggal"].min(),
        "Tanggal_Akhir": data["Tanggal"].max(),
        "Tanggal_Hilang": len(tanggal_hilang),
        "Tanggal_Duplikat": data["Tanggal"].duplicated().sum()
    })

tabel_tanggal = pd.DataFrame(hasil_tanggal)

print("\n=== KELENGKAPAN TANGGAL ===")
print(tabel_tanggal.to_string(index=False))

# ==========================================
# 4. KONSISTENSI YEAR DAN DOY
# ==========================================

df["YEAR_CEK"] = df["Tanggal"].dt.year
df["DOY_CEK"] = df["Tanggal"].dt.dayofyear

salah_year = df[df["YEAR"] != df["YEAR_CEK"]]
salah_doy = df[df["DOY"] != df["DOY_CEK"]]

print("\n=== KONSISTENSI TANGGAL ===")
print("YEAR tidak sesuai:", len(salah_year))
print("DOY tidak sesuai:", len(salah_doy))

# ==========================================
# 5. PEMERIKSAAN NILAI IKLIM
# ==========================================

batas = {
    "T2M": (-10, 50),
    "T2M_MAX": (-10, 55),
    "T2M_MIN": (-15, 45),
    "RH2M": (0, 100),
    "PRECTOTCORR": (0, None),
    "ALLSKY_SFC_SW_DWN": (0, None),
    "WS2M": (0, None),
    "T2M_RANGE": (0, None)
}

hasil_nilai = []

for kolom, (batas_min, batas_max) in batas.items():

    nilai = pd.to_numeric(df[kolom], errors="coerce")

    kondisi = nilai.isna()

    if batas_min is not None:
        kondisi = kondisi | (nilai < batas_min)

    if batas_max is not None:
        kondisi = kondisi | (nilai > batas_max)

    hasil_nilai.append({
        "Variabel": kolom,
        "Nilai_Minimum": nilai.min(),
        "Nilai_Maksimum": nilai.max(),
        "Jumlah_Tidak_Wajar": int(kondisi.sum())
    })

tabel_nilai = pd.DataFrame(hasil_nilai)

print("\n=== PEMERIKSAAN NILAI IKLIM ===")
print(tabel_nilai.to_string(index=False))

# ==========================================
# 6. KONSISTENSI SUHU
# ==========================================

suhu_tidak_konsisten = df[
    (df["T2M_MAX"] < df["T2M_MIN"]) |
    (df["T2M"] < df["T2M_MIN"]) |
    (df["T2M"] > df["T2M_MAX"])
]

print("\n=== KONSISTENSI SUHU ===")
print(
    "Baris dengan hubungan suhu tidak konsisten:",
    len(suhu_tidak_konsisten)
)

# ==========================================
# 7. SIMPAN HASIL
# ==========================================

output = Path("hasil_validasi_tahap2.xlsx")

with pd.ExcelWriter(output, engine="openpyxl") as writer:

    tabel_tanggal.to_excel(
        writer,
        sheet_name="Kelengkapan_Tanggal",
        index=False
    )

    tabel_nilai.to_excel(
        writer,
        sheet_name="Kualitas_Nilai_Iklim",
        index=False
    )

    salah_year.to_excel(
        writer,
        sheet_name="Kesalahan_YEAR",
        index=False
    )

    salah_doy.to_excel(
        writer,
        sheet_name="Kesalahan_DOY",
        index=False
    )

    suhu_tidak_konsisten.to_excel(
        writer,
        sheet_name="Konsistensi_Suhu",
        index=False
    )

print("\n================================")
print("VALIDASI TAHAP 2 SELESAI")
print("File hasil:", output.resolve())
print("================================")
