# Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy — Paket Final Asesmen 3

**Nama:** Dika Rizki Ananda  
**NIM:** 240306023  
**Repository GitHub:** https://github.com/Dika251204/LOGIKA_FUZZY

---

## 1. Deskripsi Proyek
Paket aplikasi web mandiri berbasis **Python** dan **Streamlit** untuk menentukan jumlah produksi harian roti menggunakan **Fuzzy Inference System (FIS) tipe Mamdani** secara manual (tanpa `scikit-fuzzy`), mengacu pada studi kasus Pabrik Cinderela Bread House di Kota Ambon oleh Sahulata, Wattimanela, dan Noya Van Delsen (2020).

---

## 2. Fitur Utama Aplikasi
1. **Input Interaktif:** Menerima jumlah **Permintaan Roti** (`98 – 165`) dan **Persediaan Roti** (`60 – 90`).
2. **Validasi Input Ketat:** Menolak nilai non-angka, boolean, `NaN`, tak hingga, atau nilai di luar semesta dengan pesan kesalahan berbahasa Indonesia yang mudah dipahami.
3. **Hasil Prediksi Produksi:** Menampilkan rekomendasi jumlah produksi dalam nilai *crisp* (4 desimal) serta pembulatan bilangan bulat (unit).
4. **Transparansi Proses Fuzzy Mamdani:**
   - Tabel proses **fuzzifikasi** untuk kedua input.
   - Daftar **aturan fuzzy yang aktif** ($\alpha > 0$) beserta perhitungan nilai $\alpha$-predikat dan tabel lengkap 9 aturan.
   - Visualisasi daerah **agregasi (`max`)** dan titik **defuzzifikasi `centroid`**.
   - Grafik **fungsi keanggotaan** Permintaan, Persediaan, dan Produksi lengkap dengan garis penanda nilai input dan hasil prediksi.

---

## 3. Struktur Paket Final

```text
Asesmen3_240306023_Dika_Rizki_Ananda/
├── README.md
├── requirements.txt
├── data/
│   └── test_cases.csv
├── src/
│   ├── __init__.py
│   ├── fuzzy_engine.py
│   └── app.py
├── assets/
└── demo/
    └── link_video_demo.txt
```

- `src/__init__.py` & `src/fuzzy_engine.py`: Modul mesin inferensi Mamdani murni Python.
- `src/app.py`: Antarmuka web Streamlit yang memanggil fungsi dari `src/fuzzy_engine.py`.
- `data/test_cases.csv`: Dataset pengujian berisi 16 skenario (4 data sampel jurnal ber-nilai aktual dan 12 skenario uji sistem tanpa nilai aktual).
- `assets/`: Direktori penyimpanan tangkapan layar asli aplikasi (`screenshot_aplikasi.png`).
- `demo/link_video_demo.txt`: Catatan tautan video demo aplikasi.

---

## 4. Metode Fuzzy Mamdani
- **Variabel Input 1 — Permintaan ($x$):** semesta `[98, 165]`, himpunan `sedikit` $(120, 142)$, `sedang` $(120, 142, 164)$, `banyak` $(142, 164)$.
- **Variabel Input 2 — Persediaan ($y$):** semesta `[60, 90]`, himpunan `sedikit` $(69, 79)$, `sedang` $(69, 79, 88)$, `banyak` $(79, 88)$.
- **Variabel Output — Produksi ($z$):** semesta `[190, 260]`, himpunan `sedikit` $(214, 237)$, `sedang` $(214, 237, 259)$, `banyak` $(237, 259)$.
- **Operator & Inferensi:** 9 aturan `IF-AND-THEN`, operator `AND` = `min`, implikasi = `min`, agregasi = `max`, defuzzifikasi = `centroid` dengan diskritisasi $\Delta z = 0.1$ (701 titik).
- **Penyesuaian Jurnal:** Penyebut fungsi keanggotaan Persediaan `sedang` pada interval $79 < y < 88$ disesuaikan dari `88 - 89` (kesalahan cetak di Persamaan 6 jurnal) menjadi `88 - 79`, dan interval `237 << 259` pada Persamaan (10) dibaca sebagai `237 < z < 259`.

---

## 5. Petunjuk Instalasi
Pastikan **Python 3.10+** sudah terpasang, lalu jalankan perintah berikut dari dalam folder `Asesmen3_240306023_Dika_Rizki_Ananda/`:

```bash
pip install -r requirements.txt
```

---

## 6. Cara Menjalankan Aplikasi
Dari dalam folder `Asesmen3_240306023_Dika_Rizki_Ananda/`, jalankan:

```bash
streamlit run src/app.py
```

Aplikasi akan terbuka pada browser lokal (umumnya `http://localhost:8501`).

---

## 7. Cara Pengujian
1. **Pengujian Antarmuka (Black-Box) di Aplikasi Streamlit:**
   - Uji kasus valid dari `data/test_cases.csv`, misalnya `Permintaan = 141`, `Persediaan = 71` (menghasilkan `242.2648` / `242` unit).
   - Uji batas minimum `(98, 60)` dan batas maksimum `(165, 90)` serta nilai desimal seperti `(122.5, 66.5)`.
   - Uji input tidak valid di luar rentang (misalnya `Permintaan = 97.5` atau `Persediaan = 91`) untuk memastikan sistem menolak input dan menampilkan pesan kesalahan yang jelas.
2. **Pengujian Unit Test (dari root repository `sistem-produksi-roti-fuzzy/`):**
   ```bash
   python -m unittest discover -s tests -v
   ```
3. **Verifikasi Mandiri Paket Final (dari dalam folder `Asesmen3_240306023_Dika_Rizki_Ananda/`):**
   ```bash
   python -c "from src.fuzzy_engine import predict_production; print(round(predict_production(141, 71), 4))"
   ```
