from pathlib import Path

import pandas as pd

# Tampilkan semua kolom dan bungkus baris yang terlalu lebar
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 40)
pd.set_option("display.width", 120)

# Membaca dataset (pemisah koma, utf-8-sig untuk membuang BOM)
df = pd.read_csv("Penyebab Kematian di Indonesia yang Dilaporkan - Raw.csv", encoding="utf-8-sig")

# BAGIAN A: MEMERIKSA DATA MENTAH 

# 1. Menampilkan 5 data pertama
print("===== 5 DATA PERTAMA =====")
print(df.head())

# 2. Menampilkan 5 data terakhir
print("\n===== 5 DATA TERAKHIR =====")
print(df.tail())

# 3. Informasi dataset
print("\n===== INFORMASI DATASET =====")
df.info()

# 4. Jumlah baris dan kolom
print("\n===== UKURAN DATA =====")
print("Jumlah baris:", df.shape[0])
print("Jumlah kolom:", df.shape[1])

# 5. Nama kolom
print("\n===== NAMA KOLOM =====")
print(df.columns.tolist())

# 6. Mengecek data kosong
print("\n===== DATA KOSONG =====")
print(df.isnull().sum())

# 7. Mengecek jumlah seluruh data kosong
print("\nTotal data kosong:", df.isnull().sum().sum())

# 8. Melihat baris yang memiliki data kosong
print("\n===== BARIS DENGAN DATA KOSONG =====")
print(df[df.isnull().any(axis=1)])

# 9. Mengecek data duplikat
print("\n===== DATA DUPLIKAT =====")
print("Jumlah duplikat:", df.duplicated().sum())
print(df[df.duplicated(keep=False)])

# 10. Statistik deskriptif
print("\n===== STATISTIK DESKRIPTIF =====")
print(df.describe(include="all"))

# 11. Mengecek tipe data setiap kolom
print("\n===== TIPE DATA =====")
print(df.dtypes)

# 12. Jumlah data per kategori
print("\n===== JUMLAH DATA PER KATEGORI =====")
print(df["Type"].value_counts())

# 13. Jumlah jenis penyebab
print("\n===== JUMLAH JENIS PENYEBAB =====")
print("Jumlah nama penyebab unik:", df["Cause"].nunique())

#  BAGIAN B: PEMBERSIHAN DATA 

# 14. Menghapus spasi berlebih di semua kolom teks
kolom_teks = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
for kolom in kolom_teks:
    df[kolom] = df[kolom].str.strip()

# 15. Menghapus data duplikat
print("\n===== SETELAH MENGHAPUS DUPLIKAT =====")
df = df.drop_duplicates()
print("Jumlah baris sekarang:", df.shape[0])
print("Duplikat tersisa:", df.duplicated().sum())

# 16. Mengecek nilai tidak wajar pada Total Deaths
print("\n===== CEK NILAI TIDAK WAJAR =====")
print("Total Deaths negatif:", (df["Total Deaths"] < 0).sum())
print("Total Deaths bernilai 0:", (df["Total Deaths"] == 0).sum())
print("Rentang tahun:", df["Year"].min(), "-", df["Year"].max())

# 17. Mengecek data yang dilaporkan berulang antar laporan
print("\n===== DATA BERULANG ANTAR LAPORAN =====")
kunci = ["Cause", "Type", "Year"]
print("Baris dengan Cause-Type-Year kembar:", df.duplicated(kunci, keep=False).sum())
print("Kombinasi Cause-Type-Year unik:", df.groupby(kunci).ngroups)

# 18. Menyisakan satu baris per Cause-Type-Year dari laporan terbaru
df["Tahun Laporan"] = df["Source"].str.extract(r"(\d{4})", expand=False).astype(float)
df_unik = (
    df.sort_values("Tahun Laporan", kind="stable")
    .drop_duplicates(subset=kunci, keep="last")
    .sort_values(["Type", "Cause", "Year"])
    .drop(columns="Tahun Laporan")
    .reset_index(drop=True)
)
print("\n===== SETELAH MENYISAKAN LAPORAN TERBARU =====")
print("Jumlah baris:", df_unik.shape[0])
print(df_unik.head())

# 19. Statistik deskriptif data bersih
print("\n===== STATISTIK DATA BERSIH =====")
print(df_unik.describe())

# 20. Menyimpan hasil
df.drop(columns="Tahun Laporan").to_csv(
    "data_bersih.csv", index=False, encoding="utf-8-sig"
)
df_unik.to_csv(
    "data_unik_per_cause_year.csv", index=False, encoding="utf-8-sig"
)