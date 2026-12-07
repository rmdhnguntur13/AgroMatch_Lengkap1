
from pathlib import Path
from openpyxl import load_workbook

folder = Path(__file__).resolve().parent.parent

files = list(folder.rglob(
    "ETP_Penman_Monteith_Jawa_Barat_27_Wilayah_Terisi*"
))

if not files:
    print("File tidak ditemukan.")
    raise SystemExit

file = files[0]

wb_formula = load_workbook(file, data_only=False)
wb_value = load_workbook(file, data_only=True)

wsf = wb_formula["Kab Bandung"]
wsv = wb_value["Kab Bandung"]

print("\nPEMERIKSAAN KOMPONEN PERHITUNGAN ET0")
print("=" * 90)

for row in range(10, 13):
    print(f"\nBARIS DATA: {row}")

    for col in range(30, 39):
        cell_formula = wsf.cell(row, col)
        cell_value = wsv.cell(row, col)

        print(
            f"{cell_formula.coordinate}: "
            f"Formula = {cell_formula.value} | "
            f"Nilai = {cell_value.value}"
        )

print("\nPEMERIKSAAN FORMULA KETERANGAN")
print("=" * 90)

for row in range(3, 10):
    for col in range(15, 39):
        value = wsf.cell(row, col).value

        if value is not None:
            print(
                f"{wsf.cell(row, col).coordinate}: {value}"
            )
