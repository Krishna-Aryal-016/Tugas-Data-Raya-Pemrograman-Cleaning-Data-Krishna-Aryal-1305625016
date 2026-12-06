# analisis.py
# Analisis data Penyebab Kematian di Indonesia yang Dilaporkan (2000-2022)
#
# Tujuan (yang mau ditampilkan di dashboard):
#   1. Kartu angka: total kematian tercatat, jumlah penyebab, dll.
#   2. Grafik batang: perbandingan per kategori dan Top 10 penyebab
#   3. Grafik tren: total kematian per tahun + pertumbuhannya
#   4. Peta panas: kategori x tahun
#   5. Donat: porsi tiap kategori

import pandas as pd
from pathlib import Path

# folder untuk menyimpan semua hasil (.csv)
folder_hasil = Path("hasil_analisis")
folder_hasil.mkdir(exist_ok=True)


# ============================================================
# 1. Persiapan data
# ============================================================
df = pd.read_csv(
    Path("data") / "Penyebab_Kematian_di_Indonesia_yang_Dilaporkan_-_Raw.csv",
    sep=",",
    encoding="utf-8-sig",
)

print("Ukuran data awal:", df.shape)

# nama kolom dibuat lebih ringkas dan konsisten
df = df.rename(columns={
    "Cause": "penyebab",
    "Type": "kategori",
    "Year": "tahun_data",
    "Data Redundancy": "jumlah_laporan",
    "Total Deaths": "total_kematian",
    "Source": "sumber",
    "Page at Source": "halaman",
    "Source URL": "url_sumber",
})

# rapikan spasi di kolom teks
for kolom in ["penyebab", "kategori", "sumber"]:
    df[kolom] = df[kolom].str.strip()

# Data mentah ini isinya laporan dari banyak edisi Profil Kesehatan.
# Penyebab + tahun yang sama sering muncul berkali-kali (kolom
# jumlah_laporan menunjukkan berapa kali). Kalau langsung dijumlah,
# angkanya jadi berlipat. Jadi untuk tiap penyebab + tahun, ambil
# laporan dari edisi sumber yang paling baru.
df["tahun_sumber"] = df["sumber"].str.extract(r"(\d{4})").astype(float)
df = df.sort_values("tahun_sumber")
df = df.drop_duplicates(subset=["penyebab", "kategori", "tahun_data"], keep="last")
df = df.sort_values(["tahun_data", "penyebab"]).reset_index(drop=True)

print("Ukuran data setelah duplikat dibuang:", df.shape)
print(df.dtypes)


# ============================================================
# 2. Pemetaan kolom
# ============================================================
peta_kolom = pd.DataFrame({
    "kolom": [
        "tahun_data", "total_kematian", "jumlah_laporan", "kategori",
        "penyebab", "sumber", "halaman", "url_sumber",
    ],
    "peran": [
        "Waktu", "Angka", "Angka", "Kategori",
        "Identitas", "Keterangan", "Keterangan", "Keterangan",
    ],
    "dipakai_untuk": [
        "tren dan pertumbuhan per tahun",
        "dijumlah dan dirata-rata (ukuran utama)",
        "hanya untuk cek duplikat, tidak dianalisis",
        "pengelompokan (3 kategori)",
        "menghitung jumlah penyebab unik dan peringkat",
        "asal data, tidak dianalisis",
        "asal data, tidak dianalisis",
        "asal data, tidak dianalisis",
    ],
})
peta_kolom.to_csv(folder_hasil / "01_pemetaan_kolom.csv", index=False)

kolom_tanggal = "tanggal"
kolom_nilai = "total_kematian"
kolom_kategori = "kategori"
kolom_id = "penyebab"


# ============================================================
# 3. Kolom turunan dari waktu
# ============================================================
# Data ini hanya punya tahun (tidak ada bulan/tanggal), jadi kolom
# tanggal dibuat dari tahun saja (1 Januari tiap tahun).
df[kolom_tanggal] = pd.to_datetime(df["tahun_data"], format="%Y")

tgl = df[kolom_tanggal]
df["tahun"] = tgl.dt.year
df["dekade"] = (df["tahun"] // 10 * 10).astype(str) + "-an"

# periode 5 tahunan: 2000-2004, 2005-2009, dst.
# (periode terakhir dipotong sampai tahun terakhir yang ada di data)
awal = df["tahun"] // 5 * 5
akhir = (awal + 4).clip(upper=df["tahun"].max())
df["periode_5_tahun"] = awal.astype(str) + "-" + akhir.astype(str)

df_bersih = df[[
    "penyebab", "kategori", "tanggal", "tahun", "dekade",
    "periode_5_tahun", "total_kematian", "sumber",
]]
df_bersih.to_csv(folder_hasil / "02_data_bersih.csv", index=False)


# ============================================================
# 4. Perhitungan KPI
# ============================================================
total_kematian = df[kolom_nilai].sum()
jumlah_penyebab = df[kolom_id].nunique()
jumlah_catatan = len(df)
rata_rata = total_kematian / jumlah_catatan

# penyebab dengan total terbesar, dan porsinya terhadap seluruh kematian
total_per_penyebab = df.groupby(kolom_id)[kolom_nilai].sum()
penyebab_teratas = total_per_penyebab.idxmax()
porsi_teratas = total_per_penyebab.max() / total_kematian

kpi = pd.DataFrame({
    "kpi": [
        "Total kematian tercatat",
        "Jumlah penyebab unik",
        "Jumlah catatan (penyebab-tahun)",
        "Rata-rata kematian per catatan",
        "Penyebab dengan total terbesar",
        "Porsi penyebab terbesar",
    ],
    "nilai": [
        total_kematian,
        jumlah_penyebab,
        jumlah_catatan,
        round(rata_rata, 1),
        penyebab_teratas,
        round(porsi_teratas, 4),
    ],
})
kpi.to_csv(folder_hasil / "03_kpi.csv", index=False)

print(f"Total      : {total_kematian:,.0f}")
print(f"Penyebab   : {jumlah_penyebab:,}")
print(f"Catatan    : {jumlah_catatan:,}")
print(f"Rata2      : {rata_rata:,.1f}")
print(f"Terbesar   : {penyebab_teratas} ({porsi_teratas:.1%})")


# ============================================================
# 5. Pengelompokan (groupby dan agg)
# ============================================================
# per kategori: total, banyak catatan, rata-rata, lalu porsinya
per_kategori = (
    df.groupby(kolom_kategori)
    .agg(
        total=(kolom_nilai, "sum"),
        banyak=(kolom_id, "count"),
        rata2=(kolom_nilai, "mean"),
    )
    .sort_values("total", ascending=False)
)
per_kategori["rata2"] = per_kategori["rata2"].round(1)
per_kategori["porsi"] = (per_kategori["total"] / per_kategori["total"].sum()).round(4)
per_kategori.to_csv(folder_hasil / "04_ringkasan_per_kategori.csv")

# per penyebab: total, banyak tahun tercatat, rata-rata
per_penyebab = (
    df.groupby(kolom_id)
    .agg(
        total=(kolom_nilai, "sum"),
        banyak=(kolom_id, "count"),
        rata2=(kolom_nilai, "mean"),
    )
    .sort_values("total", ascending=False)
)
per_penyebab["rata2"] = per_penyebab["rata2"].round(1)
per_penyebab["porsi"] = (per_penyebab["total"] / per_penyebab["total"].sum()).round(4)
per_penyebab.to_csv(folder_hasil / "05_ringkasan_per_penyebab.csv")

print(per_kategori)


# ============================================================
# 6. Tren dan peringkat
# ============================================================
# Catatan: data hanya sampai level tahun, jadi tabel tren dibuat per
# tahun (bukan per bulan).
per_tahun = df.groupby("tahun", as_index=False).agg(
    total=(kolom_nilai, "sum"),
    jumlah_penyebab=(kolom_id, "nunique"),
)
per_tahun["pertumbuhan"] = per_tahun["total"].pct_change()
per_tahun["pertumbuhan_persen"] = (per_tahun["pertumbuhan"] * 100).round(1)
per_tahun = per_tahun.drop(columns="pertumbuhan")
per_tahun.to_csv(folder_hasil / "06_tren_per_tahun.csv", index=False)

# tren per periode 5 tahunan
per_periode = df.groupby("periode_5_tahun", as_index=False)[kolom_nilai].sum()
per_periode["pertumbuhan_persen"] = (per_periode[kolom_nilai].pct_change() * 100).round(1)
per_periode.to_csv(folder_hasil / "07_tren_per_periode.csv", index=False)

# tabel silang kategori x tahun (untuk peta panas)
tabel_silang = df.pivot_table(
    index=kolom_kategori,
    columns="tahun",
    values=kolom_nilai,
    aggfunc="sum",
    fill_value=0,
)
tabel_silang.to_csv(folder_hasil / "08_tabel_silang_kategori_tahun.csv")

# periode tertinggi
baris_tertinggi = per_tahun["total"].idxmax()
tahun_tertinggi = per_tahun.loc[[baris_tertinggi]]
print("Tahun tertinggi:", tahun_tertinggi["tahun"].iloc[0],
      f"({tahun_tertinggi['total'].iloc[0]:,.0f})")

tahun_tertinggi.to_csv(folder_hasil / "09_tahun_tertinggi.csv", index=False)

# 10 penyebab dengan total tertinggi
top10 = per_penyebab.head(10)
top10.to_csv(folder_hasil / "10_top10_penyebab.csv")

# penyebab tertinggi di setiap tahun
per_tahun_penyebab = df.groupby(["tahun", kolom_id], as_index=False)[kolom_nilai].sum()
idx_teratas = per_tahun_penyebab.groupby("tahun")[kolom_nilai].idxmax()
teratas_per_tahun = per_tahun_penyebab.loc[idx_teratas].reset_index(drop=True)
teratas_per_tahun.to_csv(folder_hasil / "11_penyebab_tertinggi_per_tahun.csv", index=False)

# porsi tiap kategori berdasarkan banyak catatan (untuk grafik donat)
porsi_catatan = df[kolom_kategori].value_counts(normalize=True).round(4)
porsi_catatan.to_csv(folder_hasil / "12_porsi_kategori_catatan.csv")

print("Selesai. Semua tabel tersimpan di folder:", folder_hasil)
