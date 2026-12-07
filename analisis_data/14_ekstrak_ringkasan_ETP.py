
from pathlib import Path
import pandas as pd

folder = Path(__file__).resolve().parent.parent

files = list(folder.rglob(
    "ETP_Penman_Monteith_Jawa_Barat_27_Wilayah_Terisi*"
))

if not files:
    print("File tidak ditemukan.")
else:
    file = files[0]

    # Baca tabel ringkasan dengan header pada baris ketiga
    df = pd.read_excel(
        file,
        sheet_name="Daftar_Wilayah",
        header=2
    )

    print("\nRINGKASAN ETO LAMA - 27 WILAYAH")
    print(df.to_string(index=False))

    # Periksa struktur sheet perhitungan
    excel = pd.ExcelFile(file)
    sheet = "Kab Bandung"

    detail = pd.read_excel(
        file,
        sheet_name=sheet,
        header=None
    )

    print("\nCONTOH STRUKTUR SHEET:", sheet)
    print(detail.iloc[0:20, 0:38].to_string(index=False, header=False))
