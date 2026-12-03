# Proposal Produk (Praktikum 11)

**Nama:** Dika Rizki Ananda  
**NIM:** 240306023  
**Program Studi / Mata Kuliah:** Modul 3 — Praktikum Logika Fuzzy (Praktikum 11–16)

---

## 1. Judul Proyek
**Sistem Penentuan Jumlah Produksi Roti Berbasis Logika Fuzzy**

---

## 2. Latar Belakang
Dalam industri pengolahan makanan seperti pabrik roti, perencanaan jumlah produksi harian merupakan keputusan operasional yang krusial. Jumlah produksi yang terlalu sedikit dibandingkan permintaan konsumen menyebabkan perusahaan kehilangan peluang penjualan dan menurunkan kepuasan pelanggan. Sebaliknya, jumlah produksi yang berlebihan ketika permintaan menurun dapat menyebabkan penumpukan persediaan, peningkatan biaya penyimpanan, serta risiko produk menjadi kedaluwarsa.

Mengacu pada penelitian Sahulata, Wattimanela, dan Noya Van Delsen (2020) pada studi kasus Pabrik Cinderela Bread House di Kota Ambon (produk roti tawar kotak), penentuan jumlah produksi sangat dipengaruhi oleh dua faktor utama yang bersifat dinamis setiap harinya, yaitu **jumlah permintaan** dan **jumlah persediaan**. Hubungan antara permintaan, persediaan, dan jumlah produksi sering kali mengandung ketidakpastian linguistik (seperti *sedikit*, *sedang*, dan *banyak*) yang sulit dimodelkan secara kaku dengan persamaan linear sederhana. Oleh karena itu, pendekatan **Fuzzy Inference System (FIS) tipe Mamdani** dipilih karena mampu memetakan variabel input dan output secara transparan melalui fungsi keanggotaan dan aturan berbasis pengetahuan (*rule base*).

Untuk memudahkan pengguna melakukan simulasi dan memahami proses inferensi secara langsung, sistem ini dirancang sebagai aplikasi web interaktif menggunakan bahasa pemrograman **Python** (implementasi manual mesin fuzzy Mamdani tanpa `scikit-fuzzy`) dan antarmuka **Streamlit**.

---

## 3. Rumusan Masalah
1. Bagaimana merancang dan mengimplementasikan **Fuzzy Inference System (FIS) tipe Mamdani** secara manual menggunakan bahasa Python untuk menentukan jumlah produksi roti berdasarkan jumlah permintaan dan jumlah persediaan?
2. Bagaimana menyusun mekanisme validasi input serta memvisualisasikan tahapan fuzzifikasi, aturan fuzzy aktif, agregasi, dan defuzzifikasi centroid dalam aplikasi web berbasis Streamlit?
3. Bagaimana mengevaluasi perilaku sistem pada data sampel jurnal dan skenario uji sistem secara objektif tanpa mengarang nilai aktual yang tidak tersedia pada jurnal?

---

## 4. Tujuan
1. Mengimplementasikan mesin inferensi logika fuzzy metode **Mamdani** (`AND` = `min`, implikasi = `min`, agregasi = `max`, defuzzifikasi = `centroid` dengan $\Delta z = 0.1$) dalam modul Python yang terstruktur dan mudah dipahami (`fuzzy_engine.py`).
2. Membangun aplikasi web interaktif berbasis **Streamlit** (`app.py`) untuk menerima input permintaan serta persediaan roti, menampilkan hasil prediksi produksi roti, serta menyajikan visualisasi fungsi keanggotaan, aturan aktif, agregasi, dan defuzzifikasi.
3. Menyediakan skrip evaluasi batch dan dokumentasi pengujian sistem yang jujur terhadap keterbatasan data sampel dari jurnal acuan.

---

## 5. Manfaat
1. **Bagi pengambil keputusan / usaha roti:** Membantu memberikan rekomendasi jumlah produksi roti harian secara cepat dan terukur berdasarkan kondisi permintaan dan persediaan.
2. **Bagi mahasiswa / pembelajar logika fuzzy:** Menjadi sarana pembelajaran langsung untuk memahami langkah perhitungan Mamdani (fuzzifikasi, inferensi, agregasi, dan defuzzifikasi centroid) secara transparan tanpa bergantung pada pustaka *black-box*.
3. **Bagi pengembangan sistem lanjutan:** Struktur kode yang memisahkan logika fuzzy (`fuzzy_engine.py`) dan antarmuka (`app.py`) memudahkan pengujian unit, pemeliharaan kode, dan pengembangan fitur berikutnya.

---

## 6. Variabel Input dan Output Fuzzy
Berdasarkan Tabel 1, Tabel 4, Gambar 6–8, dan Persamaan (2)–(10) pada jurnal acuan, sistem menggunakan dua variabel input dan satu variabel output dengan label himpunan fuzzy yang diseragamkan menjadi **`sedikit`**, **`sedang`**, dan **`banyak`**:

| Peran | Variabel | Simbol | Semesta Pembicaraan | Himpunan Fuzzy & Parameter Kurva |
| :--- | :--- | :---: | :---: | :--- |
| **Input 1** | Permintaan Roti | $x$ | `[98, 165]` | • `sedikit`: bahu kiri $\mu=1$ pada $x \le 120$, turun ke $0$ di $142$<br>• `sedang`: segitiga $(120, 142, 164)$<br>• `banyak`: bahu kanan $0$ hingga $142$, $\mu=1$ pada $x \ge 164$ |
| **Input 2** | Persediaan Roti | $y$ | `[60, 90]` | • `sedikit`: bahu kiri $\mu=1$ pada $y \le 69$, turun ke $0$ di $79$<br>• `sedang`: segitiga $(69, 79, 88)$ *(penyesuaian penyebut)*<br>• `banyak`: bahu kanan $0$ hingga $79$, $\mu=1$ pada $y \ge 88$ |
| **Output** | Jumlah Produksi Roti | $z$ | `[190, 260]` | • `sedikit`: bahu kiri $\mu=1$ pada $z \le 214$, turun ke $0$ di $237$<br>• `sedang`: segitiga $(214, 237, 259)$<br>• `banyak`: bahu kanan $0$ hingga $237$, $\mu=1$ pada $z \ge 259$ |

### Catatan Penyesuaian terhadap Jurnal
1. **Persamaan (6) Jurnal ($\mu_{\text{Sedang}}(y)$):** Pada interval $79 < y < 88$, teks jurnal mencetak penyebut `88 - 89` yang menghasilkan nilai negatif. Berdasarkan batas himpunan pada Tabel 4 (`[70–79]` dan `[80–88]`) serta Gambar 3 jurnal, implementasi sistem menyesuaikan penyebut menjadi `88 - 79` agar kurva segitiga valid pada rentang `[0, 1]`.
2. **Persamaan (10) Jurnal ($\mu_{\text{Banyak}}(z)$):** Notasi `237 << 259` pada teks jurnal dituliskan sebagai `237 < z < 259`.
3. **Semesta Pembicaraan & Label:** Dipilih semesta implementasi MATLAB pada jurnal (`[98, 165]`, `[60, 90]`, `[190, 260]`) karena mencakup seluruh domain data pada Tabel 3–4 dan sesuai dengan Rule Viewer (Gambar 10 jurnal). Label `kecil`/`besar` pada bagian tertentu di jurnal diseragamkan menjadi `sedikit`/`banyak`.

---

## 7. Metode Fuzzy Mamdani
Proses inferensi mengikuti 4 tahapan utama metode **Mamdani (`max-min`)**:

1. **Fuzzifikasi:**
   Mengubah nilai *crisp* input `Permintaan` ($x$) dan `Persediaan` ($y$) menjadi derajat keanggotaan $\mu \in [0, 1]$ pada masing-masing himpunan `sedikit`, `sedang`, dan `banyak`.

2. **Pembentukan dan Evaluasi Aturan Fuzzy (Operator `AND` = `min` & Implikasi = `min`):**
   Basis aturan terdiri dari $3^2 = 9$ aturan sesuai Tabel 5 dan Gambar 9 jurnal:
   - **R1:** IF Permintaan `sedikit` AND Persediaan `sedikit` THEN Produksi `sedikit`
   - **R2:** IF Permintaan `sedikit` AND Persediaan `sedang` THEN Produksi `sedikit`
   - **R3:** IF Permintaan `sedikit` AND Persediaan `banyak` THEN Produksi `sedikit`
   - **R4:** IF Permintaan `sedang` AND Persediaan `sedikit` THEN Produksi `banyak`
   - **R5:** IF Permintaan `sedang` AND Persediaan `sedang` THEN Produksi `sedang`
   - **R6:** IF Permintaan `sedang` AND Persediaan `banyak` THEN Produksi `sedang`
   - **R7:** IF Permintaan `banyak` AND Persediaan `sedikit` THEN Produksi `banyak`
   - **R8:** IF Permintaan `banyak` AND Persediaan `sedang` THEN Produksi `banyak`
   - **R9:** IF Permintaan `banyak` AND Persediaan `banyak` THEN Produksi `banyak`

   Nilai kekuatan aturan ($\alpha_k$) dihitung dengan $\alpha_k = \min(\mu_A(x), \mu_B(y))$, kemudian digunakan untuk memotong kurva keanggotaan output pada ketinggian $\alpha_k$: $\mu'_{C_k}(z) = \min(\alpha_k, \mu_{C_k}(z))$.

3. **Agregasi Aturan (`max`):**
   Seluruh kurva output terpotong dari 9 aturan digabungkan menjadi satu himpunan fuzzy hasil agregasi menggunakan operator maksimum:
   $$\mu_{\text{agg}}(z) = \max_{k=1}^{9} \mu'_{C_k}(z)$$

4. **Defuzzifikasi (`Centroid`):**
   Menghitung titik pusat luas daerah hasil agregasi pada semesta output `[190, 260]` menggunakan diskritisasi numerik dengan langkah $\Delta z = 0.1$ (701 titik):
   $$z^* = \frac{\sum_{i} z_i \, \mu_{\text{agg}}(z_i)}{\sum_{i} \mu_{\text{agg}}(z_i)}$$

---

## 8. Gambaran Alur Sistem

```text
[Input Pengguna: Permintaan (x), Persediaan (y)]
                     │
                     ▼
        [Validasi Rentang Semesta]
      (x in [98,165], y in [60,90])
          │                    │
     Tidak Valid             Valid
          │                    │
          ▼                    ▼
[Pesan Kesalahan]       [Fuzzifikasi Input]
                               │
                               ▼
              [Evaluasi 9 Aturan Mamdani (min)]
                               │
                               ▼
              [Implikasi (min) & Agregasi (max)]
                               │
                               ▼
            [Defuzzifikasi Centroid (Δz = 0.1)]
                               │
                               ▼
    [Output: Prediksi Produksi + Visualisasi & Penjelasan]
```

---

## 9. Referensi Jurnal yang Digunakan
- E. R. Y. Sahulata, H. J. Wattimanela, dan M. S. Noya Van Delsen. (2020). *"Penerapan Fuzzy Inference System Tipe Mamdani untuk Menentukan Jumlah Produksi Roti Berdasarkan Data Jumlah Permintaan dan Persediaan (Studi Kasus Pabrik Cinderela Bread House di Kota Ambon)"*. **BAREKENG: Jurnal Ilmu Matematika dan Terapan**, Vol. 14 No. 1, Hal. 079–090. DOI: `https://doi.org/10.30598/barekengvol14iss1pp079-090`.  
  Berkas lokal: [artikel jurnal untuk modul logika fuzzy.pdf](../references/jurnal/artikel%20jurnal%20untuk%20modul%20logika%20fuzzy.pdf).
