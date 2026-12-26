# TAHAP 3: menyamakan format huruf
from pathlib import Path

import pandas as pd

# Folder tempat hasil tiap tahap disimpan
FOLDER_HASIL = Path(__file__).resolve().parent.parent / "csv"

# Baca hasil tahap sebelumnya
df = pd.read_csv(FOLDER_HASIL / "02_setelah_hapus_spasi.csv", encoding="utf-8-sig")

# Kolom "Source URL" dikecualikan supaya alamat tautan tidak rusak
kolom_judul = [
    c for c in df.columns
    if c != "Source URL" and not pd.api.types.is_numeric_dtype(df[c])
]

for kolom in kolom_judul:
    df[kolom] = df[kolom].str.title()

# Cek hasil standarisasi
print(df["Type"].value_counts())
print("Jumlah kategori unik:", df["Type"].nunique())
print("Jumlah nama penyebab unik:", df["Cause"].nunique())

# Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
df.to_csv(FOLDER_HASIL / "03_setelah_huruf_judul.csv", index=False, encoding="utf-8-sig")
print("[Tersimpan] 03_setelah_huruf_judul.csv")
