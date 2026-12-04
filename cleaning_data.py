from pathlib import Path

import pandas as pd

# Tampilkan semua kolom dan bungkus baris yang terlalu lebar
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 40)
pd.set_option("display.width", 120)

# Folder tempat program ini berada (file CSV dicari di folder yang sama)
FOLDER_KERJA = Path(__file__).resolve().parent



def simpan_tahap(data, nama_file):
    """Simpan DataFrame ke .csv (index=False agar index tidak jadi kolom baru)."""
    lokasi = FOLDER_HASIL / nama_file
    data.to_csv(lokasi, index=False, encoding="utf-8-sig")
    print(f"[Tersimpan] {lokasi}")


# Membaca data (pemisah koma, utf-8-sig untuk membuang BOM)
NAMA_CSV = "Penyebab Kematian di Indonesia yang Dilaporkan - Raw.csv"
# Cari CSV di folder program, folder di atasnya, lalu folder tempat terminal dibuka
# (nama versi spasi dicoba dulu, lalu versi underscore)
file_csv = None
for folder in [FOLDER_KERJA, FOLDER_KERJA.parent, Path.cwd()]:
    for nama in [NAMA_CSV, NAMA_CSV.replace(" ", "_")]:
        if (folder / nama).exists():
            file_csv = folder / nama
            break
    if file_csv is not None:
        break
if file_csv is None:
    raise FileNotFoundError(f"File CSV '{NAMA_CSV}' tidak ditemukan di {FOLDER_KERJA}")
# Hasil tiap tahap disimpan di sebelah file CSV
FOLDER_HASIL = file_csv.parent / "hasil_tahap"
FOLDER_HASIL.mkdir(exist_ok=True)
df = pd.read_csv(file_csv, encoding="utf-8-sig")

# TAHAP 1: DATA MENTAH
simpan_tahap(df, "01_data_mentah.csv")

# BAGIAN A: MEMERIKSA DATA MENTAH

# 1. Menampilkan 5 data pertama
print("===== 5 DATA PERTAMA =====")
print(df.head())

# 2. Menampilkan 5 data terakhir
print("\n===== 5 DATA TERAKHIR =====")
print(df.tail())

# 3. Informasi data
print("\n===== INFORMASI DATA =====")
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

# 12. Jumlah data per kategori (sebelum standarisasi)
print("\n===== JUMLAH DATA PER KATEGORI (SEBELUM STANDARISASI) =====")
print(df["Type"].value_counts())

# 13. Jumlah jenis penyebab (sebelum standarisasi)
print("\n===== JUMLAH JENIS PENYEBAB (SEBELUM STANDARISASI) =====")
print("Jumlah nama penyebab unik:", df["Cause"].nunique())

# BAGIAN B: PEMBERSIHAN DATA

# 14. STANDARISASI DATA - Hapus spasi berlebih dengan str.strip()
kolom_teks = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
for kolom in kolom_teks:
    df[kolom] = df[kolom].str.strip()
    # Spasi ganda di tengah teks juga dirapikan jadi satu spasi
    df[kolom] = df[kolom].str.replace(r"\s+", " ", regex=True)

# TAHAP 2: SETELAH MENGHAPUS SPASI BERLEBIH
simpan_tahap(df, "02_setelah_hapus_spasi.csv")

# 15. STANDARISASI DATA - Samakan format huruf dengan str.title()
# Kolom Source URL dikecualikan: kalau diubah ke huruf judul, alamat tautan jadi rusak (Https://...)
kolom_judul = [k for k in kolom_teks if k != "Source URL"]
for kolom in kolom_judul:
    df[kolom] = df[kolom].str.title()

print("\n===== SETELAH STANDARISASI HURUF =====")
print("Jumlah kategori jenis (kolom Type) unik:", df["Type"].nunique())
print(df["Type"].value_counts())
print("Jumlah nama penyebab unik:", df["Cause"].nunique())

# TAHAP 3: SETELAH STANDARISASI HURUF
simpan_tahap(df, "03_setelah_huruf_judul.csv")

# 16. Menghapus data duplikat (dicek setelah standarisasi supaya duplikat tersembunyi ikut terdeteksi)
print("\n===== SETELAH MENGHAPUS DUPLIKAT =====")
df = df.drop_duplicates()
print("Jumlah baris sekarang:", df.shape[0])
print("Duplikat tersisa:", df.duplicated().sum())

# TAHAP 4: SETELAH MENGHAPUS DUPLIKAT
simpan_tahap(df, "04_tanpa_duplikat.csv")

# 17. Mengecek nilai tidak wajar pada jumlah kematian (kolom Total Deaths)
print("\n===== CEK NILAI TIDAK WAJAR =====")
print("Jumlah kematian negatif:", (df["Total Deaths"] < 0).sum())
print("Jumlah kematian bernilai 0:", (df["Total Deaths"] == 0).sum())
print("Rentang tahun:", df["Year"].min(), "-", df["Year"].max())

# 18. Mengecek data yang dilaporkan berulang antar laporan
print("\n===== DATA BERULANG ANTAR LAPORAN =====")
kunci = ["Cause", "Type", "Year"]
print("Baris dengan kombinasi Penyebab-Jenis-Tahun kembar:", df.duplicated(kunci, keep=False).sum())
print("Kombinasi Penyebab-Jenis-Tahun unik:", df.groupby(kunci).ngroups)

# 19. Menyisakan satu baris per kombinasi Penyebab-Jenis-Tahun (Cause-Type-Year) dari laporan terbaru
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

# TAHAP 5: SATU BARIS PER PENYEBAB-JENIS-TAHUN (LAPORAN TERBARU)
simpan_tahap(df_unik, "05_unik_per_penyebab_jenis_tahun.csv")

# 20. Statistik deskriptif data bersih
print("\n===== STATISTIK DATA BERSIH =====")
print(df_unik.describe())

# 21. Menyimpan hasil akhir
simpan_tahap(df.drop(columns="Tahun Laporan"), "data_bersih.csv")
simpan_tahap(df_unik, "data_unik_per_cause_year.csv")