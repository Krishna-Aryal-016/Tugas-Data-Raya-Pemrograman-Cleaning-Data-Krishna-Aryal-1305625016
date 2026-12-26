# TAHAP 1: membaca dan memeriksa data mentah (belum ada yang diubah)
from pathlib import Path

import pandas as pd

# Tampilkan semua kolom dan bungkus baris yang terlalu lebar
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 40)
pd.set_option("display.width", 120)

# Folder utama (satu tingkat di atas folder python)
FOLDER_UTAMA = Path(__file__).resolve().parent.parent
FILE_MENTAH = FOLDER_UTAMA / "csv" / "Penyebab Kematian di Indonesia yang Dilaporkan - Raw.csv"
FOLDER_HASIL = FOLDER_UTAMA / "csv"
FOLDER_HASIL.mkdir(exist_ok=True)

# Baca data (utf-8-sig untuk membuang BOM)
df = pd.read_csv(FILE_MENTAH, encoding="utf-8-sig")

# 5 data pertama dan terakhir
print("===== 5 DATA PERTAMA =====")
print(df.head())
print("\n===== 5 DATA TERAKHIR =====")
print(df.tail())

# Informasi umum: tipe data, ukuran, dan nama kolom
print("\n===== INFORMASI DATA =====")
df.info()
print("\nJumlah baris:", df.shape[0])
print("Jumlah kolom:", df.shape[1])
print("Nama kolom:", df.columns.tolist())

# Data kosong
print("\n===== DATA KOSONG =====")
print(df.isnull().sum())
print("Total data kosong:", df.isnull().sum().sum())
print(df[df.isnull().any(axis=1)])

# Data duplikat
print("\n===== DATA DUPLIKAT =====")
print("Jumlah duplikat:", df.duplicated().sum())
print(df[df.duplicated(keep=False)])

# Statistik deskriptif dan tipe data
print("\n===== STATISTIK DESKRIPTIF =====")
print(df.describe(include="all"))
print("\n===== TIPE DATA =====")
print(df.dtypes)

# Kondisi kategori dan penyebab sebelum distandarisasi
print("\n===== SEBELUM STANDARISASI =====")
print(df["Type"].value_counts())
print("Jumlah nama penyebab unik:", df["Cause"].nunique())

# Simpan hasil tahap 1 (index=False agar index tidak jadi kolom baru)
df.to_csv(FOLDER_HASIL / "01_data_mentah.csv", index=False, encoding="utf-8-sig")
print("\n[Tersimpan] 01_data_mentah.csv")
