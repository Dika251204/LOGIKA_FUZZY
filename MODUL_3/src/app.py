"""Aplikasi Web Streamlit â€” ROTI SMART: Fuzzy Production System.

Nama : Dika Rizki Ananda
NIM  : 240306023

Antarmuka dark dashboard modern berbasis Streamlit untuk Sistem Penentuan
Jumlah Produksi Roti Berbasis Logika Fuzzy Mamdani. Seluruh perhitungan logika
fuzzy dipanggil langsung dari `src/fuzzy_engine.py` tanpa duplikasi rumus.
"""

from datetime import datetime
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
    FUZZY_RULES,
    UNIVERSE_PERMINTAAN,
    UNIVERSE_PERSEDIAAN,
    UNIVERSE_PRODUKSI,
    aggregate_rule_outputs,
    defuzzify_centroid,
    evaluate_rules,
    fuzzify_permintaan,
    fuzzify_persediaan,
    fuzzify_produksi,
    predict_production,
    validate_inputs,
)

# Palet warna tema Dark Dashboard (Navy gelap, Biru, Aksen Oranye)
BG_APP = "#08101f"
BG_SIDEBAR = "#0c162b"
BG_CARD = "#111e36"
BG_PLOT = "#0d172a"
BORDER_SUBTLE = "rgba(56, 189, 248, 0.18)"
TEXT_PRIMARY = "#f1f5f9"
TEXT_MUTED = "#94a3b8"
COLOR_BLUE = "#38bdf8"
COLOR_BLUE_DEEP = "#2563eb"
COLOR_ORANGE = "#f97316"
COLOR_GREEN = "#22c55e"
COLOR_RED = "#f87171"

MENU_ITEMS = [
    "Dashboard",
    "Prediksi Produksi",
    "Visualisasi Fuzzy",
    "Riwayat Pengujian",
    "Tentang Sistem",
]


def inject_dashboard_theme() -> None:
    """Menyuntikkan CSS dark dashboard (navy gelap, biru, aksen oranye)."""
    st.markdown(
        f"""
        <style>
        /* Latar utama dan tipografi bersih */
        .stApp {{
            background: radial-gradient(circle at top right, #122342 0%, {BG_APP} 55%);
            color: {TEXT_PRIMARY};
            font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
        }}
        [data-testid="stHeader"] {{
            background: rgba(8, 16, 31, 0.72);
            backdrop-filter: blur(8px);
        }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {BG_SIDEBAR} 0%, #091224 100%);
            border-right: 1px solid {BORDER_SUBTLE};
        }}
        [data-testid="stSidebar"] * {{
            color: {TEXT_PRIMARY};
        }}

        /* Kartu header aplikasi */
        .roti-header-card {{
            background: linear-gradient(135deg, #10203d 0%, #162a4f 65%, #1a2d4d 100%);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-left: 5px solid {COLOR_ORANGE};
            border-radius: 16px;
            padding: 1.15rem 1.4rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.45);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            flex-wrap: wrap;
        }}
        .roti-brand-wrap {{
            display: flex;
            align-items: center;
            gap: 1rem;
        }}
        .roti-logo-box {{
            width: 50px;
            height: 50px;
            border-radius: 12px;
            background: linear-gradient(135deg, {COLOR_ORANGE} 0%, #ea580c 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 6px 16px rgba(249, 115, 22, 0.35);
            flex-shrink: 0;
        }}
        .roti-title {{
            font-size: 1.42rem;
            font-weight: 700;
            letter-spacing: 0.01em;
            color: #ffffff;
            margin: 0;
            line-height: 1.25;
        }}
        .roti-subtitle {{
            font-size: 0.9rem;
            color: {TEXT_MUTED};
            margin: 0.2rem 0 0 0;
        }}
        .roti-badge {{
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.35);
            color: {COLOR_BLUE};
            padding: 0.42rem 0.85rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            white-space: nowrap;
        }}

        /* Kartu statistik KPI */
        .kpi-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 14px;
            padding: 1rem 1.15rem;
            box-shadow: 0 6px 18px rgba(2, 6, 23, 0.35);
            height: 100%;
        }}
        .kpi-card-accent {{
            background: linear-gradient(145deg, #162544 0%, #1d2842 100%);
            border: 1px solid rgba(249, 115, 22, 0.45);
            border-radius: 14px;
            padding: 1rem 1.15rem;
            box-shadow: 0 8px 20px rgba(249, 115, 22, 0.12);
            height: 100%;
        }}
        .kpi-label {{
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {TEXT_MUTED};
            margin-bottom: 0.35rem;
            font-weight: 600;
        }}
        .kpi-value {{
            font-size: 1.65rem;
            font-weight: 700;
            color: #ffffff;
            line-height: 1.2;
        }}
        .kpi-value-accent {{
            font-size: 1.65rem;
            font-weight: 700;
            color: {COLOR_ORANGE};
            line-height: 1.2;
        }}
        .kpi-meta {{
            font-size: 0.8rem;
            color: {COLOR_BLUE};
            margin-top: 0.3rem;
        }}

        /* Panel kontainer & judul bagian */
        .section-title {{
            font-size: 1.08rem;
            font-weight: 700;
            color: #ffffff;
            margin: 1.1rem 0 0.6rem 0;
            padding-left: 0.65rem;
            border-left: 3px solid {COLOR_BLUE};
        }}
        .panel-note {{
            background: rgba(17, 30, 54, 0.85);
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 12px;
            padding: 0.85rem 1rem;
            color: {TEXT_PRIMARY};
            font-size: 0.92rem;
            margin-bottom: 0.8rem;
        }}

        /* Form, tombol, input, dan expander */
        [data-testid="stForm"] {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 14px;
            padding: 1.1rem 1.2rem;
            box-shadow: 0 6px 20px rgba(2, 6, 23, 0.32);
        }}
        div[data-testid="stFormSubmitButton"] > button {{
            background: linear-gradient(135deg, {COLOR_ORANGE} 0%, #ea580c 100%);
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-weight: 600;
            padding: 0.55rem 1.3rem;
            box-shadow: 0 4px 14px rgba(249, 115, 22, 0.35);
        }}
        div[data-testid="stFormSubmitButton"] > button:hover {{
            background: linear-gradient(135deg, #fb923c 0%, {COLOR_ORANGE} 100%);
            color: #ffffff;
        }}
        [data-testid="stExpander"] {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 14px;
            margin-bottom: 0.75rem;
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.5rem;
        }}
        .stTabs [data-baseweb="tab"] {{
            background: {BG_CARD};
            border-radius: 10px 10px 0 0;
            border: 1px solid {BORDER_SUBTLE};
            color: {TEXT_MUTED};
            padding: 0.5rem 1rem;
        }}
        .stTabs [aria-selected="true"] {{
            background: #172a4a;
            color: #ffffff;
            border-bottom: 2px solid {COLOR_ORANGE};
        }}
        .sidebar-info-box {{
            background: rgba(17, 30, 54, 0.9);
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 12px;
            padding: 0.85rem 0.95rem;
            font-size: 0.84rem;
            line-height: 1.5;
            margin-top: 0.8rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _style_dark_axes(fig: plt.Figure, ax: plt.Axes) -> None:
    """Menerapkan palet navy gelap dan tipografi terang pada grafik Matplotlib."""
    fig.patch.set_facecolor(BG_CARD)
    ax.set_facecolor(BG_PLOT)
    ax.tick_params(colors=TEXT_MUTED, labelsize=8.5)
    ax.xaxis.label.set_color(TEXT_PRIMARY)
    ax.yaxis.label.set_color(TEXT_PRIMARY)
    ax.title.set_color("#ffffff")
    for spine in ax.spines.values():
        spine.set_color("#253657")
    ax.grid(True, linestyle=":", color="#263859", alpha=0.75)


def plot_membership_variable(
    title: str,
    xlabel: str,
    bounds: Tuple[float, float],
    fuzzify_fn: Callable[[float], Dict[str, float]],
    marker_value: Optional[float] = None,
    marker_label: str = "Nilai",
) -> plt.Figure:
    """Membuat grafik fungsi keanggotaan (sedikit, sedang, banyak) bertema dark."""
    x_min, x_max = bounds
    xs = np.linspace(x_min, x_max, 300)

    y_sedikit = [fuzzify_fn(float(val))["sedikit"] for val in xs]
    y_sedang = [fuzzify_fn(float(val))["sedang"] for val in xs]
    y_banyak = [fuzzify_fn(float(val))["banyak"] for val in xs]

    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    _style_dark_axes(fig, ax)

    ax.plot(xs, y_sedikit, label="Sedikit", color=COLOR_RED, linewidth=2.2)
    ax.plot(xs, y_sedang, label="Sedang", color=COLOR_BLUE, linewidth=2.2)
    ax.plot(xs, y_banyak, label="Banyak", color=COLOR_GREEN, linewidth=2.2)

    if marker_value is not None:
        ax.axvline(
            marker_value,
            color=COLOR_ORANGE,
            linestyle="--",
            linewidth=1.8,
            label=f"{marker_label} = {marker_value:g}",
        )

    ax.set_title(title, fontsize=10.5, fontweight="bold", pad=8)
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_ylabel("Derajat Keanggotaan (Î¼)", fontsize=9)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(-0.05, 1.08)

    legend = ax.legend(loc="best", fontsize=8, frameon=True)
    legend.get_frame().set_facecolor("#0f1b30")
    legend.get_frame().set_edgecolor("#2a3f66")
    for text in legend.get_texts():
        text.set_color(TEXT_PRIMARY)

    fig.tight_layout()
    return fig


def plot_aggregated_output(
    z_points: List[float],
    aggregated_mf: List[float],
    centroid_value: float,
) -> plt.Figure:
    """Membuat grafik daerah agregasi (max) dan titik hasil defuzzifikasi centroid."""
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    _style_dark_axes(fig, ax)

    ax.fill_between(
        z_points,
        0.0,
        aggregated_mf,
        color=COLOR_BLUE,
        alpha=0.28,
        label="Daerah Agregasi (max)",
    )
    ax.plot(z_points, aggregated_mf, color=COLOR_BLUE, linewidth=2.2)
    ax.axvline(
        centroid_value,
        color=COLOR_ORANGE,
        linestyle="--",
        linewidth=2.2,
        label=f"Centroid (z*) = {centroid_value:.4f}",
    )

    z_min, z_max = UNIVERSE_PRODUKSI
    ax.set_title("Agregasi (Max) dan Defuzzifikasi Centroid", fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Jumlah Produksi Roti (z)", fontsize=9.5)
    ax.set_ylabel("Derajat Keanggotaan (Î¼)", fontsize=9.5)
    ax.set_xlim(z_min, z_max)
    ax.set_ylim(-0.05, 1.08)

    legend = ax.legend(loc="best", fontsize=8.5, frameon=True)
    legend.get_frame().set_facecolor("#0f1b30")
    legend.get_frame().set_edgecolor("#2a3f66")
    for text in legend.get_texts():
        text.set_color(TEXT_PRIMARY)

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


def build_static_rules_reference() -> pd.DataFrame:
    """Menyusun tabel referensi 9 aturan fuzzy Mamdani sesuai jurnal."""
    return pd.DataFrame(
        [
            {
                "Kode": f"R{rule_no}",
                "Permintaan (Input 1)": req_label.capitalize(),
                "Persediaan (Input 2)": inv_label.capitalize(),
                "Produksi (Output)": out_label.capitalize(),
                "Pernyataan Aturan": (
                    f"IF Permintaan {req_label} AND Persediaan {inv_label} "
                    f"THEN Produksi {out_label}"
                ),
            }
            for rule_no, req_label, inv_label, out_label in FUZZY_RULES
        ]
    )


def compute_prediction_bundle(permintaan: float, persediaan: float) -> Dict[str, object]:
    """Menghitung seluruh detail inferensi menggunakan fungsi dari fuzzy_engine.py."""
    valid_permintaan, valid_persediaan = validate_inputs(permintaan, persediaan)
    permintaan_mf = fuzzify_permintaan(valid_permintaan)
    persediaan_mf = fuzzify_persediaan(valid_persediaan)
    rule_results = evaluate_rules(valid_permintaan, valid_persediaan)
    z_points, aggregated_mf = aggregate_rule_outputs(rule_results)
    hasil_crisp = defuzzify_centroid(rule_results)
    hasil_bulat = round(hasil_crisp)
    rules_df = build_rules_dataframe(rule_results)
    active_df = rules_df[rules_df["Status"] == "Aktif"]

    return {
        "permintaan": valid_permintaan,
        "persediaan": valid_persediaan,
        "permintaan_mf": permintaan_mf,
        "persediaan_mf": persediaan_mf,
        "rule_results": rule_results,
        "rules_df": rules_df,
        "active_df": active_df,
        "z_points": z_points,
        "aggregated_mf": aggregated_mf,
        "hasil_crisp": hasil_crisp,
        "hasil_bulat": hasil_bulat,
    }


def _record_session_history(bundle: Dict[str, object]) -> None:
    """Mencatat hasil prediksi valid yang dijalankan pengguna pada sesi aktif."""
    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = []

    active_codes = ", ".join(str(x) for x in bundle["active_df"]["Aturan"].tolist())
    entry = {
        "Waktu (Sesi)": datetime.now().strftime("%H:%M:%S"),
        "Permintaan": float(bundle["permintaan"]),
        "Persediaan": float(bundle["persediaan"]),
        "Produksi Crisp": round(float(bundle["hasil_crisp"]), 4),
        "Produksi Bulat (unit)": int(bundle["hasil_bulat"]),
        "Aturan Aktif": active_codes,
    }
    st.session_state["prediction_history"].insert(0, entry)


def render_app_header(page_name: str) -> None:
    """Menampilkan header modern dengan ikon logo dan identitas aplikasi."""
    logo_svg = (
        '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<path d="M4 11C4 7.686 7.582 5 12 5C16.418 5 20 7.686 20 11'
        'C20 12.1 19.6 13.1 18.9 13.9V18C18.9 18.55 18.45 19 17.9 19H6.1'
        'C5.55 19 5.1 18.55 5.1 18V13.9C4.4 13.1 4 12.1 4 11Z" '
        'stroke="white" stroke-width="2" stroke-linejoin="round"/>'
        '<path d="M8 14H16M9 10H10.5M13.5 10H15" stroke="white" '
        'stroke-width="1.8" stroke-linecap="round"/>'
        '</svg>'
    )
    st.markdown(
        f"""
        <div class="roti-header-card">
            <div class="roti-brand-wrap">
                <div class="roti-logo-box">{logo_svg}</div>
                <div>
                    <h1 class="roti-title">ROTI SMART â€” Fuzzy Production System</h1>
                    <p class="roti-subtitle">
                        Halaman: <strong>{page_name}</strong> Â· Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy Mamdani
                    </p>
                </div>
            </div>
            <div class="roti-badge">FIS Mamdani Â· Centroid Î”z = {CENTROID_STEP:g}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_summary_cards(bundle: Optional[Dict[str, object]]) -> None:
    """Menampilkan kartu statistik ringkasan (Permintaan, Persediaan, Prediksi)."""
    col1, col2, col3, col4 = st.columns(4)

    if bundle is None:
        req_text, req_meta = "â€”", "Rentang valid: 98 â€“ 165"
        inv_text, inv_meta = "â€”", "Rentang valid: 60 â€“ 90"
        prod_text, prod_meta = "Belum dihitung", "Tekan tombol prediksi"
        rule_text, rule_meta = "0 / 9", "Menunggu input pengguna"
    else:
        req_text = f"{bundle['permintaan']:g}"
        req_meta = "Rentang semesta [98, 165]"
        inv_text = f"{bundle['persediaan']:g}"
        inv_meta = "Rentang semesta [60, 90]"
        prod_text = f"{bundle['hasil_bulat']} unit"
        prod_meta = f"Nilai crisp: {bundle['hasil_crisp']:.4f}"
        active_list = bundle["active_df"]["Aturan"].tolist()
        rule_text = f"{len(active_list)} / 9"
        rule_meta = ", ".join(str(x) for x in active_list)

    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Permintaan Roti (x)</div>
                <div class="kpi-value">{req_text}</div>
                <div class="kpi-meta">{req_meta}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Persediaan Roti (y)</div>
                <div class="kpi-value">{inv_text}</div>
                <div class="kpi-meta">{inv_meta}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f"""
            <div class="kpi-card-accent">
                <div class="kpi-label">Hasil Prediksi Produksi (z)</div>
                <div class="kpi-value-accent">{prod_text}</div>
                <div class="kpi-meta">{prod_meta}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Aturan Fuzzy Aktif</div>
                <div class="kpi-value">{rule_text}</div>
                <div class="kpi-meta">{rule_meta}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_membership_charts(
    permintaan_marker: Optional[float] = None,
    persediaan_marker: Optional[float] = None,
    produksi_marker: Optional[float] = None,
) -> None:
    """Menampilkan tiga grafik fungsi keanggotaan secara berdampingan."""
    st.markdown('<div class="section-title">Visualisasi Fungsi Keanggotaan</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    with col1:
        fig_req = plot_membership_variable(
            title="Permintaan Roti (x)",
            xlabel="Permintaan [98, 165]",
            bounds=UNIVERSE_PERMINTAAN,
            fuzzify_fn=fuzzify_permintaan,
            marker_value=permintaan_marker,
            marker_label="Permintaan",
        )
        st.pyplot(fig_req)
        plt.close(fig_req)

    with col2:
        fig_inv = plot_membership_variable(
            title="Persediaan Roti (y)",
            xlabel="Persediaan [60, 90]",
            bounds=UNIVERSE_PERSEDIAAN,
            fuzzify_fn=fuzzify_persediaan,
            marker_value=persediaan_marker,
            marker_label="Persediaan",
        )
        st.pyplot(fig_inv)
        plt.close(fig_inv)

    with col3:
        fig_prod = plot_membership_variable(
            title="Jumlah Produksi Roti (z)",
            xlabel="Produksi [190, 260]",
            bounds=UNIVERSE_PRODUKSI,
            fuzzify_fn=fuzzify_produksi,
            marker_value=produksi_marker,
            marker_label="Produksi",
        )
        st.pyplot(fig_prod)
        plt.close(fig_prod)


def render_prediction_results(permintaan: float, persediaan: float) -> Dict[str, object]:
    """Menjalankan alur inferensi dari fuzzy_engine dan menampilkan panel hasil lengkap."""
    bundle = compute_prediction_bundle(permintaan, persediaan)
    hasil_crisp = float(bundle["hasil_crisp"])
    hasil_bulat = int(bundle["hasil_bulat"])
    valid_permintaan = float(bundle["permintaan"])
    valid_persediaan = float(bundle["persediaan"])
    permintaan_mf = bundle["permintaan_mf"]
    persediaan_mf = bundle["persediaan_mf"]
    rules_df = bundle["rules_df"]
    active_df = bundle["active_df"]
    z_points = bundle["z_points"]
    aggregated_mf = bundle["aggregated_mf"]

    st.success(
        f"Prediksi berhasil: dengan **Permintaan = {valid_permintaan:g}** dan "
        f"**Persediaan = {valid_persediaan:g}**, rekomendasi jumlah produksi roti adalah "
        f"**{hasil_bulat} unit** (nilai crisp Centroid: `{hasil_crisp:.4f}`)."
    )

    # Panel Hasil: Nilai Fuzzifikasi & Aturan Aktif
    st.markdown('<div class="section-title">Panel Hasil Inferensi Mamdani</div>', unsafe_allow_html=True)
    res_col1, res_col2 = st.columns([1.05, 1.25])

    with res_col1:
        with st.expander("1. Nilai Fuzzifikasi Input", expanded=True):
            st.markdown(f"**Permintaan (`x = {valid_permintaan:g}`):**")
            st.dataframe(
                build_fuzzification_table(permintaan_mf),
                hide_index=True,
                width="stretch",
            )
            st.markdown(f"**Persediaan (`y = {valid_persediaan:g}`):**")
            st.dataframe(
                build_fuzzification_table(persediaan_mf),
                hide_index=True,
                width="stretch",
            )

    with res_col2:
        with st.expander("2. Aturan Fuzzy Aktif & Nilai Î±-Predikat (AND = min)", expanded=True):
            st.write(
                f"Terdapat **{len(active_df)} dari 9 aturan** yang aktif (`Î±-predikat > 0`):"
            )
            for _, row in active_df.iterrows():
                st.markdown(
                    f"- **{row['Aturan']}** â€” `{row['Kondisi IF-AND-THEN']}`  \n"
                    f"  `Î± = min({row['Î¼ Permintaan']:.4f}, {row['Î¼ Persediaan']:.4f}) = {row['Î±-Predikat (min)']:.4f}`"
                )

    # Area Visualisasi: Agregasi, Centroid, dan Fungsi Keanggotaan
    st.markdown(
        '<div class="section-title">Area Visualisasi Agregasi & Defuzzifikasi</div>',
        unsafe_allow_html=True,
    )
    with st.expander("3. Grafik Agregasi (max) dan Titik Centroid", expanded=True):
        st.write(
            f"Kurva output dipotong setinggi `Î±-predikat` (implikasi `min`), lalu digabungkan "
            f"dengan operator `max`. Defuzzifikasi **Centroid** pada semesta "
            f"`[{UNIVERSE_PRODUKSI[0]:g}, {UNIVERSE_PRODUKSI[1]:g}]` (`Î”z = {CENTROID_STEP:g}`, "
            f"{len(z_points)} titik) menghasilkan **`{hasil_crisp:.4f}`**."
        )
        fig_agg = plot_aggregated_output(z_points, aggregated_mf, hasil_crisp)
        st.pyplot(fig_agg)
        plt.close(fig_agg)

    render_membership_charts(
        permintaan_marker=valid_permintaan,
        persediaan_marker=valid_persediaan,
        produksi_marker=hasil_crisp,
    )

    # Panel Aturan: Tabel 9 aturan fuzzy Mamdani
    st.markdown('<div class="section-title">Panel Aturan Fuzzy Mamdani (9 Aturan)</div>', unsafe_allow_html=True)
    st.dataframe(rules_df, hide_index=True, width="stretch")
    return bundle


def render_input_form(form_key: str) -> Tuple[bool, float, float]:
    """Menampilkan form input permintaan dan persediaan roti."""
    default_req = float(st.session_state.get("input_permintaan", 141.0))
    default_inv = float(st.session_state.get("input_persediaan", 71.0))

    with st.form(key=form_key):
        col_in1, col_in2 = st.columns(2)
        with col_in1:
            permintaan = st.number_input(
                "Jumlah Permintaan Roti (98 â€“ 165)",
                value=default_req,
                step=1.0,
                format="%.2f",
                help="Masukkan jumlah permintaan roti dalam rentang semesta 98 sampai 165.",
            )
        with col_in2:
            persediaan = st.number_input(
                "Jumlah Persediaan Roti (60 â€“ 90)",
                value=default_inv,
                step=1.0,
                format="%.2f",
                help="Masukkan jumlah persediaan roti dalam rentang semesta 60 sampai 90.",
            )

        submitted = st.form_submit_button("Prediksi Jumlah Produksi", type="primary")
    return submitted, permintaan, persediaan


def handle_prediction_submission(permintaan: float, persediaan: float) -> None:
    """Memproses submit prediksi dengan validasi ketat dan penanganan error yang jelas."""
    try:
        bundle = render_prediction_results(permintaan, persediaan)
        st.session_state["last_bundle"] = bundle
        st.session_state["input_permintaan"] = float(bundle["permintaan"])
        st.session_state["input_persediaan"] = float(bundle["persediaan"])
        _record_session_history(bundle)
    except ValueError as exc:
        st.session_state["last_bundle"] = None
        st.error(f"Validasi input gagal: {exc}")
        st.warning(
            "Silakan perbaiki nilai input agar Permintaan berada di antara 98 hingga 165 "
            "dan Persediaan berada di antara 60 hingga 90."
        )
        render_membership_charts()
    except Exception as exc:  # pragma: no cover
        st.error(f"Terjadi kesalahan tak terduga saat memproses prediksi: {exc}")


def render_dashboard_page() -> None:
    """Halaman utama Dashboard: ringkasan, form input, hasil, visualisasi, dan panel aturan."""
    st.markdown('<div class="section-title">Ringkasan Status Produksi</div>', unsafe_allow_html=True)
    render_summary_cards(st.session_state.get("last_bundle"))

    st.markdown('<div class="section-title">Input Parameter Produksi</div>', unsafe_allow_html=True)
    submitted, permintaan, persediaan = render_input_form("form_dashboard_roti")

    if submitted:
        handle_prediction_submission(permintaan, persediaan)
    elif st.session_state.get("last_bundle") is not None:
        last_bundle = st.session_state["last_bundle"]
        render_prediction_results(
            float(last_bundle["permintaan"]),
            float(last_bundle["persediaan"]),
        )
    else:
        st.markdown(
            '<div class="panel-note">Masukkan nilai <strong>Permintaan Roti</strong> (<code>98 â€“ 165</code>) '
            'dan <strong>Persediaan Roti</strong> (<code>60 â€“ 90</code>), lalu klik '
            '<strong>Prediksi Jumlah Produksi</strong> untuk melihat hasil inferensi Mamdani.</div>',
            unsafe_allow_html=True,
        )
        render_membership_charts()
        st.markdown('<div class="section-title">Panel Aturan Fuzzy Mamdani (9 Aturan)</div>', unsafe_allow_html=True)
        st.dataframe(build_static_rules_reference(), hide_index=True, width="stretch")


def render_prediction_page() -> None:
    """Halaman khusus kalkulator Prediksi Produksi beserta preset sampel jurnal nyata."""
    st.markdown(
        '<div class="panel-note">Halaman ini memfokuskan simulasi prediksi jumlah produksi roti. '
        'Anda dapat memasukkan nilai secara manual atau memilih salah satu dari '
        '<strong>4 sampel nyata jurnal</strong> di bawah untuk mengisi input.</div>',
        unsafe_allow_html=True,
    )

    # Tombol preset hanya dari 4 sampel jurnal asli (bukan data buatan)
    p_cols = st.columns(4)
    presets = [
        ("Sampel J01 (141, 71)", 141.0, 71.0),
        ("Sampel J02 (122, 66)", 122.0, 66.0),
        ("Sampel J03 (126, 68)", 126.0, 68.0),
        ("Sampel J04 (161, 61)", 161.0, 61.0),
    ]
    for col, (label, req_val, inv_val) in zip(p_cols, presets):
        if col.button(label, width="stretch"):
            st.session_state["input_permintaan"] = req_val
            st.session_state["input_persediaan"] = inv_val
            st.session_state["last_bundle"] = compute_prediction_bundle(req_val, inv_val)
            _record_session_history(st.session_state["last_bundle"])

    submitted, permintaan, persediaan = render_input_form("form_prediksi_khusus")
    if submitted:
        handle_prediction_submission(permintaan, persediaan)
    elif st.session_state.get("last_bundle") is not None:
        last_bundle = st.session_state["last_bundle"]
        render_summary_cards(last_bundle)
        render_prediction_results(
            float(last_bundle["permintaan"]),
            float(last_bundle["persediaan"]),
        )
    else:
        render_summary_cards(None)
        render_membership_charts()


def render_visualization_page() -> None:
    """Halaman Visualisasi Fuzzy: kurva keanggotaan dan agregasi terakhir."""
    last_bundle = st.session_state.get("last_bundle")
    if last_bundle is not None:
        render_membership_charts(
            permintaan_marker=float(last_bundle["permintaan"]),
            persediaan_marker=float(last_bundle["persediaan"]),
            produksi_marker=float(last_bundle["hasil_crisp"]),
        )
        st.markdown(
            '<div class="section-title">Grafik Agregasi & Defuzzifikasi Centroid Terakhir</div>',
            unsafe_allow_html=True,
        )
        fig_agg = plot_aggregated_output(
            last_bundle["z_points"],
            last_bundle["aggregated_mf"],
            float(last_bundle["hasil_crisp"]),
        )
        st.pyplot(fig_agg)
        plt.close(fig_agg)
    else:
        st.info(
            "Menampilkan kurva fungsi keanggotaan standar. Jalankan prediksi pada halaman "
            "**Dashboard** atau **Prediksi Produksi** untuk menampilkan garis penanda dan grafik agregasi."
        )
        render_membership_charts()


def render_history_page() -> None:
    """Halaman Riwayat Pengujian: menampilkan riwayat sesi & data uji nyata dari CSV."""
    st.markdown('<div class="section-title">Riwayat Prediksi Sesi Aktif</div>', unsafe_allow_html=True)
    history = st.session_state.get("prediction_history", [])
    if history:
        st.dataframe(pd.DataFrame(history), hide_index=True, width="stretch")
        if st.button("Bersihkan Riwayat Sesi"):
            st.session_state["prediction_history"] = []
            st.rerun()
    else:
        st.info("Belum ada riwayat prediksi yang dijalankan pada sesi ini.")

    st.markdown(
        '<div class="section-title">Dataset Uji Resmi (data/test_cases.csv)</div>',
        unsafe_allow_html=True,
    )
    csv_path = APP_ROOT / "data" / "test_cases.csv"
    if not csv_path.exists():
        st.warning("Berkas `data/test_cases.csv` tidak ditemukan pada direktori paket aplikasi.")
        return

    df_cases = pd.read_csv(csv_path)
    rows = []
    for _, row in df_cases.iterrows():
        req = float(row["permintaan"])
        inv = float(row["persediaan"])
        pred = predict_production(req, inv)
        actual_val = row.get("produksi_aktual")
        matlab_val = row.get("produksi_matlab_jurnal")
        rows.append(
            {
                "ID": row["id_kasus"],
                "Jenis Kasus": row["jenis_kasus"],
                "Permintaan": req,
                "Persediaan": inv,
                "Aktual Jurnal": float(actual_val) if pd.notna(actual_val) else None,
                "MATLAB Jurnal": float(matlab_val) if pd.notna(matlab_val) else None,
                "Prediksi Python (Crisp)": round(pred, 4),
                "Prediksi Bulat": round(pred),
                "Sumber": row["sumber"],
            }
        )

    df_display = pd.DataFrame(rows)
    st.dataframe(df_display, hide_index=True, width="stretch")
    st.caption(
        "Catatan: Hanya 4 baris sampel jurnal (J01â€“J04) yang memiliki nilai produksi aktual. "
        "12 baris skenario uji sistem (U01â€“U12) tidak memiliki nilai aktual pabrik."
    )


def render_about_page() -> None:
    """Halaman Tentang Sistem: spesifikasi Mamdani, penyesuaian jurnal, dan aturan."""
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">Spesifikasi Sistem</div>', unsafe_allow_html=True)
        st.markdown(
            """
            - **Nama Aplikasi:** ROTI SMART â€” Fuzzy Production System
            - **Penyusun:** Dika Rizki Ananda (`240306023`)
            - **Metode:** Fuzzy Inference System (FIS) Tipe Mamdani (`maxâ€“min`)
            - **Implementasi:** Python murni (`src/fuzzy_engine.py`, tanpa `scikit-fuzzy`)
            - **Operator `AND` & Implikasi:** `min`
            - **Agregasi & Defuzzifikasi:** `max` dan `centroid` (`Î”z = 0.1`, 701 titik)
            """
        )
    with col2:
        st.markdown('<div class="section-title">Variabel & Referensi Jurnal</div>', unsafe_allow_html=True)
        st.markdown(
            """
            - **Input 1 â€” Permintaan ($x$):** `[98, 165]` (`sedikit`, `sedang`, `banyak`)
            - **Input 2 â€” Persediaan ($y$):** `[60, 90]` (`sedikit`, `sedang`, `banyak`)
            - **Output â€” Produksi ($z$):** `[190, 260]` (`sedikit`, `sedang`, `banyak`)
            - **Referensi:** Sahulata, Wattimanela, & Noya Van Delsen (2020), *BAREKENG* Vol. 14 No. 1.
            - **Penyesuaian Jurnal:** Penyebut Persediaan `sedang` pada Persamaan (6) disesuaikan dari
              `88 - 89` menjadi `88 - 79`, dan `237 << 259` pada Persamaan (10) dibaca `237 < z < 259`.
            """
        )

    st.markdown('<div class="section-title">Basis 9 Aturan Fuzzy Mamdani</div>', unsafe_allow_html=True)
    st.dataframe(build_static_rules_reference(), hide_index=True, width="stretch")


def main() -> None:
    """Titik masuk utama aplikasi web Streamlit."""
    st.set_page_config(
        page_title="ROTI SMART â€” Fuzzy Production System",
        page_icon="ðŸž",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_dashboard_theme()

    if "last_bundle" not in st.session_state:
        st.session_state["last_bundle"] = None
    if "prediction_history" not in st.session_state:
        st.session_state["prediction_history"] = []

    with st.sidebar:
        st.markdown("### ROTI SMART")
        st.caption("Fuzzy Production System Â· Modul 3")
        selected_page = st.radio(
            "Navigasi Dashboard",
            options=MENU_ITEMS,
            index=0,
        )
        st.markdown(
            f"""
            <div class="sidebar-info-box">
                <strong>Parameter Aktif</strong><br/>
                â€¢ Permintaan: <code>98 â€“ 165</code><br/>
                â€¢ Persediaan: <code>60 â€“ 90</code><br/>
                â€¢ Produksi: <code>190 â€“ 260</code><br/>
                â€¢ Metode: <code>Mamdani (min-max)</code><br/>
                â€¢ Defuzzifikasi: <code>Centroid (Î”z={CENTROID_STEP:g})</code><br/><br/>
                <strong>Penyusun:</strong><br/>
                Dika Rizki Ananda (<code>240306023</code>)
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_app_header(selected_page)

    if selected_page == "Dashboard":
        render_dashboard_page()
    elif selected_page == "Prediksi Produksi":
        render_prediction_page()
    elif selected_page == "Visualisasi Fuzzy":
        render_visualization_page()
    elif selected_page == "Riwayat Pengujian":
        render_history_page()
    elif selected_page == "Tentang Sistem":
        render_about_page()


if __name__ == "__main__":
    main()

