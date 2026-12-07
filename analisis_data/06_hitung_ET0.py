
from pathlib import Path
import numpy as np
import pandas as pd

# =====================================================
# 1. LOKASI FILE
# =====================================================
ROOT = Path(__file__).parent.parent

FILE_INPUT = ROOT / "AgroMatch_Data_Iklim_METADATA_DIPERBAIKI.xlsx"
FILE_OUTPUT = ROOT / "AgroMatch_Hasil_ET0_Harian.xlsx"

# =====================================================
# 2. BACA DATA
# =====================================================
df = pd.read_excel(FILE_INPUT, sheet_name="Data_Harian")

df["Tanggal"] = pd.to_datetime(df["Tanggal"])
df["DOY"] = df["Tanggal"].dt.day_of_year

# Penyesuaian tahun kabisat setelah 29 Februari
tahun_kabisat = df["Tanggal"].dt.is_leap_year
setelah_februari = df["Tanggal"].dt.month > 2

df.loc[
    tahun_kabisat & setelah_februari,
    "DOY"
] -= 1
kolom = [
    "Latitude", "Longitude", "T2M", "T2M_MAX",
    "T2M_MIN", "RH2M", "ALLSKY_SFC_SW_DWN",
    "WS2M"
]

for c in kolom:
    df[c] = pd.to_numeric(df[c], errors="coerce")
    df.loc[df[c] <= -900, c] = np.nan

# =====================================================
# 3. FUNGSI FAO-56 PENMAN-MONTEITH
# =====================================================
def hitung_et0(data):
    T = data["T2M"].to_numpy()
    Tmax = data["T2M_MAX"].to_numpy()
    Tmin = data["T2M_MIN"].to_numpy()
    RH = data["RH2M"].to_numpy()
    Rs = data["ALLSKY_SFC_SW_DWN"].to_numpy()
    u2 = data["WS2M"].to_numpy()
    lat = np.radians(data["Latitude"].to_numpy())
    z = data["Elevasi_mdpl"].to_numpy()
    J = data["DOY"].to_numpy()

    # Tekanan atmosfer dan konstanta psikrometrik
    P = 101.3 * ((293 - 0.0065 * z) / 293) ** 5.26
    gamma = 0.000665 * P

    # Tekanan uap jenuh
    es_tmax = 0.6108 * np.exp((17.27 * Tmax) / (Tmax + 237.3))
    es_tmin = 0.6108 * np.exp((17.27 * Tmin) / (Tmin + 237.3))
    es = (es_tmax + es_tmin) / 2

    # Tekanan uap aktual dari kelembapan relatif rata-rata
    ea = es * RH / 100

    # Kemiringan kurva tekanan uap
    delta = (
        4098 * (0.6108 * np.exp((17.27 * T) / (T + 237.3)))
        / ((T + 237.3) ** 2)
    )

    # Radiasi ekstraterestrial (Ra)
    dr = 1 + 0.033 * np.cos(2 * np.pi * J / 365)
    solar_declination = 0.409 * np.sin(2 * np.pi * J / 365 - 1.39)
    ws_angle = np.arccos(
        np.clip(-np.tan(lat) * np.tan(solar_declination), -1, 1)
    )

    Ra = (
        (24 * 60 / np.pi) * 0.0820 * dr *
        (
            ws_angle * np.sin(lat) * np.sin(solar_declination)
            + np.cos(lat) * np.cos(solar_declination)
            * np.sin(ws_angle)
        )
    )

    # Radiasi langit cerah
    Rso = (0.75 + 0.00002 * z) * Ra

    # Radiasi netto gelombang pendek
    Rns = 0.77 * Rs

    # Rasio radiasi aktual terhadap radiasi langit cerah
    rasio = np.divide(
        Rs, Rso,
        out=np.full_like(Rs, np.nan),
        where=Rso > 0
    )
    rasio = np.clip(rasio, 0.30, 1.0)

    # Radiasi netto gelombang panjang
    sigma = 4.903e-9
    TmaxK = Tmax + 273.16
    TminK = Tmin + 273.16

    Rnl = (
        sigma * ((TmaxK**4 + TminK**4) / 2)
        * (0.34 - 0.14 * np.sqrt(np.maximum(ea, 0)))
        * (1.35 * rasio - 0.35)
    )

    Rn = Rns - Rnl

    # Fluks panas tanah harian diasumsikan nol
    G = 0

    # FAO-56 Penman-Monteith
    ET0 = (
        0.408 * delta * (Rn - G)
        + gamma * (900 / (T + 273)) * u2 * (es - ea)
    ) / (
        delta + gamma * (1 + 0.34 * u2)
    )

    return ET0


# =====================================================
# 4. GABUNGKAN ELEVASI SRTM BERDASARKAN KOORDINAT
# =====================================================
file_elevasi = (
    ROOT / "Data Asli" /
    "Elevasi_27_Wilayah_Jawa_Barat_SRTM30m.xlsx"
)

elev = pd.read_excel(
    file_elevasi,
    sheet_name="Elevasi_27_Wilayah"
)

# Pastikan koordinat berupa angka
for c in ["Latitude", "Longitude"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

for c in ["latitude", "longitude"]:
    elev[c] = pd.to_numeric(elev[c], errors="coerce")

# Pembulatan koordinat untuk menyamakan presisi
df["lat_key"] = df["Latitude"].round(5)
df["lon_key"] = df["Longitude"].round(5)

elev["lat_key"] = elev["latitude"].round(5)
elev["lon_key"] = elev["longitude"].round(5)

# Ambil koordinat dan elevasi SRTM
elevasi_ref = elev[
    ["lat_key", "lon_key", "elevasi_srtm30m_mdpl"]
].copy()

# Cek agar satu koordinat hanya memiliki satu elevasi
if elevasi_ref.duplicated(["lat_key", "lon_key"]).any():
    raise ValueError("Ada koordinat SRTM yang duplikat!")

df = df.merge(
    elevasi_ref,
    on=["lat_key", "lon_key"],
    how="left",
    validate="many_to_one"
)

print("\n=== DAFTAR KOLOM DATA ===")
print(df.columns.tolist())

# =====================================================
# PEMERIKSAAN INPUT ET0
# =====================================================


print("\n=== DAFTAR KOLOM DATA ===")
print(df.columns.tolist())
kolom_input = [
    "T2M", "T2M_MAX", "T2M_MIN",
    "RH2M", "ALLSKY_SFC_SW_DWN",
    "WS2M"
]

print("\n=== PEMERIKSAAN INPUT ET0 ===")

for c in kolom_input:
    print(
        c,
        "| Kosong:", df[c].isna().sum(),
        "| Minimum:", df[c].min(),
        "| Maksimum:", df[c].max()
    )

print(
    "RH di luar 0-100:",
    ((df["RH2M"] < 0) | (df["RH2M"] > 100)).sum()
)

print(
    "Kecepatan angin negatif:",
    (df["WS2M"] < 0).sum()
)

print(
    "Radiasi negatif:",
    (df["ALLSKY_SFC_SW_DWN"] < 0).sum()
)

print(
    "Tmax lebih kecil dari Tmin:",
    (df["T2M_MAX"] < df["T2M_MIN"]).sum()
)

df = df.rename(
    columns={"elevasi_srtm30m_mdpl": "Elevasi_mdpl"}
)

df.drop(
    columns=["lat_key", "lon_key"],
    inplace=True
)

print("\n=== PEMERIKSAAN ELEVASI ===")
print("Elevasi kosong:", df["Elevasi_mdpl"].isna().sum())
print("Jumlah elevasi unik:", df["Elevasi_mdpl"].nunique())

# =====================================================
# 5. HITUNG ET0 DAN QC
# =====================================================
df["ET0_mm_hari"] = hitung_et0(df)

df["Status_ET0"] = np.select(
    [
        df["ET0_mm_hari"].isna(),
        df["ET0_mm_hari"] < 0,
        df["ET0_mm_hari"] > 15
    ],
    [
        "Data tidak lengkap",
        "Perlu pemeriksaan: ET0 negatif",
        "Perlu pemeriksaan: ET0 tinggi"
    ],
    default="Normal"
)

# =====================================================
# 6. RINGKASAN KUALITAS DATA
# =====================================================
qc = (
    df.groupby("Wilayah")
    .agg(
        Jumlah_Data=("ET0_mm_hari", "size"),
        ET0_Kosong=("ET0_mm_hari", lambda x: x.isna().sum()),
        ET0_Rata_rata=("ET0_mm_hari", "mean"),
        ET0_Min=("ET0_mm_hari", "min"),
        ET0_Maks=("ET0_mm_hari", "max"),
        Data_Perlu_Pemeriksaan=(
            "Status_ET0",
            lambda x: x.str.startswith("Perlu pemeriksaan").sum()
        )
    )
    .reset_index()
)

# =====================================================
# 7. SIMPAN HASIL
# =====================================================
with pd.ExcelWriter(FILE_OUTPUT, engine="openpyxl") as writer:
    df.to_excel(
        writer, sheet_name="Data_Harian_ET0", index=False
    )
    qc.to_excel(
        writer, sheet_name="QC_ET0", index=False
    )

print("SELESAI")
print("Jumlah baris:", len(df))
print("Jumlah wilayah:", df["Wilayah"].nunique())
print("ET0 kosong:", df["ET0_mm_hari"].isna().sum())
print("File hasil:", FILE_OUTPUT)
print("\nRingkasan ET0:")
print(qc.to_string(index=False))
