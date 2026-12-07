
from pathlib import Path
import pandas as pd

# Folder utama proyek
folder = Path(__file__).resolve().parent.parent

# Cari file berdasarkan nama
hasil = list(folder.rglob("ETP_Penman_Monteith_Jawa_Barat_27_Wilayah_Terisi*"))

if not hasil:
    print("FILE TIDAK DITEMUKAN!")
    print("Pastikan file berada di dalam folder AgroMatch_Lengkap1.")
else:
    file = hasil[0]
    print("\nFILE DITEMUKAN:")
    print(file)

    excel = pd.ExcelFile(file)

    print("\nDAFTAR SHEET:")
    print(excel.sheet_names)

    for sheet in excel.sheet_names:
        print("\n" + "=" * 60)
        print("SHEET:", sheet)

        df = pd.read_excel(file, sheet_name=sheet)

        print("\nUKURAN DATA:", df.shape)
        print("\nNAMA KOLOM:")
        print(df.columns.tolist())

        print("\n5 BARIS PERTAMA:")
        print(df.head().to_string(index=False))

        print("\nRINGKASAN ANGKA:")
        print(df.describe().to_string())
