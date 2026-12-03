# Dokumentasi Aplikasi â€” Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy (Praktikum 14)

**Nama:** Dika Rizki Ananda  
**NIM:** 240306023  
**Repository GitHub:** https://github.com/Dika251204/LOGIKA_FUZZY

---

## 1. Cara Instalasi
1. Pastikan **Python 3.10+** sudah terpasang pada sistem (diuji pada `Python 3.13.15`).
2. Masuk ke direktori utama proyek:
   ```bash
   cd sistem-produksi-roti-fuzzy
   ```
3. *(Opsional)* Buat dan aktifkan virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   ```
4. Pasang dependensi Python yang diperlukan (`streamlit`, `numpy`, `pandas`, `matplotlib`; tanpa `scikit-fuzzy`):
   ```bash
   pip install -r MODUL_3/Asesmen3_240306023_Dika_Rizki_Ananda/requirements.txt
   ```

---

## 2. Cara Menjalankan Aplikasi
Dari root folder proyek (`sistem-produksi-roti-fuzzy/`), jalankan perintah:
```bash
streamlit run MODUL_3/src/app.py
```
Setelah server Streamlit aktif, buka alamat lokal yang ditampilkan pada terminal (umumnya `http://localhost:8501`) di browser.

---

## 3. Cara Menggunakan Aplikasi
1. Buka aplikasi web Streamlit pada browser.
2. Pada panel utama, isi dua kolom input numerik:
   - **Jumlah Permintaan Roti (98 â€“ 165)**
   - **Jumlah Persediaan Roti (60 â€“ 90)**
3. Klik tombol **Prediksi Jumlah Produksi**.
4. Aplikasi akan menampilkan secara berturut-turut:
   - Ringkasan metrik **Permintaan**, **Persediaan**, **Produksi Fuzzy (Crisp)**, dan **Rekomendasi Produksi (Bulat)** dalam satuan unit.
   - **Proses Fuzzifikasi Input** (derajat keanggotaan `Sedikit`, `Sedang`, dan `Banyak`).
   - **Aturan Fuzzy yang Aktif & Nilai Î±-Predikat** beserta tabel lengkap evaluasi 9 aturan.
   - **Proses Agregasi (max) dan Defuzzifikasi Centroid** beserta grafik daerah agregasi dan garis vertikal titik Centroid ($z^*$).
   - **Visualisasi Fungsi Keanggotaan** untuk Permintaan, Persediaan, dan Produksi lengkap dengan garis penanda nilai input dan hasil prediksi.

---

## 4. Penjelasan Input dan Output

| Peran | Nama Variabel | Simbol | Rentang Semesta | Tipe / Satuan | Keterangan |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Input 1** | Permintaan Roti | $x$ | `[98, 165]` | Numerik (int/float) | Jumlah permintaan roti harian. |
| **Input 2** | Persediaan Roti | $y$ | `[60, 90]` | Numerik (int/float) | Jumlah stok persediaan roti harian. |
| **Output** | Jumlah Produksi Roti | $z$ | `[190, 260]` | Numerik crisp & bulat | Rekomendasi jumlah roti yang diproduksi (disajikan 4 desimal *crisp* serta pembulatan bilangan bulat terdekat). |

---

## 5. Penjelasan Metode Fuzzy
Sistem menggunakan **Fuzzy Inference System (FIS) tipe Mamdani (`max-min`)** yang diimplementasikan secara manual di [fuzzy_engine.py](file:///D:/MODUL_3/sistem-produksi-roti-fuzzy/MODUL_3/src/fuzzy_engine.py) tanpa menggunakan `scikit-fuzzy`:

1. **Himpunan Fuzzy & Kurva Keanggotaan (`sedikit`, `sedang`, `banyak`):**
   - **Permintaan ($x \in [98, 165]$):** `sedikit` bahu kiri $(120, 142)$, `sedang` segitiga $(120, 142, 164)$, `banyak` bahu kanan $(142, 164)$.
   - **Persediaan ($y \in [60, 90]$):** `sedikit` bahu kiri $(69, 79)$, `sedang` segitiga $(69, 79, 88)$, `banyak` bahu kanan $(79, 88)$.
   - **Produksi ($z \in [190, 260]$):** `sedikit` bahu kiri $(214, 237)$, `sedang` segitiga $(214, 237, 259)$, `banyak` bahu kanan $(237, 259)$.
2. **Penyesuaian Implementasi terhadap Jurnal Sahulata dkk. (2020):**
   - Pada Persamaan (6) jurnal ($\mu_{\text{sedang}}(y)$ untuk $79 < y < 88$), teks jurnal mencetak penyebut `88 - 89` yang menghasilkan nilai negatif. Berdasarkan batas himpunan Tabel 4 dan Gambar 3 jurnal, penyebut disesuaikan menjadi `88 - 79`.
   - Pada Persamaan (10) jurnal, penulisan `237 << 259` dibaca sebagai `237 < z < 259`.
3. **Basis 9 Aturan & Operator `AND` (`min`):**
   - Evaluasi 9 aturan `IF Permintaan ... AND Persediaan ... THEN Produksi ...` dengan $\alpha_k = \min(\mu_{\text{Permintaan}}, \mu_{\text{Persediaan}})$.
4. **Implikasi (`min`) & Agregasi (`max`):**
   - Kurva output setiap aturan dipotong setinggi $\alpha_k$, lalu seluruh aturan digabungkan menggunakan nilai maksimum ($\max$) pada setiap titik $z$.
5. **Defuzzifikasi (`centroid`):**
   - Titik pusat dihitung secara numerik pada semesta `[190, 260]` dengan diskritisasi $\Delta z = 0.1$ (701 titik):
     $$z^* = \frac{\sum z_i \mu_{\text{agg}}(z_i)}{\sum \mu_{\text{agg}}(z_i)}$$

---

## 6. Hasil Pengujian Black-Box (16 Kasus Uji)

Pengujian dilakukan terhadap aplikasi `MODUL_3/src/app.py` (verifikasi langsung melalui Streamlit oleh pengguna serta eksekusi terprogram terhadap seluruh alur fungsi `app.py` dan `fuzzy_engine.py` pada 16 skenario berikut):

| No | Skenario Uji | Input (`Permintaan`, `Persediaan`) | Hasil yang Diharapkan | Hasil Aktual | Status |
| :-: | :--- | :---: | :--- | :--- | :---: |
| `BB-01` | Input valid sampel jurnal No. 1 | `(141, 71)` | Prediksi di `[190, 260]`, mendekati output MATLAB jurnal (`242`), aturan aktif `R1, R2, R4, R5` | Status `VALID`, crisp `242.2648`, bulat `242` unit, aturan aktif `['R1', 'R2', 'R4', 'R5']`, seluruh tabel & 4 grafik terbentuk | **Lulus** |
| `BB-02` | Input valid sampel jurnal No. 2 | `(122, 66)` | Prediksi di `[190, 260]`, mendekati output MATLAB jurnal (`211`), aturan aktif `R1, R4` | Status `VALID`, crisp `211.0341`, bulat `211` unit, aturan aktif `['R1', 'R4']` | **Lulus** |
| `BB-03` | Input valid sampel jurnal No. 74 | `(126, 68)` | Prediksi di `[190, 260]`, mendekati output MATLAB jurnal (`216`), aturan aktif `R1, R4` | Status `VALID`, crisp `216.1614`, bulat `216` unit, aturan aktif `['R1', 'R4']` | **Lulus** |
| `BB-04` | Input valid sampel jurnal No. 75 | `(161, 61)` | Prediksi di `[190, 260]`, mendekati output MATLAB jurnal (`252`), aturan aktif `R4, R7` | Status `VALID`, crisp `252.1649`, bulat `252` unit, aturan aktif `['R4', 'R7']` | **Lulus** |
| `BB-05` | Batas minimum kedua input | `(98, 60)` | Diterima; hanya `R1` aktif (`sedikit` & `sedikit` â†’ `sedikit`) | Status `VALID`, crisp `208.3450`, bulat `208` unit, aturan aktif `['R1']` | **Lulus** |
| `BB-06` | Batas maksimum kedua input | `(165, 90)` | Diterima; hanya `R9` aktif (`banyak` & `banyak` â†’ `banyak`) | Status `VALID`, crisp `252.3515`, bulat `252` unit, aturan aktif `['R9']` | **Lulus** |
| `BB-07` | Batas minimum permintaan & maksimum persediaan | `(98, 90)` | Diterima; hanya `R3` aktif (`sedikit` & `banyak` â†’ `sedikit`) | Status `VALID`, crisp `208.3450`, bulat `208` unit, aturan aktif `['R3']` | **Lulus** |
| `BB-08` | Batas maksimum permintaan & minimum persediaan | `(165, 60)` | Diterima; hanya `R7` aktif (`banyak` & `sedikit` â†’ `banyak`) | Status `VALID`, crisp `252.3515`, bulat `252` unit, aturan aktif `['R7']` | **Lulus** |
| `BB-09` | Input desimal valid di tengah rentang | `(122.5, 66.5)` | Diterima dan menghasilkan prediksi kontinu & bulat valid | Status `VALID`, crisp `211.6881`, bulat `212` unit, aturan aktif `['R1', 'R4']` | **Lulus** |
| `BB-10` | Input desimal valid mendekati batas atas | `(153.25, 83.5)` | Diterima; mengaktifkan kombinasi 4 aturan di area `sedang`â€“`banyak` | Status `VALID`, crisp `239.8037`, bulat `240` unit, aturan aktif `['R5', 'R6', 'R8', 'R9']` | **Lulus** |
| `BB-11` | Input tidak valid: Permintaan di bawah minimum | `(97.5, 70)` | Ditolak dengan pesan validasi Permintaan `[98, 165]` | Status `DITOLAK`: `Validasi input gagal: Input Permintaan (97.5) berada di luar rentang semesta [98, 165].` | **Lulus** |
| `BB-12` | Input tidak valid: Permintaan di atas maksimum | `(165.1, 70)` | Ditolak dengan pesan validasi Permintaan `[98, 165]` | Status `DITOLAK`: `Validasi input gagal: Input Permintaan (165.1) berada di luar rentang semesta [98, 165].` | **Lulus** |
| `BB-13` | Input tidak valid: Persediaan di bawah minimum | `(120, 59.9)` | Ditolak dengan pesan validasi Persediaan `[60, 90]` | Status `DITOLAK`: `Validasi input gagal: Input Persediaan (59.9) berada di luar rentang semesta [60, 90].` | **Lulus** |
| `BB-14` | Input tidak valid: Persediaan di atas maksimum | `(120, 90.5)` | Ditolak dengan pesan validasi Persediaan `[60, 90]` | Status `DITOLAK`: `Validasi input gagal: Input Persediaan (90.5) berada di luar rentang semesta [60, 90].` | **Lulus** |
| `BB-15` | Input tidak valid: Nilai teks / bukan angka | `("abc", 70)` | Ditolak dengan pesan bahwa input harus berupa angka | Status `DITOLAK`: `Validasi input gagal: Input Permintaan harus berupa angka (int atau float), bukan str.` | **Lulus** |
| `BB-16` | Input tidak valid: Nilai `NaN` | `(NaN, 70)` | Ditolak dengan pesan bahwa input `NaN` / tak hingga tidak valid | Status `DITOLAK`: `Validasi input gagal: Input Permintaan tidak valid (bernilai NaN atau tak hingga).` | **Lulus** |

Selain pengujian black-box di atas, seluruh **13 unit test** pada `tests/test_fuzzy_engine.py` dan `tests/test_input_validation.py` juga dijalankan kembali dengan hasil **13/13 lulus (`OK`)**.**Catatan Metode Pengujian:**

Pengujian dilakukan melalui kombinasi pemeriksaan aplikasi Streamlit secara langsung oleh pengguna dan pengujian terprogram terhadap alur validasi serta perhitungan fuzzy. Pengujian otomatis melalui HTTP lokal mengalami kendala koneksi pada lingkungan terminal terisolasi. Oleh karena itu, hasil pengujian 16 kasus digunakan untuk memverifikasi logika input, validasi, dan keluaran sistem, bukan sebagai klaim bahwa seluruh interaksi antarmuka telah diuji secara otomatis.


---

## 7. Validasi Input dan Penanganan Error
Validasi input dilakukan secara terpusat oleh `validate_inputs()` di `fuzzy_engine.py` dan ditangani di `app.py` menggunakan blok `try ... except ValueError`:
- **Tipe Data:** Menolak nilai non-numerik (seperti `None`, string, atau `bool`), serta menolak `NaN` dan `Â±inf`.
- **Rentang Semesta:** Menolak `Permintaan < 98` atau `Permintaan > 165`, serta `Persediaan < 60` atau `Persediaan > 90`.
- **Respons Antarmuka:** Ketika terjadi `ValueError`, aplikasi menampilkan kotak pesan kesalahan (`st.error`) yang menjelaskan alasan dan batas rentang yang benar, disertai kotak peringatan (`st.warning`), serta tetap menampilkan grafik fungsi keanggotaan referensi agar aplikasi tidak mengalami *crash*.

---

## 8. Keterbatasan Sistem
1. **Keterbatasan Rentang Semesta:** Model hanya berlaku untuk domain studi kasus jurnal (`Permintaan [98, 165]` dan `Persediaan [60, 90]`). Input di luar rentang ditolak alih-alih diekstrapolasi.
2. **Keterbatasan Dataset Jurnal:** Dari 75 baris data yang disebut dalam artikel Sahulata dkk. (2020), hanya 4 baris (`No. 1, 2, 74, 75`) yang dicetak lengkap, sehingga perbandingan akurasi terhadap data aktual hanya dapat diverifikasi pada 4 baris sampel tersebut.
3. **Parameter Statis:** Titik batas kurva keanggotaan dan 9 aturan fuzzy bersifat statis mengikuti acuan jurnal dan belum mendukung perubahan aturan secara dinamis lewat antarmuka.
4. **Domain Produk Tunggal:** Model disusun berdasarkan studi kasus produksi harian **roti tawar kotak** di Pabrik Cinderela Bread House Ambon tanpa membedakan varian rasa atau ukuran kemasan lain.

