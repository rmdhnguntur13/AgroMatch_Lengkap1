
import pandas as pd
from pathlib import Path

# ==========================================
# 1. LOKASI FILE
# ==========================================

folder = Path(__file__).parent.parent / "Data Asli"

file_iklim = (
    Path(__file__).parent.parent
    / "AgroMatch_Data_Iklim_METADATA_DIPERBAIKI.xlsx"
)
file_srtm = folder / "Elevasi_27_Wilayah_Jawa_Barat_SRTM30m.xlsx"
file_tanah = folder / "Data_Elevasi_dan_Jenis_Tanah_Jawa_Barat.xlsx"

output = Path(__file__).parent.parent / "hasil_validasi_tahap3.xlsx"

TARGET_BARIS = 9497


# ==========================================
# 2. FUNGSI STANDARISASI NAMA
# ==========================================

def normalisasi(nama):
    """
    Mempertahankan identitas Kabupaten dan Kota.
    Contoh:
    Kabupaten Bogor -> KABUPATEN BOGOR
    Kota Bogor      -> KOTA BOGOR
    """

    nama = str(nama).upper().strip()

    nama = nama.replace("KAB. ", "KABUPATEN ")

    return " ".join(nama.split())


def angka_kode(nilai):
    try:
        return round(float(nilai), 2)
    except (ValueError, TypeError):
        return None


# ==========================================
# 3. MEMBACA DATA
# ==========================================

print("Membaca ketiga file sumber...")

iklim = pd.read_excel(
    file_iklim,
    sheet_name="Data_Harian"
)

koordinat_iklim = pd.read_excel(
    file_iklim,
    sheet_name="Koordinat"
)

srtm = pd.read_excel(
    file_srtm,
    sheet_name="Elevasi_27_Wilayah"
)

tanah = pd.read_excel(
    file_tanah,
    sheet_name="Data_Wilayah_Jawa_Barat",
    header=3
)

for df in [iklim, koordinat_iklim, srtm, tanah]:
    df.columns = df.columns.astype(str).str.strip()


# ==========================================
# 4. MEMBUAT KUNCI WILAYAH
# ==========================================

iklim["Kunci"] = iklim["Wilayah"].apply(normalisasi)

srtm["Kunci"] = srtm["bps_kota_nama"].apply(normalisasi)

koordinat_iklim["Kunci"] = (
    koordinat_iklim["bps_kota_nama"].apply(normalisasi)
)

tanah["Kunci"] = (
    tanah["Kabupaten / Kota"].apply(normalisasi)
)


# ==========================================
# 5. MEMBUAT DATA REFERENSI SRTM
# ==========================================

referensi = srtm[[
    "Kunci",
    "kemendagri_kota_kode",
    "latitude",
    "longitude",
    "elevasi_srtm30m_mdpl"
]].copy()

referensi = referensi.rename(columns={
    "kemendagri_kota_kode": "Kode_Kemendagri_Acuan",
    "latitude": "Latitude_Acuan",
    "longitude": "Longitude_Acuan",
    "elevasi_srtm30m_mdpl": "Elevasi_Titik_SRTM"
})

# Pastikan tidak ada kunci wilayah ganda
if referensi["Kunci"].duplicated().any():
    raise ValueError(
        "Terdapat nama wilayah ganda pada tabel SRTM."
    )


# ==========================================
# 6. PEMERIKSAAN DATA HARIAN
# ==========================================

hasil_harian = []

for wilayah, grup in iklim.groupby("Kunci"):

    lat = grup["Latitude"].dropna().unique()
    lon = grup["Longitude"].dropna().unique()
    kode = grup["Kode_Kemendagri"].dropna().unique()

    hasil_harian.append({

        "Wilayah": grup["Wilayah"].iloc[0],

        "Kunci": wilayah,

        "Jumlah_Baris": len(grup),

        "Target_Baris": TARGET_BARIS,

        "Jumlah_Baris_Sesuai": len(grup) == TARGET_BARIS,

        "Jumlah_Latitude_Unik": len(lat),

        "Jumlah_Longitude_Unik": len(lon),

        "Latitude_Data_Harian": (
            lat[0] if len(lat) == 1 else None
        ),

        "Longitude_Data_Harian": (
            lon[0] if len(lon) == 1 else None
        ),

        "Kode_Kemendagri_Data_Harian": (
            kode[0] if len(kode) == 1 else None
        )

    })

harian = pd.DataFrame(hasil_harian)

cek_harian = harian.merge(
    referensi,
    on="Kunci",
    how="outer",
    indicator=True,
    validate="one_to_one"
)

cek_harian["Selisih_Latitude"] = (
    cek_harian["Latitude_Data_Harian"]
    - cek_harian["Latitude_Acuan"]
)

cek_harian["Selisih_Longitude"] = (
    cek_harian["Longitude_Data_Harian"]
    - cek_harian["Longitude_Acuan"]
)

cek_harian["Koordinat_Sesuai"] = (
    cek_harian["Selisih_Latitude"].abs().le(0.00001)
    & cek_harian["Selisih_Longitude"].abs().le(0.00001)
)

cek_harian["Kode_Kemendagri_Sesuai"] = (
    cek_harian["Kode_Kemendagri_Data_Harian"].apply(angka_kode)
    == cek_harian["Kode_Kemendagri_Acuan"].apply(angka_kode)
)

cek_harian["Status_Validasi"] = (
    (cek_harian["_merge"] == "both")
    & cek_harian["Koordinat_Sesuai"]
    & cek_harian["Kode_Kemendagri_Sesuai"]
    & cek_harian["Jumlah_Baris_Sesuai"].fillna(False)
    & cek_harian["Jumlah_Latitude_Unik"].eq(1)
    & cek_harian["Jumlah_Longitude_Unik"].eq(1)
)


# ==========================================
# 7. PEMERIKSAAN SHEET KOORDINAT
# ==========================================

cek_koordinat = koordinat_iklim.merge(
    referensi,
    on="Kunci",
    how="outer",
    indicator=True,
    validate="one_to_one"
)

cek_koordinat["Latitude_Sesuai"] = (
    cek_koordinat["latitude"]
    .sub(cek_koordinat["Latitude_Acuan"])
    .abs().le(0.00001)
)

cek_koordinat["Longitude_Sesuai"] = (
    cek_koordinat["longitude"]
    .sub(cek_koordinat["Longitude_Acuan"])
    .abs().le(0.00001)
)

cek_koordinat["Kode_Sesuai"] = (
    cek_koordinat["kemendagri_kota_kode"].apply(angka_kode)
    == cek_koordinat["Kode_Kemendagri_Acuan"].apply(angka_kode)
)

cek_koordinat["Status_Validasi"] = (
    (cek_koordinat["_merge"] == "both")
    & cek_koordinat["Latitude_Sesuai"]
    & cek_koordinat["Longitude_Sesuai"]
    & cek_koordinat["Kode_Sesuai"]
)


# ==========================================
# 8. PEMERIKSAAN ELEVASI DAN TANAH
# ==========================================

cek_tanah = tanah.merge(
    referensi,
    on="Kunci",
    how="outer",
    indicator=True,
    validate="one_to_one"
)

cek_tanah["Elevasi_Titik_Dalam_Rentang"] = (
    cek_tanah["Elevasi_Titik_SRTM"].between(
        cek_tanah["Elevasi_Min (mdpl)"],
        cek_tanah["Elevasi_Maks (mdpl)"]
    )
)

cek_tanah["Status_Validasi"] = (
    (cek_tanah["_merge"] == "both")
    & cek_tanah["Elevasi_Titik_Dalam_Rentang"]
)


# ==========================================
# 9. RINGKASAN HASIL
# ==========================================

ringkasan = pd.DataFrame({

    "Pemeriksaan": [

        "Jumlah wilayah referensi SRTM",

        "Jumlah wilayah data harian",

        "Jumlah wilayah koordinat iklim",

        "Jumlah wilayah tabel tanah",

        "Wilayah data harian dengan jumlah baris sesuai",

        "Koordinat harian sesuai SRTM",

        "Kode Kemendagri harian sesuai",

        "Wilayah harian lolos seluruh pemeriksaan",

        "Koordinat pada sheet Koordinat sesuai SRTM",

        "Kode pada sheet Koordinat sesuai SRTM",

        "Wilayah koordinat lolos seluruh pemeriksaan",

        "Elevasi titik berada dalam rentang wilayah",

        "Wilayah tanah lolos seluruh pemeriksaan"

    ],

    "Jumlah": [

        len(referensi),

        iklim["Kunci"].nunique(),

        koordinat_iklim["Kunci"].nunique(),

        tanah["Kunci"].nunique(),

        cek_harian["Jumlah_Baris_Sesuai"].fillna(False).sum(),

        cek_harian["Koordinat_Sesuai"].sum(),

        cek_harian["Kode_Kemendagri_Sesuai"].sum(),

        cek_harian["Status_Validasi"].sum(),

        (cek_koordinat["Latitude_Sesuai"] &
         cek_koordinat["Longitude_Sesuai"]).sum(),

        cek_koordinat["Kode_Sesuai"].sum(),

        cek_koordinat["Status_Validasi"].sum(),

        cek_tanah["Elevasi_Titik_Dalam_Rentang"].sum(),

        cek_tanah["Status_Validasi"].sum()

    ]

})


# ==========================================
# 10. SIMPAN HASIL
# ==========================================

with pd.ExcelWriter(output, engine="openpyxl") as writer:

    ringkasan.to_excel(
        writer,
        sheet_name="Ringkasan",
        index=False
    )

    cek_harian.to_excel(
        writer,
        sheet_name="Cek_Data_Harian",
        index=False
    )

    cek_koordinat.to_excel(
        writer,
        sheet_name="Cek_Koordinat",
        index=False
    )

    cek_tanah.to_excel(
        writer,
        sheet_name="Cek_Elevasi_Tanah",
        index=False
    )


# ==========================================
# 11. MENAMPILKAN HASIL
# ==========================================

print("\n======================================")
print("VALIDASI TAHAP 3 SELESAI")
print("======================================")

print("\nRINGKASAN:")
print(ringkasan.to_string(index=False))

print("\nSTATUS DATA HARIAN:")
print(
    cek_harian[[
        "Wilayah",
        "Jumlah_Baris",
        "Koordinat_Sesuai",
        "Kode_Kemendagri_Sesuai",
        "Status_Validasi"
    ]].to_string(index=False)
)

print("\nHASIL DISIMPAN DI:")
print(output)
