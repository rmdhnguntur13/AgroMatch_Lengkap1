
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).parent.parent

INPUT = ROOT / "AgroMatch_Hasil_ET0_Harian.xlsx"
OUTPUT = ROOT / "AgroMatch_Hasil_ETc_Harian.xlsx"

# DOY tanggal tanam
# 1 = 1 Januari
DOY_TANAM = 1

if not 1 <= DOY_TANAM <= 365:
    raise ValueError("DOY_TANAM harus berada pada rentang 1-365.")

# Kc: awal, tengah, akhir
# Fase: awal, perkembangan, pertengahan, akhir
TANAMAN = {
    "Cabai": {
        "kc": (0.60, 1.05, 0.90),
        "fase": (30, 40, 40, 20)
    },
    "Jagung": {
        "kc": (0.30, 1.20, 0.60),
        "fase": (25, 40, 40, 30)
    },
    "Kentang": {
        "kc": (0.50, 1.15, 0.75),
        "fase": (25, 30, 45, 30)
    },
    "Tomat": {
        "kc": (0.60, 1.15, 0.80),
        "fase": (30, 40, 40, 20)
    },
    "Kubis": {
        "kc": (0.70, 1.05, 0.95),
        "fase": (20, 30, 40, 20)
    },
    "Wortel": {
        "kc": (0.70, 1.05, 0.95),
        "fase": (20, 30, 40, 20)
    },
    "Padi": {
        "kc": (1.05, 1.20, 0.90),
        "fase": (30, 30, 60, 30)
    }
}

# =====================================================
# 1. MEMBACA DATA ET0
# =====================================================

df = pd.read_excel(INPUT, sheet_name="Data_Harian_ET0")

df["Tanggal"] = pd.to_datetime(df["Tanggal"])

df["ET0_mm_hari"] = pd.to_numeric(
    df["ET0_mm_hari"], errors="coerce"
)

# =====================================================
# 2. MENENTUKAN TANGGAL DAN UMUR TANAMAN
# =====================================================

tahun = df["Tanggal"].dt.year

# Tanggal tanam pada tahun berjalan
tanggal_tanam_ini = (
    pd.to_datetime(tahun.astype(str) + "-01-01")
    + pd.to_timedelta(DOY_TANAM - 1, unit="D")
)

# Menentukan tahun tanam terakhir yang sudah terjadi
tahun_tanam = np.where(
    df["Tanggal"] >= tanggal_tanam_ini,
    tahun,
    tahun - 1
)

df["Tahun_Tanam"] = tahun_tanam

# Tanggal tanam sebenarnya untuk setiap baris
df["Tanggal_Tanam"] = (
    pd.to_datetime(
        df["Tahun_Tanam"].astype(str) + "-01-01"
    )
    + pd.to_timedelta(DOY_TANAM - 1, unit="D")
)

# Umur tanaman berdasarkan selisih tanggal sebenarnya
df["Umur_Tanaman_hari"] = (
    df["Tanggal"] - df["Tanggal_Tanam"]
).dt.days

umur = df["Umur_Tanaman_hari"].to_numpy()

# =====================================================
# 3. FUNGSI PERHITUNGAN KC
# =====================================================

def buat_kc(umur, kc, fase):

    awal, perkembangan, tengah, akhir = fase
    kc_awal, kc_tengah, kc_akhir = kc

    kc_hasil = np.full(len(umur), np.nan, dtype=float)

    # Fase awal
    m = (umur >= 0) & (umur < awal)
    kc_hasil[m] = kc_awal

    # Fase perkembangan
    m = (
        (umur >= awal)
        & (umur < awal + perkembangan)
    )

    kc_hasil[m] = (
        kc_awal
        + (kc_tengah - kc_awal)
        * (umur[m] - awal) / perkembangan
    )

    # Fase pertengahan
    batas_tengah = awal + perkembangan

    m = (
        (umur >= batas_tengah)
        & (umur < batas_tengah + tengah)
    )

    kc_hasil[m] = kc_tengah

    # Fase akhir
    batas_akhir = batas_tengah + tengah

    m = (
        (umur >= batas_akhir)
        & (umur < batas_akhir + akhir)
    )

    kc_hasil[m] = (
        kc_tengah
        + (kc_akhir - kc_tengah)
        * (umur[m] - batas_akhir) / akhir
    )

    return kc_hasil


# =====================================================
# 4. PERHITUNGAN ETC HARIAN SETIAP TANAMAN
# =====================================================

ringkasan_per_musim = []
ringkasan_rata = []

for nama, parameter in TANAMAN.items():

    kc = buat_kc(
        umur,
        parameter["kc"],
        parameter["fase"]
    )

    kolom_kc = f"Kc_{nama}"
    kolom_etc = f"ETc_{nama}_mm_hari"

    df[kolom_kc] = kc

    df[kolom_etc] = (
        df["ET0_mm_hari"] * df[kolom_kc]
    )

    total_umur = sum(parameter["fase"])

    # Ringkasan setiap wilayah dan tahun tanam
    musim = (
        df.loc[df[kolom_etc].notna()]
        .groupby(["Wilayah", "Tahun_Tanam"])[kolom_etc]
        .agg(
            ETc_Rata_rata_mm_hari="mean",
            ETc_Total_mm="sum",
            Jumlah_Hari="count"
        )
        .reset_index()
    )

    musim["Tanaman"] = nama
    musim["Total_Umur_Hari"] = total_umur

    musim["Musim_Lengkap"] = (
        musim["Jumlah_Hari"] == total_umur
    )

    ringkasan_per_musim.append(musim)

    # Hanya musim tanam lengkap yang digunakan
    # untuk menghitung rata-rata kebutuhan air
    lengkap = musim[musim["Musim_Lengkap"]].copy()

    rata = (
        lengkap.groupby("Wilayah")
        .agg(
            ETc_Rata_rata_mm_hari=(
                "ETc_Rata_rata_mm_hari", "mean"
            ),
            ETc_Total_mm=(
                "ETc_Total_mm", "mean"
            ),
            Jumlah_Hari=(
                "Jumlah_Hari", "mean"
            ),
            Jumlah_Musim_Lengkap=(
                "Tahun_Tanam", "nunique"
            )
        )
        .reset_index()
    )

    rata["Tanaman"] = nama

    ringkasan_rata.append(rata)


# =====================================================
# 5. MENGGABUNGKAN RINGKASAN
# =====================================================

ringkasan_per_musim = pd.concat(
    ringkasan_per_musim,
    ignore_index=True
)

ringkasan = pd.concat(
    ringkasan_rata,
    ignore_index=True
)

# =====================================================
# 6. TABEL PARAMETER KC
# =====================================================

parameter_df = pd.DataFrame([
    {
        "Tanaman": nama,
        "Kc_awal": p["kc"][0],
        "Kc_tengah": p["kc"][1],
        "Kc_akhir": p["kc"][2],
        "Fase_awal_hari": p["fase"][0],
        "Fase_perkembangan_hari": p["fase"][1],
        "Fase_pertengahan_hari": p["fase"][2],
        "Fase_akhir_hari": p["fase"][3],
        "Total_umur_hari": sum(p["fase"])
    }
    for nama, p in TANAMAN.items()
])

# =====================================================
# 7. MENYIMPAN HASIL
# =====================================================

with pd.ExcelWriter(OUTPUT, engine="openpyxl") as writer:

    df.to_excel(
        writer,
        sheet_name="Data_ETc_Harian",
        index=False
    )

    ringkasan.to_excel(
        writer,
        sheet_name="Ringkasan_ETc",
        index=False
    )

    ringkasan_per_musim.to_excel(
        writer,
        sheet_name="ETc_Per_Musim",
        index=False
    )

    parameter_df.to_excel(
        writer,
        sheet_name="Parameter_Kc",
        index=False
    )

print("SELESAI")
print("Jumlah wilayah:", df["Wilayah"].nunique())
print("Jumlah baris:", len(df))
print("DOY tanam:", DOY_TANAM)

print(
    "Rentang tahun tanam:",
    df["Tahun_Tanam"].min(),
    "-",
    df["Tahun_Tanam"].max()
)

print("File hasil:", OUTPUT)

print("\nRingkasan ETc rata-rata per musim:")
print(ringkasan.to_string(index=False))

print("\nJumlah musim lengkap:")
print(
    ringkasan_per_musim.groupby("Tanaman")[
        "Musim_Lengkap"
    ].sum()
)
