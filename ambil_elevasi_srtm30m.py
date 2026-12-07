import pandas as pd
import requests
import time
from pathlib import Path

# Letakkan file ini satu folder dengan "Longlat wilayah.xlsx", lalu jalankan:
# py ambil_elevasi_srtm30m.py

INPUT = Path('Longlat wilayah.xlsx')
OUTPUT = Path('Elevasi_27_Wilayah_Jawa_Barat_SRTM30m.xlsx')
API = 'https://api.opentopodata.org/v1/srtm30m'

if not INPUT.exists():
    raise FileNotFoundError(f'File tidak ditemukan: {INPUT.resolve()}')

df = pd.read_excel(INPUT)
required = {'latitude', 'longitude', 'bps_kota_nama'}
missing = required - set(df.columns)
if missing:
    raise ValueError(f'Kolom wajib tidak ditemukan: {sorted(missing)}')

# API publik OpenTopoData membatasi jumlah titik per permintaan; 27 titik dikirim bertahap.
results = []
for start in range(0, len(df), 100):
    chunk = df.iloc[start:start+100]
    locations = '|'.join(f"{r.latitude},{r.longitude}" for r in chunk.itertuples())
    response = requests.get(API, params={'locations': locations}, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if payload.get('status') != 'OK':
        raise RuntimeError(f'API mengembalikan status: {payload.get("status")}')
    results.extend(payload.get('results', []))
    time.sleep(1)

if len(results) != len(df):
    raise RuntimeError(f'Jumlah hasil ({len(results)}) tidak sama dengan jumlah titik ({len(df)}).')

df['elevasi_srtm30m_mdpl'] = [x.get('elevation') for x in results]
df['sumber_elevasi'] = 'OpenTopoData – SRTM 30m'
df['koordinat_query'] = [f"{r.latitude}, {r.longitude}" for r in df.itertuples()]
df['catatan'] = 'Elevasi pada titik koordinat representatif wilayah; bukan rerata elevasi seluruh kabupaten/kota.'

with pd.ExcelWriter(OUTPUT, engine='openpyxl') as writer:
    df.to_excel(writer, index=False, sheet_name='Elevasi_27_Wilayah')
    pd.DataFrame([
        ['Sumber DEM', 'SRTM 30m melalui OpenTopoData API'],
        ['Resolusi', 'Sekitar 30 meter'],
        ['Metode', 'Ekstraksi nilai elevasi pada 27 koordinat latitude-longitude dari file input'],
        ['Interpretasi', 'Nilai merupakan elevasi titik koordinat representatif, bukan rata-rata atau rentang elevasi wilayah administratif'],
        ['Tanggal pengambilan', pd.Timestamp.now().strftime('%Y-%m-%d')],
        ['Catatan', 'Periksa apakah titik koordinat benar-benar mewakili lokasi data iklim yang digunakan. Untuk analisis spasial seluruh wilayah, gunakan statistik zonal dari DEM yang mencakup poligon administrasi.'],
    ], columns=['Aspek', 'Keterangan']).to_excel(writer, index=False, sheet_name='Metode')

print(f'Selesai. File tersimpan: {OUTPUT.resolve()}')
print(df[['bps_kota_nama', 'latitude', 'longitude', 'elevasi_srtm30m_mdpl']].to_string(index=False))
