
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).parent.parent

FILE_ET0 = ROOT / "AgroMatch_Hasil_ET0_Harian.xlsx"
FILE_ETC = ROOT / "AgroMatch_Hasil_ETc_Harian.xlsx"
FILE_NERACA = ROOT / "AgroMatch_Analisis_Neraca_Air.xlsx"

OUTPUT = ROOT / "AgroMatch_Validasi_dan_Analisis.xlsx"

TANAMAN = [
    "Cabai", "Jagung", "Kentang", "Tomat",
    "Kubis", "Wortel", "Padi"
]

# =====================================================
# 1. MEMBACA DATA
# =====================================================

et0 = pd.read_excel(
    FILE_ET0,
    sheet_name="Data_Harian_ET0"
)

etc = pd.read_excel(
    FILE_ETC,
    sheet_name="Data_ETc_Harian"
)

musim = pd.read_excel(
    FILE_NERACA,
    sheet_name="Neraca_Per_Musim"
)

parameter = pd.read_excel(
    FILE_ETC,
    sheet_name="Parameter_Kc"
)

# =====================================================
# 2. VALIDASI DATA ET0
# =====================================================

kolom_et0 = [
    "ET0_mm_hari"
]

validasi_et0 = []

for kolom in kolom_et0:

    data = pd.to_numeric(
        et0[kolom],
        errors="coerce"
    )

    validasi_et0.append({
        "Variabel": kolom,
        "Jumlah_Data": len(data),
        "Data_Kosong": data.isna().sum(),
        "Nilai_Minimum": data.min(),
        "Nilai_Maksimum": data.max(),
        "Nilai_Rata_rata": data.mean(),
        "Nilai_Negatif": (data < 0).sum()
    })

validasi_et0 = pd.DataFrame(validasi_et0)

# =====================================================
# 3. VALIDASI DATA ETC DAN KC
# =====================================================

validasi_etc = []

for crop in TANAMAN:

    kolom_kc = f"Kc_{crop}"
    kolom_etc = f"ETc_{crop}_mm_hari"

    kc = pd.to_numeric(
        etc[kolom_kc],
        errors="coerce"
    )

    nilai_etc = pd.to_numeric(
        etc[kolom_etc],
        errors="coerce"
    )

    aktif = nilai_etc.notna()

    validasi_etc.append({
        "Tanaman": crop,
        "Jumlah_Hari_Aktif": aktif.sum(),
        "Kc_Kosong_Saat_Aktif": kc[aktif].isna().sum(),
        "ETc_Kosong": nilai_etc.isna().sum(),
        "Kc_Minimum": kc.min(),
        "Kc_Maksimum": kc.max(),
        "ETc_Minimum": nilai_etc.min(),
        "ETc_Maksimum": nilai_etc.max(),
        "ETc_Rata_rata": nilai_etc.mean(),
        "ETc_Negatif": (nilai_etc < 0).sum()
    })

validasi_etc = pd.DataFrame(validasi_etc)

# =====================================================
# 4. STATISTIK KEBUTUHAN AIR PER MUSIM
# =====================================================

statistik_etc = (
    musim.groupby("Tanaman")
    .agg(
        ETc_Rata_rata_mm=("ETc_Total_mm", "mean"),
        ETc_Minimum_mm=("ETc_Total_mm", "min"),
        ETc_Maksimum_mm=("ETc_Total_mm", "max"),
        ETc_Standar_Deviasi=("ETc_Total_mm", "std"),
        Rata_Hari_Tanaman=("Jumlah_Hari", "mean"),
        Jumlah_Musim=("Tahun_Tanam", "count")
    )
    .reset_index()
)

# =====================================================
# 5. ANALISIS DEFISIT ANTARWILAYAH
# =====================================================

statistik_defisit = (
    musim.groupby(["Wilayah", "Tanaman"])
    .agg(
        Rata_ETc_mm=("ETc_Total_mm", "mean"),
        Rata_Hujan_mm=("Curah_Hujan_Total_mm", "mean"),
        Rata_Defisit_mm=("Defisit_Iklim_mm", "mean"),
        Rata_Surplus_mm=("Surplus_Iklim_mm", "mean"),
        Rata_Hari_Defisit=("Hari_Defisit", "mean")
    )
    .reset_index()
)

# Peringkat defisit tertinggi dalam setiap komoditas
statistik_defisit["Peringkat_Defisit"] = (
    statistik_defisit.groupby("Tanaman")[
        "Rata_Defisit_mm"
    ]
    .rank(method="min", ascending=False)
    .astype(int)
)

statistik_defisit = statistik_defisit.sort_values(
    ["Tanaman", "Peringkat_Defisit"]
)

# =====================================================
# 6. VARIASI ANTAR TAHUN
# =====================================================

variasi_tahunan = (
    musim.groupby(["Tanaman", "Tahun_Tanam"])
    .agg(
        ETc_Rata_rata_mm=("ETc_Total_mm", "mean"),
        Hujan_Rata_rata_mm=("Curah_Hujan_Total_mm", "mean"),
        Defisit_Rata_rata_mm=("Defisit_Iklim_mm", "mean"),
        Surplus_Rata_rata_mm=("Surplus_Iklim_mm", "mean"),
        Hari_Defisit_Rata_rata=("Hari_Defisit", "mean")
    )
    .reset_index()
)

# =====================================================
# 7. PEMERIKSAAN KONSISTENSI NERACA
# =====================================================

musim["Selisih_Neraca"] = (
    musim["Neraca_Iklim_mm"]
    - (
        musim["Curah_Hujan_Total_mm"]
        - musim["ETc_Total_mm"]
    )
)

musim["Selisih_Defisit_Surplus"] = (
    musim["Neraca_Iklim_mm"]
    - (
        musim["Surplus_Iklim_mm"]
        - musim["Defisit_Iklim_mm"]
    )
)

toleransi = 0.000001

validasi_neraca = pd.DataFrame([
    {
        "Pemeriksaan": "Neraca = Hujan - ETc",
        "Jumlah_Data": len(musim),
        "Jumlah_Sesuai": (
            musim["Selisih_Neraca"].abs()
            <= toleransi
        ).sum(),
        "Jumlah_Tidak_Sesuai": (
            musim["Selisih_Neraca"].abs()
            > toleransi
        ).sum(),
        "Selisih_Maksimum_Absolut": (
            musim["Selisih_Neraca"].abs().max()
        )
    },
    {
        "Pemeriksaan": "Neraca = Surplus - Defisit",
        "Jumlah_Data": len(musim),
        "Jumlah_Sesuai": (
            musim["Selisih_Defisit_Surplus"].abs()
            <= toleransi
        ).sum(),
        "Jumlah_Tidak_Sesuai": (
            musim["Selisih_Defisit_Surplus"].abs()
            > toleransi
        ).sum(),
        "Selisih_Maksimum_Absolut": (
            musim["Selisih_Defisit_Surplus"].abs().max()
        )
    }
])

# =====================================================
# 8. PEMERIKSAAN PARAMETER KC IDENTIK
# =====================================================

parameter["Kode_Parameter"] = (
    parameter[
        [
            "Kc_awal",
            "Kc_tengah",
            "Kc_akhir",
            "Fase_awal_hari",
            "Fase_perkembangan_hari",
            "Fase_pertengahan_hari",
            "Fase_akhir_hari"
        ]
    ]
    .astype(str)
    .agg("_".join, axis=1)
)

parameter["Parameter_Sama"] = parameter.duplicated(
    subset=["Kode_Parameter"],
    keep=False
)

parameter_identik = parameter[
    parameter["Parameter_Sama"]
].sort_values("Kode_Parameter")

# =====================================================
# 9. RINGKASAN KUALITAS DATA
# =====================================================

ringkasan_qc = pd.DataFrame([
    {
        "Indikator": "Jumlah wilayah",
        "Hasil": etc["Wilayah"].nunique()
    },
    {
        "Indikator": "Jumlah komoditas",
        "Hasil": len(TANAMAN)
    },
    {
        "Indikator": "Jumlah baris data harian",
        "Hasil": len(etc)
    },
    {
        "Indikator": "Jumlah musim tanam",
        "Hasil": len(musim)
    },
    {
        "Indikator": "Jumlah musim lengkap",
        "Hasil": musim["Musim_Lengkap"].sum()
    },
    {
        "Indikator": "Jumlah tahun tanam",
        "Hasil": musim["Tahun_Tanam"].nunique()
    },
    {
        "Indikator": "Jumlah parameter Kc identik",
        "Hasil": len(parameter_identik)
    }
])

# =====================================================
# 10. MENYIMPAN HASIL
# =====================================================

with pd.ExcelWriter(
    OUTPUT,
    engine="openpyxl"
) as writer:

    ringkasan_qc.to_excel(
        writer,
        sheet_name="Ringkasan_QC",
        index=False
    )

    validasi_et0.to_excel(
        writer,
        sheet_name="Validasi_ET0",
        index=False
    )

    validasi_etc.to_excel(
        writer,
        sheet_name="Validasi_ETc",
        index=False
    )

    statistik_etc.to_excel(
        writer,
        sheet_name="Statistik_ETc",
        index=False
    )

    statistik_defisit.to_excel(
        writer,
        sheet_name="Peringkat_Defisit",
        index=False
    )

    variasi_tahunan.to_excel(
        writer,
        sheet_name="Variasi_Tahunan",
        index=False
    )

    validasi_neraca.to_excel(
        writer,
        sheet_name="Validasi_Neraca",
        index=False
    )

    parameter_identik.to_excel(
        writer,
        sheet_name="Parameter_Kc_Identik",
        index=False
    )

print("SELESAI")
print("File hasil:", OUTPUT)

print("\n=== RINGKASAN QC ===")
print(ringkasan_qc.to_string(index=False))

print("\n=== VALIDASI ET0 ===")
print(validasi_et0.to_string(index=False))

print("\n=== VALIDASI ETC ===")
print(validasi_etc.to_string(index=False))

print("\n=== STATISTIK ETC ===")
print(statistik_etc.to_string(index=False))

print("\n=== VALIDASI NERACA ===")
print(validasi_neraca.to_string(index=False))

print("\n=== PARAMETER KC IDENTIK ===")
print(
    parameter_identik[
        ["Tanaman", "Kode_Parameter"]
    ].to_string(index=False)
)
