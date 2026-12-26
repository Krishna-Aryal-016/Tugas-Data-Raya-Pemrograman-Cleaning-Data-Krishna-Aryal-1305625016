# TAHAP 4: menghapus data duplikat (setelah teks seragam, agar duplikat tersembunyi ikut terdeteksi)
from pathlib import Path

import pandas as pd

# Folder tempat hasil tiap tahap disimpan
FOLDER_HASIL = Path(__file__).resolve().parent.parent / "csv"

# Baca hasil tahap sebelumnya
df = pd.read_csv(FOLDER_HASIL / "03_setelah_huruf_judul.csv", encoding="utf-8-sig")

print("Jumlah baris sebelum:", df.shape[0])
df = df.drop_duplicates()
print("Jumlah baris sesudah:", df.shape[0])
print("Duplikat tersisa:", df.duplicated().sum())

# Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
df.to_csv(FOLDER_HASIL / "04_tanpa_duplikat.csv", index=False, encoding="utf-8-sig")
print("[Tersimpan] 04_tanpa_duplikat.csv")
