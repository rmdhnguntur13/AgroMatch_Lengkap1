
import pandas as pd
import json
from pathlib import Path

# Lokasi proyek
BASE_DIR = Path(__file__).resolve().parent.parent

# File hasil simulasi
FILE_EXCEL = BASE_DIR / "AgroMatch_Simulasi_Waktu_Tanam.xlsx"

# Folder keluaran website
OUTPUT_DIR = BASE_DIR / "data"
OUTPUT_DIR.mkdir(exist_ok=True)

# Baca kedua sheet
df_rekomendasi = pd.read_excel(
    FILE_EXCEL,
    sheet_name="Rekomendasi_DOY"
)

df_top5 = pd.read_excel(
    FILE_EXCEL,
    sheet_name="Top_5_Waktu_Tanam"
)

# Kolom yang digunakan website
kolom = [
    "Wilayah",
    "Tanaman",
    "DOY_Tanam",
    "ETc_Rata_rata_mm",
    "Hujan_Rata_rata_mm",
    "Defisit_Rata_rata_mm",
    "Hari_Defisit_Rata_rata",
    "Jumlah_Tahun_Dianalisis",
    "Peringkat",
    "Periode_Tanam"
]

# Pastikan kolom tersedia
for nama, df in [
    ("Rekomendasi_DOY", df_rekomendasi),
    ("Top_5_Waktu_Tanam", df_top5)
]:
    kolom_hilang = [c for c in kolom if c not in df.columns]
    if kolom_hilang:
        raise ValueError(
            f"Kolom tidak ditemukan pada {nama}: {kolom_hilang}"
        )

# Ambil kolom yang diperlukan
df_rekomendasi = df_rekomendasi[kolom]
df_top5 = df_top5[kolom]

# Ubah NaN menjadi None agar JSON valid
data = {
    "metadata": {
        "periode_data": "2000–2025",
        "periode_simulasi_tanam": "2000–2024",
        "catatan_periode": "Data iklim historis mencakup 2000–2025. Simulasi tahun tanam dibatasi sampai 2024 agar seluruh siklus pertumbuhan memiliki data harian yang lengkap.",
        "jumlah_wilayah": 27,
        "jumlah_tanaman": 7,
        "metode": "Pemilihan DOY berdasarkan defisit iklim rata-rata terendah",
        "jumlah_rekomendasi": len(df_rekomendasi),
        "jumlah_alternatif": len(df_top5)
    },
    "rekomendasi": df_rekomendasi.where(
        pd.notna(df_rekomendasi), None
    ).to_dict(orient="records"),
    "top5": df_top5.where(
        pd.notna(df_top5), None
    ).to_dict(orient="records")
}

# Simpan JSON
file_output = OUTPUT_DIR / "simulasi_waktu_tanam.json"

with open(file_output, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("BERHASIL!")
print("Jumlah rekomendasi:", len(df_rekomendasi))
print("Jumlah alternatif:", len(df_top5))
print("File tersimpan:", file_output)
