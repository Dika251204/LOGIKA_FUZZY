# Ringkasan Evaluasi Batch — Praktikum 12

**Nama:** Dika Rizki Ananda  
**NIM:** 240306023  

## 1. Sumber Data dan Pemisahan Skenario
- Total baris dataset (`test_cases.csv`): **16 baris**.
- **Data Sampel Jurnal (`sampel_jurnal`):** **4 baris** (`J01`–`J04`), diambil langsung dari Tabel 2 dan Tabel 6 jurnal Sahulata dkk. (2020) yang memuat nilai produksi aktual pabrik dan nilai prediksi MATLAB jurnal.
- **Skenario Pengujian Sistem (`skenario_uji_sistem`):** **12 baris** (`U01`–`U12`), berisi uji batas semesta, puncak 9 aturan, dan titik transisi **tanpa nilai aktual pabrik**.

## 2. Hasil Evaluasi Akurasi (Hanya pada 4 Sampel Jurnal dengan Nilai Aktual Valid)
- **MAE (Prediksi Crisp vs Aktual):** `5.1392`
- **RMSE (Prediksi Crisp vs Aktual):** `5.5020`
- **MAE (Prediksi Bulat vs Aktual):** `5.0000`
- **RMSE (Prediksi Bulat vs Aktual):** `5.3385`
- **Rata-rata Selisih Absolut terhadap MATLAB Jurnal:** `0.1563`

## 3. Rincian Sampel Jurnal
| ID | Tanggal | Permintaan | Persediaan | Produksi Aktual | MATLAB Jurnal | Prediksi Python (Crisp) | Prediksi Bulat | Error Absolut (Crisp) |
|:--:|:-------:|:----------:|:----------:|:---------------:|:-------------:|:-----------------------:|:--------------:|:---------------------:|
| J01 | 02-06-18 | 141 | 71 | 234 | 242 | 242.2648 | 242 | 8.2648 |
| J02 | 04-06-18 | 122 | 66 | 214 | 211 | 211.0341 | 211 | 2.9659 |
| J03 | 30-08-18 | 126 | 68 | 211 | 216 | 216.1614 | 216 | 5.1614 |
| J04 | 31-08-18 | 161 | 61 | 248 | 252 | 252.1649 | 252 | 4.1649 |

## 4. Keterbatasan Dataset
1. Artikel jurnal menyebut 75 data random (Juni–Agustus 2018), tetapi **71 baris (No. 3–73) tidak dicetak** dalam jurnal sehingga tidak tersedia secara lengkap.
2. Oleh karena itu, MAE dan RMSE pada evaluasi ini **hanya dihitung pada 4 baris sampel jurnal** (`n = 4`), bukan mewakili keseluruhan 75 baris data.
3. Untuk 12 skenario pengujian tambahan (`U01`–`U12`), nilai produksi aktual sengaja dikosongkan agar tidak mengarang data fiktif; skenario tersebut dipakai untuk memverifikasi perilaku aturan aktif dan rentang output `[190, 260]`.
