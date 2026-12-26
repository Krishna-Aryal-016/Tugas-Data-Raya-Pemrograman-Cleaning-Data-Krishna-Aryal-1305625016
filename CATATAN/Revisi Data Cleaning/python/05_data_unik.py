# TAHAP 5: cek nilai tidak wajar, lalu sisakan satu baris per Penyebab-Jenis-Tahun
from pathlib import Path

import pandas as pd

# Folder tempat hasil tiap tahap disimpan
FOLDER_HASIL = Path(__file__).resolve().parent.parent / "csv"

# Baca hasil tahap sebelumnya
df = pd.read_csv(FOLDER_HASIL / "04_tanpa_duplikat.csv", encoding="utf-8-sig")

# Cek nilai tidak wajar pada jumlah kematian dan tahun
print("Jumlah kematian negatif:", (df["Total Deaths"] < 0).sum())
print("Jumlah kematian bernilai 0:", (df["Total Deaths"] == 0).sum())
print("Rentang tahun:", df["Year"].min(), "-", df["Year"].max())

# Cek data yang dilaporkan berulang di beberapa laporan
kunci = ["Cause", "Type", "Year"]
print("Baris dengan kombinasi kembar:", df.duplicated(kunci, keep=False).sum())
print("Kombinasi unik:", df.groupby(kunci).ngroups)

# Ambil tahun laporan dari kolom "Source", lalu pertahankan laporan terbaru
df["Tahun Laporan"] = df["Source"].str.extract(r"(\d{4})", expand=False).astype(float)
df = (
    df.sort_values("Tahun Laporan", kind="stable")
    .drop_duplicates(subset=kunci, keep="last")
    .sort_values(["Type", "Cause", "Year"])
    .drop(columns="Tahun Laporan")
    .reset_index(drop=True)
)

# Statistik data bersih
print("Jumlah baris akhir:", df.shape[0])
print(df.describe())

# Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
df.to_csv(FOLDER_HASIL / "05_unik_per_penyebab_jenis_tahun.csv", index=False, encoding="utf-8-sig")
print("[Tersimpan] 05_unik_per_penyebab_jenis_tahun.csv")
