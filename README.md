# Dashboard Penyebab Kematian di Indonesia (Streamlit)

Project mata kuliah **Data Raya dan Pemrograman** memberikan penugasan untuk menampilkan dataset. Teruntuk dataset saya, yakni [data penyebab kematian di Indonesia yang dilaporkan (2000–2022)], data tersebut sudah dibersihkan dan dianalisis ke dalam dashboard interaktif menggunakan Streamlit. Oleh sebab itu, saya:

**Nama:** Krishna Aryal  
**NIM:** 1305625016  
**Kelas:** Matematika 2025 C

Akan menjelaskan sistematika tugas DRP pasca UTS hingga setelah UAS ini, sebagaimana berikut:

## Cara menjalankan

```bash
# 1. pasang library (sekali saja)
pip install -r requirements.txt

# 2. jalankan dashboard -> terbuka di http://localhost:8501
streamlit run app_penyebab_kematian.py
```

## Alur data

1. Data mentah: `Penyebab Kematian di Indonesia yang Dilaporkan - Raw.csv`
2. Pemeriksaan data: `cek_data.py` (`cek_data2.py` isinya setara)
3. Pembersihan data (revisi): `01_periksa_data.py` -> `02_hapus_spasi.py` -> `03_standarisasi_teks.py` -> `04_hapus_duplikat.py` -> `05_data_unik.py`
4. Analisis: `analisis.py` -> folder `hasil_analisis/`
5. Dashboard: `app_penyebab_kematian.py` membaca folder `hasil_analisis/`

> `cleaning_data.py` adalah versi lama. Versi yang dipakai ada di `CATATAN/Revisi Data Cleaning/`.

## Struktur folder

```
.
├── .streamlit/config.toml           tema dashboard
├── CATATAN/
│   ├── Revisi Data Cleaning/
│   │   ├── python/                  kode pembersihan per tahap
│   │   └── CSV/                     data mentah dan hasil tiap tahap
│   └── Laporan_Studi_Kasus_...docx  laporan studi kasus
├── hasil_analisis/                  hasil analisis.py, dipakai dashboard
├── analisis.py                      analisis data
├── app_penyebab_kematian.py         dashboard Streamlit
├── cek_data.py, cek_data2.py        pemeriksaan data
├── cleaning_data.py                 versi lama pembersihan data
├── requirements.txt                 daftar library
└── README.md                        panduan proyek
```
Terimakasih
