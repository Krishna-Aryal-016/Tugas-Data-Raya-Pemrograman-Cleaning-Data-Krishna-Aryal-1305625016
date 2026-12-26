# TAHAP 2: menghapus spasi berlebih
from pathlib import Path

import pandas as pd

# Folder tempat hasil tiap tahap disimpan
FOLDER_HASIL = Path(__file__).resolve().parent.parent / "csv"

# Baca hasil tahap sebelumnya
df = pd.read_csv(FOLDER_HASIL / "01_data_mentah.csv", encoding="utf-8-sig")

# Ambil semua kolom teks (bukan angka)
kolom_teks = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]

for kolom in kolom_teks:
    # Hapus spasi di awal dan akhir teks
    df[kolom] = df[kolom].str.strip()
    # Spasi ganda di tengah teks dirapikan jadi satu spasi
    df[kolom] = df[kolom].str.replace(r"\s+", " ", regex=True)

# Simpan hasil tahap ini (index=False agar index tidak jadi kolom baru)
df.to_csv(FOLDER_HASIL / "02_setelah_hapus_spasi.csv", index=False, encoding="utf-8-sig")
print("[Tersimpan] 02_setelah_hapus_spasi.csv")
