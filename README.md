# Penggabungan BM25 dengan MiniLM dan E5 untuk Temu Kembali Teks Bahasa Indonesia pada MIRACL

Apakah pemeringkatan ulang berdasarkan kemiripan makna dapat meningkatkan relevansi sepuluh hasil teratas BM25? Studi pendahuluan ini membandingkan lima metode pada 20 kueri bahasa Indonesia dari 960 kueri dalam set pengembangan MIRACL. Indeks pencarian mencakup 1.446.315 potongan teks Wikipedia Indonesia.

Parameter dipilih menggunakan 240 kueri latih. Pemilihan sampel menggunakan nilai awal bilangan acak (*seed*) 42. Pada 20 kueri yang diuji, **BM25 yang dipadukan dengan E5-small memperoleh rata-rata nDCG@10 tertinggi, yaitu 0,7024**. Hasil ini belum menggambarkan kinerja pada seluruh set pengembangan.

## Menjalankan eksperimen di Google Colab

1. Unduh [MIRACL_20_Query_Review.ipynb](MIRACL_20_Query_Review.ipynb) melalui tombol **Download raw file** di GitHub.
2. Buka [Google Colab](https://colab.research.google.com/), pilih **File → Upload notebook**, lalu pilih berkas yang sudah diunduh.
3. Gunakan sesi baru dengan GPU dan Python 3.12 atau lebih baru. Sel penyiapan akan memasang Java 21 dan pustaka Python. Pastikan ruang penyimpanan cukup untuk indeks Lucene dan kedua model.
4. Periksa sel penyiapan dan pemuatan data sebelum menjalankannya. Pengaturan `trust_remote_code=True` mengizinkan eksekusi skrip pemuatan data MIRACL. Jika perlu autentikasi, tambahkan `HF_TOKEN` melalui menu **Secrets** di Colab.
5. Jalankan sel secara berurutan. Untuk membandingkan lima metode tanpa memanggil API Gemini, pertahankan `EVAL_N = 20` dan `GEMINI_MAX_CALLS = 0`.
6. Sel terakhir akan memulai pengunduhan `MIRACL_Trial_20_Results.zip`. Jika unduhan terblokir, unduh berkas tersebut dari panel **Files** di Colab sebelum sesi berakhir.

### Menggunakan VS Code dengan Colab

Buka folder repositori di VS Code dan pasang [ekstensi Google Colab](https://marketplace.visualstudio.com/items?itemName=Google.colab). Buka notebook, pilih **Select Kernel → Colab**, masuk ke akun Google, lalu pilih sesi dengan GPU. Pastikan GPU tersedia sebelum mengunduh data.

Untuk mengakses **Secrets** dan mengunduh arsip hasil dengan mudah, gunakan Colab di peramban. Jika ingin menjalankan notebook dengan Python di komputer sendiri, sesuaikan terlebih dahulu langkah instalasi, lokasi berkas, serta cara mengunggah dan mengunduh berkas.

## Hasil evaluasi pada 20 kueri

Tabel ini dan [reported_metrics.csv](reported_metrics.csv) memuat hasil eksperimen awal yang dilaporkan pada Tabel 5 artikel. Angka menggunakan titik desimal agar mudah dibandingkan dengan berkas CSV.

| Metode | nDCG@10 | MRR@10 | Recall@100 |
|---|---:|---:|---:|
| BM25 awal | 0.4714 | 0.4947 | 0.9367 |
| BM25 awal dengan pemeringkatan ulang oleh MiniLM | 0.4707 | 0.5396 | 0.9367 |
| BM25 setelah penyetelan parameter | 0.4750 | 0.5026 | 0.9533 |
| BM25 setelah penyetelan + MiniLM | 0.5678 | 0.6028 | 0.9533 |
| BM25 setelah penyetelan + E5-small | 0.7024 | 0.7750 | 0.9533 |

MiniLM dan E5-small mengurutkan ulang 100 kandidat yang sama dari BM25 setelah penyetelan. Urutan hasil dapat berubah, tetapi cakupan kandidat tetap sama. Karena itu, ketiga metode tersebut memiliki nilai Recall@100 yang sama.

Arsip asli tidak menyertakan daftar peringkat setiap kueri untuk kelima metode. Berkas Gemini hanya mencakup satu kueri yang berhasil diproses.

### Memeriksa hasil eksperimen ulang

Ekstrak arsip hasil, lalu buka `dashboard.html`. Bandingkan `table_retrieval_metrics.csv` dengan tabel di atas. Urutan kelima metode di notebook sama dengan urutan pada tabel. Jika hasil berbeda, periksa berkas berikut.

- `run_summary.json` memuat konfigurasi eksperimen dan versi perangkat lunak.
- `evaluation_query_ids.csv` memuat ID kueri yang dievaluasi.
- `per_query_metrics.csv` memuat nilai metrik untuk setiap kueri.
- `rankings.csv` memuat urutan hasil pencarian.

Waktu pemrosesan dapat berbeda menurut perangkat keras dan kondisi sesi.

## Eksperimen tambahan dengan Gemini

Pada eksperimen awal, Gemini hanya berhasil memproses satu kueri. Hasilnya disajikan terpisah dari perbandingan lima metode.

Untuk mengaktifkan pemeringkatan ulang dengan Gemini, periksa ketersediaan model, kuota, dan biaya API. Tambahkan `GEMINI_API_KEY` ke **Secrets** di Colab, berikan akses kepada notebook, lalu atur `GEMINI_MAX_CALLS` sesuai batas panggilan yang diinginkan sebelum menjalankan eksperimen.

Setiap panggilan API mengirim kueri dan teks kandidat ke Google. Jangan unggah kunci API, berkas cache, atau arsip hasil mentah ke repositori.

## Arsip hasil eksperimen

Berkas CSV mempertahankan jumlah angka desimal yang ditampilkan pada tabel keluaran notebook asli. Label *awal* menunjukkan pengaturan awal dan *tuned* menunjukkan pengaturan hasil penyetelan. Kode B, S, T, M, dan E mengikuti urutan metode dalam [reported_metrics.csv](reported_metrics.csv).

| Berkas | Isi |
|---|---|
| [recorded_bm25_grid.csv](recorded_bm25_grid.csv) | Hasil pengujian 20 konfigurasi BM25 pada data latih |
| [recorded_fusion_grid.csv](recorded_fusion_grid.csv) | Hasil pengujian 55 kombinasi model, panjang masukan, dan bobot penggabungan skor |
| [recorded_paired.csv](recorded_paired.csv) | Selisih nDCG@10 terhadap BM25 awal untuk kueri yang sama, interval *bootstrap*, serta jumlah kueri yang membaik, tetap, atau memburuk |
| [recorded_latency.csv](recorded_latency.csv) | Rata-rata, median, dan persentil ke-95 waktu pemrosesan dalam milidetik |
| [recorded_gemini.csv](recorded_gemini.csv) | Nilai metrik sebelum dan sesudah pemeringkatan ulang oleh Gemini |
| [recorded_gemini_case.csv](recorded_gemini_case.csv) | Kueri yang berhasil diproses Gemini dan perubahan skornya |
| [recorded_gemini_time.csv](recorded_gemini_time.csv) | Waktu respons API dalam milidetik |

Selisih skor Gemini dibulatkan secara terpisah. Hasil pengurangan dua skor yang ditampilkan dapat berbeda sebesar 0.0001 dari selisih yang tercatat.

Pengukuran waktu untuk MiniLM yang hanya menggunakan skor semantik berakhir sebelum pengurutan. Pada metode penggabungan skor, waktu pengurutan ikut dihitung. Perbedaan waktu yang kecil perlu ditafsirkan dengan hati-hati.

## Eksperimen awal pada 960 kueri

Eksperimen yang dibahas di bagian Pendahuluan artikel ini mendasari pemilihan metode untuk studi 20 kueri. Angka berikut berasal dari tampilan hasil yang tersimpan dalam `MIRACL_BM25_MiniLM_Gemini_Tables.ipynb`. Repositori ini hanya menyertakan notebook untuk studi 20 kueri.

| Metode awal | nDCG@10 | MRR@10 | Recall@100 |
|---|---:|---:|---:|
| BM25 awal | 0.4486 | 0.5306 | 0.9041 |
| BM25 awal dengan pemeringkatan ulang oleh MiniLM | 0.3886 | 0.4638 | 0.9041 |

Setelah pemeringkatan ulang, nDCG@10 meningkat pada 341 kueri, tetap pada 178 kueri, dan menurun pada 441 kueri. Sebanyak 20 kueri yang digunakan dalam studi pendahuluan merupakan bagian dari 960 kueri tersebut.

## Versi model

Notebook menggunakan ID revisi Hugging Face berikut agar eksperimen ulang memuat berkas model yang sama. Kedua ID sudah tercantum dalam kode.

| Model | Repositori | ID revisi |
|---|---|---|
| MiniLM | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` |
| E5-small | intfloat/multilingual-e5-small | `614241f622f53c4eeff9890bdc4f31cfecc418b3` |

## Sumber data dan model

- [Artikel MIRACL](https://aclanthology.org/2023.tacl-1.63/) dan [kumpulan kueri beserta penilaian relevansi](https://huggingface.co/datasets/miracl/miracl)
- [Indeks MIRACL untuk Pyserini](https://castorini.github.io/pyserini/2cr/miracl.html)
- [MiniLM multibahasa](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) dan [E5-small multibahasa](https://huggingface.co/intfloat/multilingual-e5-small)
