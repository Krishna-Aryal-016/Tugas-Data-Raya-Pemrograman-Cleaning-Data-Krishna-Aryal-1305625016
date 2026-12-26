# ==========================================================
# DASHBOARD PENYEBAB KEMATIAN DI INDONESIA
# cara menjalankan (dari folder project):
#     streamlit run app.py
# ==========================================================

# ---------- 1. IMPORT LIBRARY ----------
from pathlib import Path

import pandas as pd
import streamlit as st


# ---------- 2. LOKASI FILE HASIL ANALISIS ----------
# folder dan nama file CSV yang dipakai dashboard
ANALYSIS_DIR = Path(__file__).resolve().parent / "hasil_analisis"
CSV_FILES = {
    "pemetaan": "01_pemetaan_kolom.csv",
    "data_bersih": "02_data_bersih.csv",
    "kpi": "03_kpi.csv",
    "kategori": "04_ringkasan_per_kategori.csv",
    "penyebab": "05_ringkasan_per_penyebab.csv",
    "tren_tahun": "06_tren_per_tahun.csv",
    "tren_periode": "07_tren_per_periode.csv",
    "silang_kategori_tahun": "08_tabel_silang_kategori_tahun.csv",
    "tahun_tertinggi": "09_tahun_tertinggi.csv",
    "top10_penyebab": "10_top10_penyebab.csv",
    "penyebab_per_tahun": "11_penyebab_tertinggi_per_tahun.csv",
    "porsi_catatan": "12_porsi_kategori_catatan.csv",
}


# ---------- 3. FUNGSI BANTU ----------
@st.cache_data
def load_analysis_files() -> dict[str, pd.DataFrame]:
    """Membaca semua file CSV, disimpan di cache agar tidak dibaca ulang."""
    return {
        key: pd.read_csv(ANALYSIS_DIR / filename)
        for key, filename in CSV_FILES.items()
    }


def format_number(value: object, decimals: int = 0) -> str:
    """Format angka: titik untuk ribuan dan koma untuk desimal."""
    number = float(value)
    formatted = f"{number:,.{decimals}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def format_share(value: object) -> str:
    """Mengubah nilai proporsi menjadi persen."""
    return f"{format_number(float(value) * 100, 2)}%"


def show_percentage_table(data: pd.DataFrame, column: str) -> pd.DataFrame:
    """Menyalin tabel lalu memformat kolom proporsi, data asli tidak berubah."""
    displayed = data.copy()
    displayed[column] = displayed[column].map(format_share)
    return displayed


# ---------- 4. PENGATURAN HALAMAN ----------
st.set_page_config(
    page_title="Penyebab Kematian di Indonesia",
    page_icon="📊",
    layout="wide",
)


# ---------- 5. JUDUL ----------
st.title("Analisis Penyebab Kematian di Indonesia")
st.caption(
    "Ringkasan berdasarkan hasil analisis data yang dilaporkan. "
    "Angka menunjukkan catatan kematian, bukan estimasi risiko individu."
)


# ---------- 6. MEMBACA DATA ----------
# tampilkan pesan jika file tidak bisa dibaca
try:
    analysis = load_analysis_files()
except FileNotFoundError as error:
    st.error(
        f"Berkas analisis tidak ditemukan: `{error.filename}`. "
        "Pastikan folder `hasil_analisis` dan seluruh CSV tersedia di samping app.py."
    )
    st.stop()
except (pd.errors.ParserError, UnicodeDecodeError) as error:
    st.error(f"Berkas analisis tidak dapat dibaca: {error}")
    st.stop()

# data KPI, kategori, dan tren tahunan
kpi = dict(zip(analysis["kpi"]["kpi"], analysis["kpi"]["nilai"]))
category_summary = analysis["kategori"]
yearly_trend = analysis["tren_tahun"].sort_values("tahun")


# ---------- 7. KARTU KPI ----------
st.subheader("Ringkasan utama")
metric_columns = st.columns(4)
metric_columns[0].metric(
    "Total kematian tercatat",
    format_number(kpi["Total kematian tercatat"]),
)
metric_columns[1].metric(
    "Penyebab unik",
    format_number(kpi["Jumlah penyebab unik"]),
)
metric_columns[2].metric(
    "Catatan penyebab-tahun",
    format_number(kpi["Jumlah catatan (penyebab-tahun)"]),
)
metric_columns[3].metric(
    "Porsi penyebab terbesar",
    format_share(kpi["Porsi penyebab terbesar"]),
    help=f"Penyebab terbesar: {kpi['Penyebab dengan total terbesar']}",
)


# ---------- 8. TAB HALAMAN ----------
tab_ringkasan, tab_tren, tab_kategori, tab_penyebab, tab_data = st.tabs(
    ["Ringkasan", "Tren", "Kategori", "Penyebab", "Data & metodologi"]
)


# ===== TAB 1: RINGKASAN =====
with tab_ringkasan:
    left, right = st.columns(2)

    # grafik: total kematian per tahun
    with left:
        st.markdown("#### Total kematian per tahun")
        st.line_chart(
            yearly_trend.set_index("tahun")[["total"]],
            y_label="Kematian tercatat",
        )

    # grafik: komposisi kategori
    with right:
        st.markdown("#### Komposisi kategori")
        st.bar_chart(
            category_summary.set_index("kategori")[["total"]],
            horizontal=True,
            x_label="Kematian tercatat",
        )

    # tabel: 10 penyebab teratas
    st.markdown("#### 10 penyebab dengan total kematian terbesar")
    top10 = analysis["top10_penyebab"].copy()
    top10["porsi"] = top10["porsi"].map(format_share)
    st.dataframe(top10, hide_index=True, use_container_width=True)


# ===== TAB 2: TREN =====
with tab_tren:
    # grafik dan tabel tren tahunan
    st.markdown("#### Tren tahunan")
    st.line_chart(
        yearly_trend.set_index("tahun")[["total"]],
        y_label="Kematian tercatat",
    )
    trend_display = yearly_trend.copy()
    trend_display["total"] = trend_display["total"].map(format_number)
    trend_display["pertumbuhan_persen"] = trend_display[
        "pertumbuhan_persen"
    ].map(lambda value: "—" if pd.isna(value) else f"{format_number(value, 1)}%")
    st.dataframe(trend_display, hide_index=True, use_container_width=True)

    # grafik dan tabel tren per lima tahun
    st.markdown("#### Tren per periode lima tahun")
    period_trend = analysis["tren_periode"].copy()
    st.bar_chart(
        period_trend.set_index("periode_5_tahun")[["total_kematian"]],
        x_label="Periode",
        y_label="Kematian tercatat",
    )
    period_trend["total_kematian"] = period_trend["total_kematian"].map(
        format_number
    )
    period_trend["pertumbuhan_persen"] = period_trend[
        "pertumbuhan_persen"
    ].map(lambda value: "—" if pd.isna(value) else f"{format_number(value, 1)}%")
    st.dataframe(period_trend, hide_index=True, use_container_width=True)

    # tabel: tahun dengan total tertinggi
    st.markdown("#### Tahun dengan total tertinggi")
    st.dataframe(
        analysis["tahun_tertinggi"], hide_index=True, use_container_width=True
    )


# ===== TAB 3: KATEGORI =====
with tab_kategori:
    # tabel: ringkasan per kategori
    st.markdown("#### Ringkasan per kategori")
    category_display = category_summary.copy()
    category_display["total"] = category_display["total"].map(format_number)
    category_display["rata2"] = category_display["rata2"].map(
        lambda value: format_number(value, 1)
    )
    category_display["porsi"] = category_display["porsi"].map(format_share)
    st.dataframe(category_display, hide_index=True, use_container_width=True)

    # tabel silang: kategori x tahun
    st.markdown("#### Kategori per tahun")
    category_by_year = analysis["silang_kategori_tahun"].set_index("kategori")
    st.line_chart(
        category_by_year.transpose(),
        y_label="Kematian tercatat",
    )
    st.dataframe(
        analysis["silang_kategori_tahun"],
        hide_index=True,
        use_container_width=True,
    )

    # grafik: porsi kategori berdasarkan jumlah catatan
    st.markdown("#### Porsi kategori pada catatan")
    st.caption(
        "Berkas ini menyajikan porsi berdasarkan jumlah catatan, "
        "berbeda dari porsi total kematian pada ringkasan kategori."
    )
    notes_share = show_percentage_table(analysis["porsi_catatan"], "proportion")
    st.bar_chart(
        analysis["porsi_catatan"].set_index("kategori")[["proportion"]],
        horizontal=True,
        x_label="Porsi catatan",
    )
    st.dataframe(notes_share, hide_index=True, use_container_width=True)


# ===== TAB 4: PENYEBAB =====
with tab_penyebab:
    # tabel: peringkat semua penyebab
    st.markdown("#### Peringkat penyebab")
    cause_summary = analysis["penyebab"].copy()
    cause_summary["total"] = cause_summary["total"].map(format_number)
    cause_summary["rata2"] = cause_summary["rata2"].map(
        lambda value: format_number(value, 1)
    )
    cause_summary["porsi"] = cause_summary["porsi"].map(format_share)
    st.dataframe(
        cause_summary,
        hide_index=True,
        use_container_width=True,
        height=520,
    )

    # tabel: penyebab tertinggi tiap tahun
    st.markdown("#### Penyebab tertinggi pada tiap tahun")
    yearly_causes = analysis["penyebab_per_tahun"].copy()
    yearly_causes["total_kematian"] = yearly_causes["total_kematian"].map(
        format_number
    )
    st.dataframe(yearly_causes, hide_index=True, use_container_width=True)


# ===== TAB 5: DATA & METODOLOGI =====
with tab_data:
    st.markdown("#### Data bersih")
    clean_data = analysis["data_bersih"]

    # filter rentang tahun
    year_min = int(clean_data["tahun"].min())
    year_max = int(clean_data["tahun"].max())
    year_range = st.slider(
        "Rentang tahun",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max),
    )

    # filter kategori
    categories = sorted(clean_data["kategori"].dropna().unique().tolist())
    selected_categories = st.multiselect(
        "Kategori",
        categories,
        default=categories,
    )

    # menerapkan filter
    filtered_data = clean_data[
        clean_data["tahun"].between(year_range[0], year_range[1])
        & clean_data["kategori"].isin(selected_categories)
    ]
    st.caption(f"{len(filtered_data):,} catatan ditampilkan.")
    st.dataframe(
        filtered_data,
        hide_index=True,
        use_container_width=True,
        height=520,
    )

    # tabel: pemetaan kolom
    st.markdown("#### Pemetaan kolom")
    st.dataframe(
        analysis["pemetaan"],
        hide_index=True,
        use_container_width=True,
    )

    # filter hanya berlaku untuk tabel data bersih
    st.caption(
        "Ringkasan dan tren pada tab lain menggunakan hasil agregasi dari berkas "
        "analisis; filter di atas hanya berlaku pada tabel data bersih."
    )
