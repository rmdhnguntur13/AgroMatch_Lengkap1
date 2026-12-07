
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).parent.parent

INPUT = ROOT / "AgroMatch_Simulasi_Waktu_Tanam.xlsx"
OUTPUT = ROOT / "AgroMatch_Pemeriksaan_Akhir_Simulasi.xlsx"

TAHUN_TARGET = 25
DOY_TARGET = set(range(1, 366))

# ==========================================
# 1. MEMBACA HASIL SIMULASI
# ==========================================

print("Membaca hasil simulasi...")

df = pd.read_excel(
    INPUT,
    sheet_name="Seluruh_Simulasi"
)

rekomendasi = pd.read_excel(
    INPUT,
    sheet_name="Rekomendasi_DOY"
)

# ==========================================
# 2. PEMERIKSAAN KELENGKAPAN DOY
# ==========================================

hasil_doy = []
hasil_tahun = []
hasil_rekomendasi = []

for (wilayah, tanaman), grup in df.groupby(
    ["Wilayah", "Tanaman"]
):

    doy_unik = set(grup["DOY_Tanam"].dropna().astype(int))

    jumlah_doy = len(doy_unik)
    doy_hilang = sorted(DOY_TARGET - doy_unik)

    duplikat_doy = grup["DOY_Tanam"].duplicated().sum()

    tahun_min = grup["Jumlah_Tahun_Dianalisis"].min()
    tahun_max = grup["Jumlah_Tahun_Dianalisis"].max()

    hasil_doy.append({
        "Wilayah": wilayah,
        "Tanaman": tanaman,
        "Jumlah_DOY": jumlah_doy,
        "DOY_Hilang": len(doy_hilang),
        "DOY_Duplikat": duplikat_doy,
        "Status_DOY": (
            "LENGKAP"
            if jumlah_doy == 365
            and len(doy_hilang) == 0
            and duplikat_doy == 0
            else "PERLU DIPERIKSA"
        )
    })

    hasil_tahun.append({
        "Wilayah": wilayah,
        "Tanaman": tanaman,
        "Tahun_Minimum": tahun_min,
        "Tahun_Maksimum": tahun_max,
        "Status_Tahun": (
            "LENGKAP"
            if tahun_min == TAHUN_TARGET
            and tahun_max == TAHUN_TARGET
            else "PERLU DIPERIKSA"
        )
    })

    # ======================================
    # 3. PEMERIKSAAN PERINGKAT REKOMENDASI
    # ======================================

    grup_urut = grup.sort_values(
        [
            "Defisit_Rata_rata_mm",
            "Hari_Defisit_Rata_rata",
            "DOY_Tanam"
        ]
    )

    terbaik = grup_urut.iloc[0]

    rec = rekomendasi[
        (rekomendasi["Wilayah"] == wilayah)
        & (rekomendasi["Tanaman"] == tanaman)
    ]

    if len(rec) == 1:

        rec = rec.iloc[0]

        selisih = abs(
            float(rec["Defisit_Rata_rata_mm"])
            - float(terbaik["Defisit_Rata_rata_mm"])
        )

        status = (
            "SESUAI"
            if int(rec["DOY_Tanam"]) == int(terbaik["DOY_Tanam"])
            and selisih < 0.000001
            else "PERLU DIPERIKSA"
        )

        doy_rekomendasi = int(rec["DOY_Tanam"])

    else:
        selisih = np.nan
        status = "JUMLAH REKOMENDASI TIDAK SESUAI"
        doy_rekomendasi = np.nan

    hasil_rekomendasi.append({
        "Wilayah": wilayah,
        "Tanaman": tanaman,
        "DOY_Hasil_Simulasi": int(terbaik["DOY_Tanam"]),
        "DOY_Rekomendasi": doy_rekomendasi,
        "Defisit_Minimum_mm": terbaik["Defisit_Rata_rata_mm"],
        "Selisih_Defisit": selisih,
        "Status": status
    })

# ==========================================
# 4. MEMBUAT TABEL HASIL QC
# ==========================================

qc_doy = pd.DataFrame(hasil_doy)
qc_tahun = pd.DataFrame(hasil_tahun)
qc_rekomendasi = pd.DataFrame(hasil_rekomendasi)

# ==========================================
# 5. DISTRIBUSI WAKTU TANAM
# ==========================================

tanggal_acuan = (
    pd.Timestamp("2001-01-01")
    + pd.to_timedelta(
        rekomendasi["DOY_Tanam"] - 1,
        unit="D"
    )
)

rekomendasi["Bulan_Tanam"] = tanggal_acuan.dt.month

nama_bulan = {
    1: "Januari", 2: "Februari", 3: "Maret",
    4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober",
    11: "November", 12: "Desember"
}

rekomendasi["Nama_Bulan"] = (
    rekomendasi["Bulan_Tanam"].map(nama_bulan)
)

distribusi_bulan = (
    rekomendasi.groupby("Nama_Bulan")
    .agg(
        Jumlah_Rekomendasi=("DOY_Tanam", "count")
    )
    .reset_index()
)

# ==========================================
# 6. RINGKASAN PEMERIKSAAN
# ==========================================

ringkasan = pd.DataFrame([
    {
        "Pemeriksaan": "Jumlah wilayah",
        "Hasil": df["Wilayah"].nunique()
    },
    {
        "Pemeriksaan": "Jumlah komoditas",
        "Hasil": df["Tanaman"].nunique()
    },
    {
        "Pemeriksaan": "Jumlah kombinasi",
        "Hasil": len(qc_doy)
    },
    {
        "Pemeriksaan": "Jumlah baris simulasi",
        "Hasil": len(df)
    },
    {
        "Pemeriksaan": "Kombinasi dengan 365 DOY lengkap",
        "Hasil": (qc_doy["Status_DOY"] == "LENGKAP").sum()
    },
    {
        "Pemeriksaan": "Kombinasi dengan 25 tahun lengkap",
        "Hasil": (qc_tahun["Status_Tahun"] == "LENGKAP").sum()
    },
    {
        "Pemeriksaan": "Rekomendasi sesuai hasil minimum",
        "Hasil": (qc_rekomendasi["Status"] == "SESUAI").sum()
    },
    {
        "Pemeriksaan": "Jumlah rekomendasi",
        "Hasil": len(rekomendasi)
    }
])

# ==========================================
# 7. MENYIMPAN HASIL
# ==========================================

with pd.ExcelWriter(
    OUTPUT,
    engine="openpyxl"
) as writer:

    ringkasan.to_excel(
        writer,
        sheet_name="Ringkasan",
        index=False
    )

    qc_doy.to_excel(
        writer,
        sheet_name="QC_DOY",
        index=False
    )

    qc_tahun.to_excel(
        writer,
        sheet_name="QC_Tahun",
        index=False
    )

    qc_rekomendasi.to_excel(
        writer,
        sheet_name="QC_Rekomendasi",
        index=False
    )

    distribusi_bulan.to_excel(
        writer,
        sheet_name="Distribusi_Bulan",
        index=False
    )

    rekomendasi.to_excel(
        writer,
        sheet_name="Rekomendasi_dengan_Bulan",
        index=False
    )

print("\n================================")
print("PEMERIKSAAN AKHIR SELESAI")
print("================================")

print("\n=== RINGKASAN ===")
print(ringkasan.to_string(index=False))

print("\n=== DISTRIBUSI BULAN TANAM ===")
print(distribusi_bulan.to_string(index=False))

print("\n=== REKOMENDASI YANG PERLU DIPERIKSA ===")

masalah = qc_rekomendasi[
    qc_rekomendasi["Status"] != "SESUAI"
]

if masalah.empty:
    print("Tidak ditemukan masalah.")
else:
    print(masalah.to_string(index=False))

print("\nFile hasil:", OUTPUT)

