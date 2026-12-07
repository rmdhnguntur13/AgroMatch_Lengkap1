
import pandas as pd
from pathlib import Path

# ==================================
# 1. LOKASI FILE DATA
# ==================================

file_data = Path(
    r"C:\Users\Muhammad Guntur R\Documents\Kuliah\Capstone\AgroMatch_Lengkap1\Data Asli\AgroMatch_Data_Iklim_Final_2000-2025_UPDATED.xlsx"
)

# ==================================
# 2. BACA DATA EXCEL
# ==================================

print("Membaca data AgroMatch...")

df = pd.read_excel(file_data)

print("\nBERHASIL MEMBACA DATA")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df))

# ==================================
# 3. CEK STRUKTUR KOLOM
# ==================================

print("\nDAFTAR KOLOM:")
print(df.columns.tolist())

# ==================================
# 4. CEK DATA KOSONG
# ==================================

print("\nDATA KOSONG:")
print(df.isna().sum())

# ==================================
# 5. CEK DUPLIKASI
# ==================================

print("\nJUMLAH BARIS DUPLIKAT:")
print(df.duplicated().sum())

# ==================================
# 6. CEK JUMLAH WILAYAH
# ==================================

if "Wilayah" in df.columns:
    print("\nJUMLAH WILAYAH:")
    print(df["Wilayah"].nunique())

    print("\nDAFTAR WILAYAH:")
    print(df["Wilayah"].drop_duplicates().tolist())

# ==================================
# 7. CEK DATA WS2M BOGOR
# ==================================

if "WS2M" in df.columns and "Wilayah" in df.columns:
    bogor = df[
        df["Wilayah"].astype(str).str.strip().str.lower()
        == "kabupaten bogor"
    ]

    print("\nPEMERIKSAAN WS2M KABUPATEN BOGOR")
    print("Jumlah data:", len(bogor))
    print("Data WS2M kosong:", bogor["WS2M"].isna().sum())
    print("Data WS2M terisi:", bogor["WS2M"].notna().sum())

# ==================================
# 8. SIMPAN HASIL PEMERIKSAAN
# ==================================

output = Path("hasil_validasi_agromatch.xlsx")

with pd.ExcelWriter(output, engine="openpyxl") as writer:
    df.isna().sum().rename("Jumlah_Kosong").to_excel(
        writer, sheet_name="Data_Kosong"
    )

    df.head(100).to_excel(
        writer, sheet_name="Contoh_Data", index=False
    )

print("\nValidasi selesai.")
print("Hasil disimpan di:", output.resolve())
