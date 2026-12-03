"""Aplikasi Web Streamlit â€” Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy.

Nama : Dika Rizki Ananda
NIM  : 240306023

Antarmuka ini memanggil seluruh perhitungan logika fuzzy Mamdani langsung dari
`src/fuzzy_engine.py` tanpa menduplikasi rumus inferensi di lapisan UI.
"""

import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# Pastikan folder induk (`MODUL_3/` atau folder paket final) ada di sys.path
# agar impor `src.fuzzy_engine` berjalan di semua cara pemanggilan Streamlit.
APP_ROOT = Path(__file__).resolve().parent.parent
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from src.fuzzy_engine import (
    CENTROID_STEP,
    UNIVERSE_PERMINTAAN,
    UNIVERSE_PERSEDIAAN,
    UNIVERSE_PRODUKSI,
    aggregate_rule_outputs,
    defuzzify_centroid,
    evaluate_rules,
    fuzzify_permintaan,
    fuzzify_persediaan,
    fuzzify_produksi,
    validate_inputs,
)

# Palet warna antarmuka
PRIMARY = "#B45309"
ACCENT = "#0F766E"
TEXT = "#1F2937"
MUTED = "#6B7280"
SET_COLORS = {"sedikit": "#DC6B4A", "sedang": "#2563EB", "banyak": "#0F766E"}

CUSTOM_CSS = f"""
<style>
.block-container {{ max-width: 1180px; padding-top: 3.5rem; padding-bottom: 3rem; }}
.hero {{
    background: linear-gradient(135deg, #78350F 0%, {PRIMARY} 55%, #D97706 100%);
    border-radius: 18px; padding: 2rem 2.2rem; margin-bottom: 1.5rem;
    box-shadow: 0 10px 28px rgba(120, 53, 15, .22);
}}
.hero h1 {{ color: #FFF; font-size: 1.85rem; line-height: 1.3; margin: .6rem 0; padding: 0; }}
.hero p {{ color: #FEF3C7; margin: 0; font-size: .95rem; }}
.badge {{
    display: inline-block; background: rgba(255,255,255,.18); color: #FFF;
    border-radius: 999px; padding: .25rem .8rem; font-size: .75rem; font-weight: 600;
}}
.card {{
    background: #FFF; border: 1px solid #E5E7EB; border-radius: 14px;
    padding: 1.05rem 1.2rem; margin-bottom: .8rem; min-height: 112px;
    box-shadow: 0 2px 10px rgba(0,0,0,.05);
}}
.card .label {{ color: {MUTED}; font-size: .8rem; font-weight: 600; }}
.card .value {{ color: {TEXT}; font-size: 1.75rem; font-weight: 700; margin-top: .3rem; }}
.card.highlight {{ background: {ACCENT}; border-color: {ACCENT}; }}
.card.highlight .label, .card.highlight .value {{ color: #FFF; }}
div[data-testid="stForm"] {{
    border-radius: 16px; padding: 1.4rem; box-shadow: 0 4px 18px rgba(0,0,0,.06);
}}
div[data-testid="stFormSubmitButton"] button {{
    background: {PRIMARY}; border: none; color: #FFF; border-radius: 10px;
    padding: .65rem 1.2rem; font-weight: 600;
}}
div[data-testid="stFormSubmitButton"] button:hover {{ background: #92400E; color: #FFF; }}
.footer {{ text-align: center; color: {MUTED}; font-size: .8rem; margin-top: 2.5rem; }}
</style>
"""


def render_card(label: str, value: str, highlight: bool = False) -> None:
    """Menampilkan satu kartu ringkasan."""
    css_class = "card highlight" if highlight else "card"
    st.markdown(
        f'<div class="{css_class}"><div class="label">{label}</div>'
        f'<div class="value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def style_axes(ax: plt.Axes) -> None:
    """Menerapkan gaya grafik yang bersih dan seragam."""
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#D1D5DB")
    ax.tick_params(colors=MUTED, labelsize=8.5)
    ax.grid(True, axis="y", color="#E5E7EB", linewidth=0.8)
    ax.set_axisbelow(True)


def plot_membership_variable(
    title: str,
    xlabel: str,
    bounds: Tuple[float, float],
    fuzzify_fn: Callable[[float], Dict[str, float]],
    marker_value: Optional[float] = None,
    marker_label: str = "Nilai",
) -> plt.Figure:
    """Membuat grafik fungsi keanggotaan (sedikit, sedang, banyak)."""
    x_min, x_max = bounds
    xs = np.linspace(x_min, x_max, 300)

    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    for key, color in SET_COLORS.items():
        ys = [fuzzify_fn(float(val))[key] for val in xs]
        ax.plot(xs, ys, label=key.capitalize(), color=color, linewidth=2.4)
        ax.fill_between(xs, 0.0, ys, color=color, alpha=0.08)

    if marker_value is not None:
        ax.axvline(
            marker_value,
            color=TEXT,
            linestyle="--",
            linewidth=1.5,
            label=f"{marker_label} = {marker_value:g}",
        )

    ax.set_title(title, fontsize=12, fontweight="bold", color=TEXT, pad=10)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel("Derajat Keanggotaan (Î¼)", color=MUTED)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(-0.05, 1.08)
    style_axes(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8.5, frameon=False)
    fig.tight_layout()
    return fig


def plot_aggregated_output(
    z_points: List[float],
    aggregated_mf: List[float],
    centroid_value: float,
) -> plt.Figure:
    """Membuat grafik daerah agregasi (max) dan titik hasil defuzzifikasi centroid."""
    fig, ax = plt.subplots(figsize=(9.0, 3.8))
    ax.fill_between(
        z_points,
        0.0,
        aggregated_mf,
        color=PRIMARY,
        alpha=0.22,
        label="Daerah Agregasi (max)",
    )
    ax.plot(z_points, aggregated_mf, color=PRIMARY, linewidth=2.4)
    ax.axvline(
        centroid_value,
        color=ACCENT,
        linestyle="--",
        linewidth=2.2,
        label=f"Centroid (z*) = {centroid_value:.2f}",
    )

    z_min, z_max = UNIVERSE_PRODUKSI
    ax.set_title("Agregasi (Max) dan Defuzzifikasi Centroid", fontsize=12, fontweight="bold", color=TEXT, pad=10)
    ax.set_xlabel("Jumlah Produksi Roti (z)", color=MUTED)
    ax.set_ylabel("Derajat Keanggotaan (Î¼)", color=MUTED)
    ax.set_xlim(z_min, z_max)
    ax.set_ylim(-0.05, 1.08)
    style_axes(ax)
    ax.legend(loc="best", fontsize=9, frameon=False)
    fig.tight_layout()
    return fig


def build_fuzzification_table(mf_dict: Dict[str, float]) -> pd.DataFrame:
    """Mengubah hasil fuzzifikasi menjadi tabel yang mudah dibaca."""
    rows = [
        {"Himpunan Fuzzy": label.capitalize(), "Derajat Keanggotaan (Î¼)": round(val, 6)}
        for label, val in mf_dict.items()
    ]
    return pd.DataFrame(rows)


def build_rules_dataframe(rule_results: List[Dict[str, object]]) -> pd.DataFrame:
    """Mengubah hasil evaluasi 9 aturan menjadi DataFrame lengkap."""
    rows = []
    for item in rule_results:
        alpha = float(item["alpha"])
        req_label = str(item["permintaan"])
        inv_label = str(item["persediaan"])
        out_label = str(item["output"])
        rows.append(
            {
                "Aturan": f"R{int(item['rule_no'])}",
                "Kondisi IF-AND-THEN": (
                    f"IF Permintaan {req_label} AND Persediaan {inv_label} "
                    f"THEN Produksi {out_label}"
                ),
                "Î¼ Permintaan": round(float(item["mu_permintaan"]), 6),
                "Î¼ Persediaan": round(float(item["mu_persediaan"]), 6),
                "Î±-Predikat (min)": round(alpha, 6),
                "Status": "Aktif" if alpha > 0.0 else "Tidak Aktif",
            }
        )
    return pd.DataFrame(rows)


def render_membership_charts(
    permintaan_marker: Optional[float] = None,
    persediaan_marker: Optional[float] = None,
    produksi_marker: Optional[float] = None,
) -> None:
    """Menampilkan tiga grafik fungsi keanggotaan secara berdampingan."""
    charts = [
        ("Permintaan Roti (x)", "Permintaan", UNIVERSE_PERMINTAAN, fuzzify_permintaan, permintaan_marker),
        ("Persediaan Roti (y)", "Persediaan", UNIVERSE_PERSEDIAAN, fuzzify_persediaan, persediaan_marker),
        ("Jumlah Produksi Roti (z)", "Produksi", UNIVERSE_PRODUKSI, fuzzify_produksi, produksi_marker),
    ]
    for column, (title, label, bounds, fn, marker) in zip(st.columns(3), charts):
        with column, st.container(border=True):
            fig = plot_membership_variable(title, label, bounds, fn, marker, label)
            st.pyplot(fig)
            plt.close(fig)


def render_prediction_results(permintaan: float, persediaan: float) -> None:
    """Menjalankan alur inferensi dari fuzzy_engine dan menampilkan hasilnya."""
    valid_permintaan, valid_persediaan = validate_inputs(permintaan, persediaan)

    permintaan_mf = fuzzify_permintaan(valid_permintaan)
    persediaan_mf = fuzzify_persediaan(valid_persediaan)
    rule_results = evaluate_rules(valid_permintaan, valid_persediaan)
    z_points, aggregated_mf = aggregate_rule_outputs(rule_results)
    hasil_crisp = defuzzify_centroid(rule_results)
    hasil_bulat = round(hasil_crisp)

    rules_df = build_rules_dataframe(rule_results)
    active_df = rules_df[rules_df["Status"] == "Aktif"]

    # Ringkasan hasil prediksi utama
    st.markdown("### ðŸ“Š Hasil Prediksi")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_card("Permintaan Roti", f"{valid_permintaan:g}")
    with c2:
        render_card("Persediaan Roti", f"{valid_persediaan:g}")
    with c3:
        render_card("Produksi Fuzzy (Crisp)", f"{hasil_crisp:.4f}")
    with c4:
        render_card("Rekomendasi Produksi", f"{hasil_bulat} unit", highlight=True)

    st.success(
        f"Dengan **Permintaan = {valid_permintaan:g}** dan **Persediaan = {valid_persediaan:g}**, "
        f"sistem merekomendasikan produksi sebanyak **{hasil_bulat} unit** "
        f"(nilai crisp Centroid: `{hasil_crisp:.4f}`).",
        icon="âœ…",
    )

    st.markdown("### ðŸ” Proses Fuzzy Mamdani")
    tab_fuzz, tab_rules, tab_defuzz, tab_chart = st.tabs(
        ["1. Fuzzifikasi", "2. Aturan Aktif", "3. Defuzzifikasi", "4. Fungsi Keanggotaan"]
    )

    with tab_fuzz:
        st.write(
            "Nilai input tegas (*crisp*) dipetakan menjadi derajat keanggotaan pada rentang "
            "`0.0` hingga `1.0` untuk himpunan **Sedikit**, **Sedang**, dan **Banyak**."
        )
        inputs = [
            ("Permintaan", "x", valid_permintaan, permintaan_mf),
            ("Persediaan", "y", valid_persediaan, persediaan_mf),
        ]
        for column, (name, symbol, value, mf) in zip(st.columns(2), inputs):
            with column:
                st.markdown(f"**{name} (`{symbol} = {value:g}`)**")
                st.dataframe(
                    build_fuzzification_table(mf),
                    hide_index=True,
                    width="stretch",
                    column_config={
                        "Derajat Keanggotaan (Î¼)": st.column_config.ProgressColumn(
                            min_value=0.0, max_value=1.0, format="%.6f"
                        )
                    },
                )

    with tab_rules:
        st.write(
            f"Dari 9 aturan Mamdani, terdapat **{len(active_df)} aturan aktif** "
            "(memiliki nilai `Î±-predikat > 0`) yang memengaruhi hasil prediksi (`AND = min`):"
        )
        for _, row in active_df.iterrows():
            with st.container(border=True):
                st.markdown(
                    f"**{row['Aturan']}** Â· {row['Kondisi IF-AND-THEN']}  \n"
                    f"`Î± = min({row['Î¼ Permintaan']:.4f}, {row['Î¼ Persediaan']:.4f}) = {row['Î±-Predikat (min)']:.4f}`"
                )
        st.markdown("**Tabel Lengkap Evaluasi 9 Aturan Fuzzy**")
        st.dataframe(rules_df, hide_index=True, width="stretch")

    with tab_defuzz:
        st.write(
            f"Setiap aturan aktif memotong kurva output **Produksi** setinggi nilai `Î±-predikat` "
            f"(implikasi `min`), lalu digabungkan menjadi satu daerah fuzzy menggunakan operator `max`. "
            f"Titik pusat daerah gabungan dihitung dengan metode **Centroid** pada semesta "
            f"`[{UNIVERSE_PRODUKSI[0]:g}, {UNIVERSE_PRODUKSI[1]:g}]` menggunakan diskritisasi "
            f"`Î”z = {CENTROID_STEP:g}` ({len(z_points)} titik), menghasilkan nilai crisp **{hasil_crisp:.4f}**."
        )
        with st.container(border=True):
            fig_agg = plot_aggregated_output(z_points, aggregated_mf, hasil_crisp)
            st.pyplot(fig_agg)
            plt.close(fig_agg)

    with tab_chart:
        render_membership_charts(valid_permintaan, valid_persediaan, hasil_crisp)


def render_default_charts() -> None:
    """Menampilkan grafik fungsi keanggotaan tanpa penanda nilai."""
    st.markdown("### ðŸ“ˆ Fungsi Keanggotaan")
    render_membership_charts()


def main() -> None:
    """Titik masuk utama aplikasi web Streamlit."""
    st.set_page_config(
        page_title="Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy",
        page_icon="ðŸž",
        layout="wide",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.markdown(
        '<div class="hero"><span class="badge">ðŸž Fuzzy Inference System Â· Mamdani</span>'
        "<h1>Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy</h1>"
        "<p>Metode minâ€“max, Defuzzifikasi Centroid Î”z = 0.1 â€” "
        "Dika Rizki Ananda (240306023)</p></div>",
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("## â„¹ï¸ Informasi Sistem")
        with st.container(border=True):
            st.markdown(
                """
                **Variabel & Semesta**
                - **Permintaan ($x$):** `98 â€“ 165`
                - **Persediaan ($y$):** `60 â€“ 90`
                - **Produksi ($z$):** `190 â€“ 260`
                """
            )
        with st.container(border=True):
            st.markdown(
                """
                **Parameter Mamdani**
                - Himpunan: `sedikit`, `sedang`, `banyak`
                - Operator `AND` & Implikasi: `min`
                - Agregasi: `max`
                - Defuzzifikasi: `centroid` (`Î”z = 0.1`)
                """
            )
        st.caption(
            "**Referensi Jurnal:** Sahulata, Wattimanela, & Noya Van Delsen (2020), "
            "*BAREKENG* Vol. 14 No. 1."
        )

    with st.form(key="form_prediksi_roti"):
        st.markdown("#### ðŸ“ Masukkan Data Produksi")
        col_in1, col_in2 = st.columns(2)
        with col_in1:
            permintaan = st.number_input(
                "Jumlah Permintaan Roti (98 â€“ 165)",
                value=141.0,
                step=1.0,
                format="%.2f",
                help="Masukkan jumlah permintaan roti antara 98 sampai 165.",
            )
        with col_in2:
            persediaan = st.number_input(
                "Jumlah Persediaan Roti (60 â€“ 90)",
                value=71.0,
                step=1.0,
                format="%.2f",
                help="Masukkan jumlah persediaan roti antara 60 sampai 90.",
            )
        submitted = st.form_submit_button(
            "Prediksi Jumlah Produksi", type="primary", width="stretch"
        )

    if submitted:
        try:
            render_prediction_results(permintaan, persediaan)
        except ValueError as exc:
            st.error(f"Validasi input gagal: {exc}")
            st.warning(
                "Silakan perbaiki nilai input agar Permintaan berada di antara 98 hingga 165 "
                "dan Persediaan berada di antara 60 hingga 90."
            )
            render_default_charts()
        except Exception as exc:  # pragma: no cover
            st.error(f"Terjadi kesalahan tak terduga saat memproses prediksi: {exc}")
    else:
        render_default_charts()

    st.markdown(
        '<div class="footer">Â© Dika Rizki Ananda Â· 240306023</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
