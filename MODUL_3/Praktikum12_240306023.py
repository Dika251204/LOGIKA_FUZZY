"""Program Evaluasi Batch Dataset â€” Praktikum 12.

Nama : Dika Rizki Ananda
NIM  : 240306023

Deskripsi:
Program ini membaca dataset pengujian pada `MODUL_3/data/test_cases.csv`,
menjalankan prediksi Fuzzy Inference System (FIS) tipe Mamdani untuk setiap
baris, memisahkan data sampel jurnal yang memiliki nilai aktual valid dari
skenario uji sistem tanpa nilai aktual, menghitung MAE dan RMSE hanya pada data
yang memiliki nilai aktual valid, lalu menyimpan hasil evaluasi dan grafik.

Keterbatasan Dataset:
- Jurnal Sahulata dkk. (2020) menyebutkan 75 baris data random (Juni-Agustus 2018),
  tetapi hanya 4 baris yang tercetak lengkap dalam artikel (No. 1, 2, 74, 75).
- Baris tambahan U01-U12 adalah skenario pengujian sistem tanpa nilai aktual pabrik
  sehingga hanya digunakan untuk memverifikasi konsistensi prediksi sistem.
"""

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd

# Pastikan folder MODUL_3 berada di sys.path agar impor `src.fuzzy_engine` berjalan
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.fuzzy_engine import evaluate_rules, predict_production

DATASET_PATH = BASE_DIR / "data" / "test_cases.csv"
OUTPUT_CSV_PATH = BASE_DIR / "data" / "hasil_evaluasi_praktikum12.csv"
OUTPUT_SUMMARY_PATH = BASE_DIR / "data" / "ringkasan_evaluasi_praktikum12.md"
OUTPUT_CHART_PATH = BASE_DIR / "assets" / "grafik_evaluasi_praktikum12.png"


def load_test_cases(csv_path: Path) -> pd.DataFrame:
    """Membaca file CSV dataset pengujian."""
    if not csv_path.exists():
        raise FileNotFoundError(f"File dataset tidak ditemukan: {csv_path}")
    return pd.read_csv(csv_path)


def evaluate_batch(df: pd.DataFrame) -> pd.DataFrame:
    """Menjalankan prediksi fuzzy Mamdani untuk seluruh baris pada dataset."""
    records: List[Dict[str, object]] = []

    for _, row in df.iterrows():
        permintaan = float(row["permintaan"])
        persediaan = float(row["persediaan"])

        pred_crisp = predict_production(permintaan, persediaan)
        pred_bulat = round(pred_crisp)
        rules = evaluate_rules(permintaan, persediaan)
        active_rules = [
            f"R{int(r['rule_no'])}" for r in rules if float(r["alpha"]) > 0.0
        ]

        aktual_val = row.get("produksi_aktual")
        has_actual = pd.notna(aktual_val)
        actual_num = float(aktual_val) if has_actual else None

        matlab_val = row.get("produksi_matlab_jurnal")
        matlab_num = float(matlab_val) if pd.notna(matlab_val) else None

        abs_error_crisp = (
            abs(actual_num - pred_crisp) if actual_num is not None else None
        )
        sq_error_crisp = (
            (actual_num - pred_crisp) ** 2 if actual_num is not None else None
        )
        abs_error_bulat = (
            abs(actual_num - pred_bulat) if actual_num is not None else None
        )

        records.append(
            {
                "id_kasus": row["id_kasus"],
                "jenis_kasus": row["jenis_kasus"],
                "tanggal": row["tanggal"] if pd.notna(row.get("tanggal")) else "-",
                "permintaan": permintaan,
                "persediaan": persediaan,
                "produksi_aktual": actual_num,
                "produksi_matlab_jurnal": matlab_num,
                "prediksi_fuzzy_crisp": round(pred_crisp, 4),
                "prediksi_fuzzy_bulat": pred_bulat,
                "aturan_aktif": ", ".join(active_rules),
                "abs_error_crisp": (
                    round(abs_error_crisp, 4) if abs_error_crisp is not None else None
                ),
                "sq_error_crisp": (
                    round(sq_error_crisp, 4) if sq_error_crisp is not None else None
                ),
                "abs_error_bulat": (
                    round(abs_error_bulat, 4) if abs_error_bulat is not None else None
                ),
                "sumber": row["sumber"],
                "keterangan": row["keterangan"],
            }
        )

    return pd.DataFrame(records)


def compute_accuracy_metrics(df_eval: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """Menghitung MAE dan RMSE hanya pada baris yang memiliki nilai aktual valid."""
    valid_df = df_eval[df_eval["produksi_aktual"].notna()].copy()
    if valid_df.empty:
        raise ValueError("Tidak ada baris dengan nilai produksi aktual yang valid.")

    n = len(valid_df)
    errors_crisp = valid_df["produksi_aktual"] - valid_df["prediksi_fuzzy_crisp"]
    mae_crisp = float(errors_crisp.abs().mean())
    rmse_crisp = float(math.sqrt((errors_crisp ** 2).mean()))

    errors_bulat = valid_df["produksi_aktual"] - valid_df["prediksi_fuzzy_bulat"]
    mae_bulat = float(errors_bulat.abs().mean())
    rmse_bulat = float(math.sqrt((errors_bulat ** 2).mean()))

    # Hitung juga selisih terhadap output MATLAB yang dilaporkan pada 4 sampel jurnal
    matlab_df = valid_df[valid_df["produksi_matlab_jurnal"].notna()]
    mae_vs_matlab = float(
        (matlab_df["produksi_matlab_jurnal"] - matlab_df["prediksi_fuzzy_crisp"]).abs().mean()
    )

    metrics = {
        "n_valid_actual": float(n),
        "mae_crisp": mae_crisp,
        "rmse_crisp": rmse_crisp,
        "mae_bulat": mae_bulat,
        "rmse_bulat": rmse_bulat,
        "mae_vs_matlab_jurnal": mae_vs_matlab,
    }
    return valid_df, metrics


def save_evaluation_chart(
    df_eval: pd.DataFrame,
    valid_df: pd.DataFrame,
    chart_path: Path,
) -> None:
    """Membuat dan menyimpan grafik hasil evaluasi sampel jurnal dan skenario uji."""
    chart_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    # Panel 1: Perbandingan pada 4 data sampel jurnal (Aktual vs MATLAB vs Fuzzy Python)
    ax1 = axes[0]
    x_idx = range(len(valid_df))
    width = 0.26
    ax1.bar(
        [i - width for i in x_idx],
        valid_df["produksi_aktual"],
        width=width,
        label="Produksi Aktual (Jurnal)",
        color="#4c78a8",
    )
    ax1.bar(
        x_idx,
        valid_df["produksi_matlab_jurnal"],
        width=width,
        label="Fuzzy MATLAB (Jurnal)",
        color="#f58518",
    )
    ax1.bar(
        [i + width for i in x_idx],
        valid_df["prediksi_fuzzy_crisp"],
        width=width,
        label="Fuzzy Python (Sistem)",
        color="#54a24b",
    )
    ax1.set_xticks(list(x_idx))
    ax1.set_xticklabels(valid_df["id_kasus"])
    ax1.set_ylim(190, 265)
    ax1.set_xlabel("ID Sampel Jurnal")
    ax1.set_ylabel("Jumlah Produksi Roti")
    ax1.set_title("Perbandingan pada 4 Data Sampel Jurnal")
    ax1.grid(axis="y", linestyle=":", alpha=0.6)
    ax1.legend(loc="best", fontsize=8.5)

    # Panel 2: Prediksi Fuzzy Python pada seluruh 16 kasus uji
    ax2 = axes[1]
    colors = [
        "#54a24b" if jenis == "sampel_jurnal" else "#72b7b2"
        for jenis in df_eval["jenis_kasus"]
    ]
    bars = ax2.bar(df_eval["id_kasus"], df_eval["prediksi_fuzzy_crisp"], color=colors)
    ax2.set_ylim(190, 265)
    ax2.set_xlabel("ID Kasus Uji")
    ax2.set_ylabel("Prediksi Produksi Fuzzy (Crisp)")
    ax2.set_title("Hasil Prediksi Batch Seluruh Kasus Uji (n = 16)")
    ax2.tick_params(axis="x", rotation=45)
    ax2.grid(axis="y", linestyle=":", alpha=0.6)
    ax2.legend(
        handles=[
            Patch(facecolor="#54a24b", label="Sampel Jurnal (J01â€“J04)"),
            Patch(facecolor="#72b7b2", label="Skenario Uji Sistem (U01â€“U12)"),
        ],
        loc="upper left",
        fontsize=8.5,
    )

    for bar in bars:
        height = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + 1.0,
            f"{height:.1f}",
            ha="center",
            va="bottom",
            fontsize=7.5,
        )

    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)


def save_markdown_summary(
    df_eval: pd.DataFrame,
    valid_df: pd.DataFrame,
    metrics: Dict[str, float],
    summary_path: Path,
) -> None:
    """Menyimpan ringkasan evaluasi dan dokumentasi keterbatasan dataset."""
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    n_total = len(df_eval)
    n_jurnal = int(metrics["n_valid_actual"])
    n_uji = n_total - n_jurnal

    lines = [
        "# Ringkasan Evaluasi Batch â€” Praktikum 12",
        "",
        "**Nama:** Dika Rizki Ananda  ",
        "**NIM:** 240306023  ",
        "",
        "## 1. Sumber Data dan Pemisahan Skenario",
        f"- Total baris dataset (`test_cases.csv`): **{n_total} baris**.",
        f"- **Data Sampel Jurnal (`sampel_jurnal`):** **{n_jurnal} baris** (`J01`â€“`J04`), "
        "diambil langsung dari Tabel 2 dan Tabel 6 jurnal Sahulata dkk. (2020) yang memuat "
        "nilai produksi aktual pabrik dan nilai prediksi MATLAB jurnal.",
        f"- **Skenario Pengujian Sistem (`skenario_uji_sistem`):** **{n_uji} baris** (`U01`â€“`U12`), "
        "berisi uji batas semesta, puncak 9 aturan, dan titik transisi **tanpa nilai aktual pabrik**.",
        "",
        "## 2. Hasil Evaluasi Akurasi (Hanya pada 4 Sampel Jurnal dengan Nilai Aktual Valid)",
        f"- **MAE (Prediksi Crisp vs Aktual):** `{metrics['mae_crisp']:.4f}`",
        f"- **RMSE (Prediksi Crisp vs Aktual):** `{metrics['rmse_crisp']:.4f}`",
        f"- **MAE (Prediksi Bulat vs Aktual):** `{metrics['mae_bulat']:.4f}`",
        f"- **RMSE (Prediksi Bulat vs Aktual):** `{metrics['rmse_bulat']:.4f}`",
        f"- **Rata-rata Selisih Absolut terhadap MATLAB Jurnal:** `{metrics['mae_vs_matlab_jurnal']:.4f}`",
        "",
        "## 3. Rincian Sampel Jurnal",
        "| ID | Tanggal | Permintaan | Persediaan | Produksi Aktual | MATLAB Jurnal | Prediksi Python (Crisp) | Prediksi Bulat | Error Absolut (Crisp) |",
        "|:--:|:-------:|:----------:|:----------:|:---------------:|:-------------:|:-----------------------:|:--------------:|:---------------------:|",
    ]

    for _, row in valid_df.iterrows():
        lines.append(
            f"| {row['id_kasus']} | {row['tanggal']} | {row['permintaan']:g} | {row['persediaan']:g} | "
            f"{row['produksi_aktual']:g} | {row['produksi_matlab_jurnal']:g} | "
            f"{row['prediksi_fuzzy_crisp']:.4f} | {int(row['prediksi_fuzzy_bulat'])} | "
            f"{row['abs_error_crisp']:.4f} |"
        )

    lines.extend(
        [
            "",
            "## 4. Keterbatasan Dataset",
            "1. Artikel jurnal menyebut 75 data random (Juniâ€“Agustus 2018), tetapi **71 baris (No. 3â€“73) tidak dicetak** dalam jurnal sehingga tidak tersedia secara lengkap.",
            "2. Oleh karena itu, MAE dan RMSE pada evaluasi ini **hanya dihitung pada 4 baris sampel jurnal** (`n = 4`), bukan mewakili keseluruhan 75 baris data.",
            "3. Untuk 12 skenario pengujian tambahan (`U01`â€“`U12`), nilai produksi aktual sengaja dikosongkan agar tidak mengarang data fiktif; skenario tersebut dipakai untuk memverifikasi perilaku aturan aktif dan rentang output `[190, 260]`.",
        ]
    )

    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Titik masuk utama skrip evaluasi batch Praktikum 12."""
    df_raw = load_test_cases(DATASET_PATH)
    df_eval = evaluate_batch(df_raw)
    valid_df, metrics = compute_accuracy_metrics(df_eval)

    OUTPUT_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_eval.to_csv(OUTPUT_CSV_PATH, index=False)
    save_evaluation_chart(df_eval, valid_df, OUTPUT_CHART_PATH)
    save_markdown_summary(df_eval, valid_df, metrics, OUTPUT_SUMMARY_PATH)

    print("=== HASIL EVALUASI BATCH PRAKTIKUM 12 ===")
    print(f"Total kasus dibaca : {len(df_eval)} baris")
    print(f"Sampel jurnal      : {int(metrics['n_valid_actual'])} baris (memiliki nilai aktual valid)")
    print(f"Skenario uji sistem: {len(df_eval) - int(metrics['n_valid_actual'])} baris (tanpa nilai aktual)\n")

    display_cols = [
        "id_kasus",
        "jenis_kasus",
        "permintaan",
        "persediaan",
        "produksi_aktual",
        "produksi_matlab_jurnal",
        "prediksi_fuzzy_crisp",
        "prediksi_fuzzy_bulat",
        "aturan_aktif",
    ]
    print(df_eval[display_cols].to_string(index=False))

    print("\n=== METRIK EVALUASI AKURASI (HANYA PADA n=4 SAMPEL JURNAL) ===")
    print(f"MAE  (Crisp vs Aktual) : {metrics['mae_crisp']:.4f}")
    print(f"RMSE (Crisp vs Aktual) : {metrics['rmse_crisp']:.4f}")
    print(f"MAE  (Bulat vs Aktual) : {metrics['mae_bulat']:.4f}")
    print(f"RMSE (Bulat vs Aktual) : {metrics['rmse_bulat']:.4f}")
    print(f"Selisih rata-rata vs MATLAB Jurnal: {metrics['mae_vs_matlab_jurnal']:.4f}")

    print("\n=== BERKAS KELUARAN TERSIMPAN ===")
    print(f"- CSV Evaluasi   : {OUTPUT_CSV_PATH}")
    print(f"- Ringkasan MD   : {OUTPUT_SUMMARY_PATH}")
    print(f"- Grafik Evaluasi: {OUTPUT_CHART_PATH}")


if __name__ == "__main__":
    main()

