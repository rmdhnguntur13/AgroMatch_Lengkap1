
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).parent.parent

FILE_ETC = ROOT / "AgroMatch_Hasil_ETc_Harian.xlsx"
OUTPUT = ROOT / "AgroMatch_Validasi_Rumus_ETc.xlsx"

TANAMAN = [
    "Cabai", "Jagung", "Kentang", "Tomat",
    "Kubis", "Wortel", "Padi"
]

# Baca data
df = pd.read_excel(
    FILE_ETC,
    sheet_name="Data_ETc_Harian"
)

parameter = pd.read_excel(
    FILE_ETC,
    sheet_name="Parameter_Kc"
)

# Validasi rumus ETc = ET0 x Kc
hasil = []

for crop in TANAMAN:

    kolom_kc = f"Kc_{crop}"
    kolom_etc = f"ETc_{crop}_mm_hari"

    data = df[
        ["ET0_mm_hari", kolom_kc, kolom_etc]
    ].copy()

    data = data.dropna(subset=[kolom_kc, kolom_etc])

    data["ETc_Hitung_Ulang"] = (
        data["ET0_mm_hari"] * data[kolom_kc]
    )

    data["Selisih"] = (
        data[kolom_etc] - data["ETc_Hitung_Ulang"]
    ).abs()

    toleransi = 0.000001

    jumlah_tidak_sesuai = (
        data["Selisih"] > toleransi
    ).sum()

    # Parameter tanaman
    p = parameter[
        parameter["Tanaman"] == crop
    ].iloc[0]

    hasil.append({
        "Tanaman": crop,
        "Jumlah_Data_Aktif": len(data),
        "Jumlah_Sesuai": (
            data["Selisih"] <= toleransi
        ).sum(),
        "Jumlah_Tidak_Sesuai": jumlah_tidak_sesuai,
        "Selisih_Maksimum": data["Selisih"].max(),
        "Kc_Awal_Paremeter": p["Kc_awal"],
        "Kc_Tengah_Parameter": p["Kc_tengah"],
        "Kc_Akhir_Parameter": p["Kc_akhir"],
        "Kc_Minimum_Hasil": data[kolom_kc].min(),
        "Kc_Maksimum_Hasil": data[kolom_kc].max()
    })

hasil = pd.DataFrame(hasil)

# Pemeriksaan kesesuaian parameter dan hasil
hasil["Status_Rumus"] = np.where(
    hasil["Jumlah_Tidak_Sesuai"] == 0,
    "SESUAI",
    "PERLU DIPERIKSA"
)

# Simpan hasil
with pd.ExcelWriter(OUTPUT, engine="openpyxl") as writer:

    hasil.to_excel(
        writer,
        sheet_name="Validasi_Rumus_ETc",
        index=False
    )

print("\n=== VALIDASI RUMUS ETc ===")
print(hasil.to_string(index=False))

print("\nFile hasil:", OUTPUT)
print("\nSELESAI")

