
import pandas as pd
from pathlib import Path

# Lokasi folder proyek
folder = Path(__file__).resolve().parent.parent

# File sumber dan hasil
file_sumber = folder / "Data Asli" / "AgroMatch_Data_Iklim_Final_2000-2025_UPDATED.xlsx"
file_output = folder / "AgroMatch_Data_Iklim_METADATA_DIPERBAIKI.xlsx"

print("Membaca data sumber...")

# Baca kedua sheet
data = pd.read_excel(file_sumber, sheet_name="Data_Harian")
koordinat = pd.read_excel(file_sumber, sheet_name="Koordinat")

# Normalisasi nama wilayah tanpa menghilangkan identitas Kabupaten/Kota
def normalisasi(nama):
    nama = str(nama).upper().strip()
    nama = nama.replace("KAB. ", "KABUPATEN ")
    return " ".join(nama.split())

data["Kunci"] = data["Wilayah"].apply(normalisasi)
koordinat["Kunci"] = (
    koordinat["bps_kota_nama"].apply(normalisasi)
)

# Pastikan satu nama wilayah hanya memiliki satu acuan
if koordinat["Kunci"].duplicated().any():
    raise ValueError("Ada nama wilayah ganda pada sheet Koordinat.")

# Buat tabel acuan
acuan = koordinat[
    ["Kunci", "kemendagri_kota_kode", "latitude", "longitude"]
].copy()

acuan = acuan.rename(columns={
    "kemendagri_kota_kode": "Kode_Acuan",
    "latitude": "Latitude_Acuan",
    "longitude": "Longitude_Acuan"
})

# Gabungkan berdasarkan nama wilayah
hasil = data.merge(
    acuan,
    on="Kunci",
    how="left",
    validate="many_to_one",
    indicator=True
)

# Pastikan seluruh wilayah ditemukan
if (hasil["_merge"] != "both").any():
    wilayah_gagal = hasil.loc[
        hasil["_merge"] != "both", "Wilayah"
    ].unique()

    raise ValueError(
        f"Wilayah tidak ditemukan dalam acuan: {wilayah_gagal}"
    )

# Periksa jumlah wilayah
if hasil["Wilayah"].nunique() != 27:
    raise ValueError("Jumlah wilayah bukan 27. Periksa data.")

# Perbarui hanya tiga kolom metadata
hasil["Latitude"] = hasil["Latitude_Acuan"]
hasil["Longitude"] = hasil["Longitude_Acuan"]
hasil["Kode_Kemendagri"] = hasil["Kode_Acuan"]

# Hapus kolom bantuan
hasil = hasil.drop(columns=[
    "Kunci",
    "Kode_Acuan",
    "Latitude_Acuan",
    "Longitude_Acuan",
    "_merge"
])

# Simpan seluruh sheet sumber, dengan Data_Harian yang diperbaiki
print("Menyimpan file hasil perbaikan...")

with pd.ExcelWriter(file_output, engine="openpyxl") as writer:
    hasil.to_excel(writer, sheet_name="Data_Harian", index=False)

    for sheet in [
        "QC_Wilayah",
        "Koordinat",
        "Indikasi_Duplikasi",
        "Catatan_Metode"
    ]:
        df_sheet = pd.read_excel(file_sumber, sheet_name=sheet)
        df_sheet.to_excel(writer, sheet_name=sheet, index=False)

print("\nPERBAIKAN SELESAI")
print("Jumlah baris:", len(hasil))
print("Jumlah wilayah:", hasil["Wilayah"].nunique())
print("File hasil:", file_output)
