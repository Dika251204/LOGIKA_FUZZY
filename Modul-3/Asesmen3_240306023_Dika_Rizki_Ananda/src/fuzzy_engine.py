"""Mesin inferensi Fuzzy Inference System (FIS) tipe Mamdani untuk menentukan
jumlah produksi roti berdasarkan jumlah permintaan dan persediaan.

Implementasi dibuat secara manual menggunakan Python murni tanpa scikit-fuzzy,
mengacu pada jurnal Sahulata, Wattimanela, dan Noya Van Delsen (2020).

Catatan penyesuaian implementasi terhadap jurnal:
1. Pada Persamaan (6) jurnal untuk fungsi keanggotaan Persediaan 'sedang'
   pada interval 79 < y < 88 tertulis penyebut (88 - 89) yang bernilai negatif.
   Mengacu pada batas himpunan Tabel 4 dan Gambar 3 jurnal, penyebut disesuaikan
   menjadi (88 - 79) agar membentuk kurva segitiga valid pada rentang [0, 1].
2. Pada Persamaan (10) jurnal tertulis `237 << 259`, dibaca sebagai `237 < z < 259`.
3. Defuzzifikasi menggunakan metode Centroid dengan diskritisasi Δz = 0.1 pada
   semesta produksi [190, 260].
"""

import math
from typing import Dict, List, Optional, Tuple

# Semesta pembicaraan masing-masing variabel sesuai Tabel 1 & Gambar 6-8 jurnal
UNIVERSE_PERMINTAAN: Tuple[float, float] = (98.0, 165.0)
UNIVERSE_PERSEDIAAN: Tuple[float, float] = (60.0, 90.0)
UNIVERSE_PRODUKSI: Tuple[float, float] = (190.0, 260.0)
CENTROID_STEP: float = 0.1

# Parameter himpunan fuzzy (sedikit, sedang, banyak) sesuai Persamaan (2)-(10)
PERMINTAAN_PARAMS: Dict[str, Tuple[float, ...]] = {
    "sedikit": (120.0, 142.0),         # Bahu kiri: 1 saat x <= 120, turun ke 0 di 142
    "sedang": (120.0, 142.0, 164.0),   # Segitiga: naik 120->142, turun 142->164
    "banyak": (142.0, 164.0),          # Bahu kanan: 0 saat x <= 142, naik ke 1 di 164
}

PERSEDIAAN_PARAMS: Dict[str, Tuple[float, ...]] = {
    "sedikit": (69.0, 79.0),           # Bahu kiri: 1 saat y <= 69, turun ke 0 di 79
    "sedang": (69.0, 79.0, 88.0),      # Segitiga (penyesuaian penyebut 88 - 79)
    "banyak": (79.0, 88.0),            # Bahu kanan: 0 saat y <= 79, naik ke 1 di 88
}

PRODUKSI_PARAMS: Dict[str, Tuple[float, ...]] = {
    "sedikit": (214.0, 237.0),         # Bahu kiri: 1 saat z <= 214, turun ke 0 di 237
    "sedang": (214.0, 237.0, 259.0),   # Segitiga: naik 214->237, turun 237->259
    "banyak": (237.0, 259.0),          # Bahu kanan: 0 saat z <= 237, naik ke 1 di 259
}

# Basis 9 aturan fuzzy Mamdani sesuai Tabel 5 & Gambar 9 jurnal
# Format: (nomor_aturan, label_permintaan, label_persediaan, label_produksi)
FUZZY_RULES: Tuple[Tuple[int, str, str, str], ...] = (
    (1, "sedikit", "sedikit", "sedikit"),
    (2, "sedikit", "sedang", "sedikit"),
    (3, "sedikit", "banyak", "sedikit"),
    (4, "sedang", "sedikit", "banyak"),
    (5, "sedang", "sedang", "sedang"),
    (6, "sedang", "banyak", "sedang"),
    (7, "banyak", "sedikit", "banyak"),
    (8, "banyak", "sedang", "banyak"),
    (9, "banyak", "banyak", "banyak"),
)


def _clamp_membership(value: float) -> float:
    """Menjaga derajat keanggotaan tetap berada dalam rentang [0.0, 1.0]."""
    return max(0.0, min(1.0, float(value)))


def membership_left(x: float, a: float, b: float) -> float:
    """Menghitung derajat keanggotaan kurva bahu kiri (linear turun).

    Nilai 1.0 saat x <= a, turun linear menuju 0.0 di antara a dan b, dan 0.0 saat x >= b.
    """
    if a >= b:
        raise ValueError("Parameter kurva bahu kiri harus memenuhi a < b.")
    if x <= a:
        return 1.0
    if x >= b:
        return 0.0
    return _clamp_membership((b - x) / (b - a))


def membership_triangle(x: float, a: float, b: float, c: float) -> float:
    """Menghitung derajat keanggotaan kurva segitiga.

    Nilai 0.0 saat x <= a atau x >= c, naik linear menuju puncak 1.0 di b,
    lalu turun linear menuju 0.0 di c.
    """
    if not (a < b < c):
        raise ValueError("Parameter kurva segitiga harus memenuhi a < b < c.")
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    if x < b:
        return _clamp_membership((x - a) / (b - a))
    return _clamp_membership((c - x) / (c - b))


def membership_right(x: float, a: float, b: float) -> float:
    """Menghitung derajat keanggotaan kurva bahu kanan (linear naik).

    Nilai 0.0 saat x <= a, naik linear menuju 1.0 di antara a dan b, dan 1.0 saat x >= b.
    """
    if a >= b:
        raise ValueError("Parameter kurva bahu kanan harus memenuhi a < b.")
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    return _clamp_membership((x - a) / (b - a))


def _fuzzify_variable(
    value: float,
    params: Dict[str, Tuple[float, ...]],
) -> Dict[str, float]:
    """Menghitung derajat keanggotaan satu variabel pada himpunan sedikit, sedang, banyak."""
    return {
        "sedikit": membership_left(value, *params["sedikit"]),
        "sedang": membership_triangle(value, *params["sedang"]),
        "banyak": membership_right(value, *params["banyak"]),
    }


def fuzzify_permintaan(permintaan: float) -> Dict[str, float]:
    """Melakukan fuzzifikasi untuk variabel Permintaan."""
    return _fuzzify_variable(float(permintaan), PERMINTAAN_PARAMS)


def fuzzify_persediaan(persediaan: float) -> Dict[str, float]:
    """Melakukan fuzzifikasi untuk variabel Persediaan."""
    return _fuzzify_variable(float(persediaan), PERSEDIAAN_PARAMS)


def fuzzify_produksi(produksi: float) -> Dict[str, float]:
    """Melakukan fuzzifikasi untuk variabel Produksi."""
    return _fuzzify_variable(float(produksi), PRODUKSI_PARAMS)


def _validate_numeric_in_range(
    value: object,
    name: str,
    bounds: Tuple[float, float],
) -> float:
    """Memastikan input berupa angka valid (bukan boolean/NaN/inf) dan masuk rentang semesta."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"Input {name} harus berupa angka (int atau float), bukan {type(value).__name__}."
        )

    numeric_value = float(value)
    if not math.isfinite(numeric_value):
        raise ValueError(f"Input {name} tidak valid (bernilai NaN atau tak hingga).")

    min_val, max_val = bounds
    if numeric_value < min_val or numeric_value > max_val:
        raise ValueError(
            f"Input {name} ({numeric_value:g}) berada di luar rentang semesta "
            f"[{min_val:g}, {max_val:g}]."
        )

    return numeric_value


def validate_inputs(permintaan: object, persediaan: object) -> Tuple[float, float]:
    """Memvalidasi input Permintaan [98, 165] dan Persediaan [60, 90].

    Mengembalikan pasangan (permintaan, persediaan) bertipe float jika valid,
    atau memunculkan ValueError dengan pesan berbahasa Indonesia yang jelas.
    """
    valid_permintaan = _validate_numeric_in_range(
        permintaan, "Permintaan", UNIVERSE_PERMINTAAN
    )
    valid_persediaan = _validate_numeric_in_range(
        persediaan, "Persediaan", UNIVERSE_PERSEDIAAN
    )
    return valid_permintaan, valid_persediaan


def evaluate_rules(permintaan: float, persediaan: float) -> List[Dict[str, object]]:
    """Mengevaluasi 9 aturan fuzzy Mamdani dengan operator AND (minimum).

    Setiap item hasil berisi nomor aturan, label premis, label output,
    derajat keanggotaan masing-masing premis, dan nilai alpha-predikat.
    """
    valid_permintaan, valid_persediaan = validate_inputs(permintaan, persediaan)

    permintaan_mf = fuzzify_permintaan(valid_permintaan)
    persediaan_mf = fuzzify_persediaan(valid_persediaan)

    rule_results: List[Dict[str, object]] = []
    for rule_no, req_label, inv_label, prod_label in FUZZY_RULES:
        mu_req = permintaan_mf[req_label]
        mu_inv = persediaan_mf[inv_label]
        # Operator AND pada metode Mamdani menggunakan nilai minimum
        alpha = min(mu_req, mu_inv)
        rule_results.append(
            {
                "rule_no": rule_no,
                "permintaan": req_label,
                "persediaan": inv_label,
                "output": prod_label,
                "mu_permintaan": mu_req,
                "mu_persediaan": mu_inv,
                "alpha": alpha,
            }
        )

    return rule_results


def generate_production_grid(step: float = CENTROID_STEP) -> List[float]:
    """Membuat titik diskritisasi semesta Produksi [190, 260] dengan jarak step."""
    if step <= 0:
        raise ValueError("Langkah diskritisasi (step) harus lebih besar dari 0.")

    z_min, z_max = UNIVERSE_PRODUKSI
    num_steps = int(round((z_max - z_min) / step))
    return [round(z_min + i * step, 6) for i in range(num_steps + 1)]


def aggregate_rule_outputs(
    rule_results: List[Dict[str, object]],
    z_points: Optional[List[float]] = None,
) -> Tuple[List[float], List[float]]:
    """Melakukan implikasi (min) tiap aturan dan agregasi (max) antar aturan."""
    if not rule_results:
        raise ValueError("Daftar hasil aturan tidak boleh kosong untuk proses agregasi.")

    grid = z_points if z_points is not None else generate_production_grid()
    aggregated_mf: List[float] = []

    for z in grid:
        prod_mf = fuzzify_produksi(z)
        max_membership = 0.0

        for rule in rule_results:
            output_label = str(rule["output"])
            if output_label not in prod_mf:
                raise ValueError(f"Label output aturan tidak dikenal: {output_label}.")

            alpha = float(rule["alpha"])
            # Implikasi min: memotong kurva himpunan output setinggi alpha-predikat
            clipped = min(alpha, prod_mf[output_label])
            # Agregasi max: mengambil nilai maksimum dari seluruh aturan pada titik z
            if clipped > max_membership:
                max_membership = clipped

        aggregated_mf.append(_clamp_membership(max_membership))

    return grid, aggregated_mf


def defuzzify_centroid(
    rule_results: List[Dict[str, object]],
    step: float = CENTROID_STEP,
) -> float:
    """Menghitung nilai crisp produksi menggunakan metode defuzzifikasi Centroid."""
    grid = generate_production_grid(step=step)
    z_points, aggregated_mf = aggregate_rule_outputs(rule_results, z_points=grid)

    denominator = sum(aggregated_mf)
    if denominator <= 0.0:
        raise ValueError(
            "Luas daerah agregasi bernilai nol sehingga defuzzifikasi Centroid tidak dapat dihitung."
        )

    numerator = sum(z * mu for z, mu in zip(z_points, aggregated_mf))
    return numerator / denominator


def predict_production(permintaan: float, persediaan: float) -> float:
    """Menjalankan alur lengkap Mamdani dan mengembalikan jumlah produksi crisp."""
    rule_results = evaluate_rules(permintaan, persediaan)
    return defuzzify_centroid(rule_results)
