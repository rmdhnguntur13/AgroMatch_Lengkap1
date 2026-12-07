
import pandas as pd
from pathlib import Path

folder = Path(__file__).parent.parent / "Data Asli"

daftar_file = [
    "Elevasi_27_Wilayah_Jawa_Barat_SRTM30m.xlsx",
    "Data_Elevasi_dan_Jenis_Tanah_Jawa_Barat.xlsx",
    "AgroMatch_Data_Iklim_Final_2000-2025_UPDATED.xlsx"
]

for nama_file in daftar_file:
    path = folder / nama_file

    print("\n" + "=" * 70)
    print("NAMA FILE:", nama_file)

    if not path.exists():
        print("FILE TIDAK DITEMUKAN!")
        continue

    excel = pd.ExcelFile(path)

    print("DAFTAR SHEET:", excel.sheet_names)

    for sheet in excel.sheet_names:
        df = pd.read_excel(path, sheet_name=sheet, nrows=5)

        print("\nSHEET:", sheet)
        print("NAMA KOLOM:")
        print(df.columns.tolist())

        print("\nCONTOH 5 BARIS:")
        print(df.head().to_string(index=False))

print("\nPEMERIKSAAN STRUKTUR SELESAI")
