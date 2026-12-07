
from pathlib import Path
from openpyxl import load_workbook

folder = Path(__file__).resolve().parent.parent

files = list(folder.rglob(
    "ETP_Penman_Monteith_Jawa_Barat_27_Wilayah_Terisi*"
))

if not files:
    print("File ETP tidak ditemukan.")
    raise SystemExit

file = files[0]

# Membaca formula asli Excel
wb = load_workbook(file, data_only=False)
ws = wb["Kab Bandung"]

print("\nFORMULA DAN NILAI PADA BARIS DATA PERTAMA")
print("-" * 70)

for col in range(1, 39):
    nama_kolom = ws.cell(8, col).value
    nilai = ws.cell(9, col).value

    print(
        f"Kolom {col} | "
        f"{nama_kolom} | "
        f"{nilai}"
    )

print("\nFORMULA PADA SEL ET0")
print("-" * 70)

for row in range(9, 15):
    print(
        f"Baris {row}: "
        f"ET0 = {ws.cell(row, 38).value}"
    )
