# Pencarian teks bahasa Indonesia di MIRACL dengan BM25, MiniLM, dan E5

[![Buka di Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1X7D37RkkjnWKppOvTkb9lTpMhsKXbLmi?usp=sharing) **[Baca naskah (PDF)](journal/JIKI_Lecturer.pdf)** · [Unduh versi Word](journal/JIKI_Lecturer.docx) · [Lihat notebook](MIRACL_20_Query_Review.ipynb) · [Lihat hasil (CSV)](reported_metrics.csv)

*Combining BM25 with MiniLM and E5 for Indonesian Passage Retrieval on MIRACL* · Naskah penelitian

**Apakah pencarian membaik jika BM25 juga mempertimbangkan kemiripan makna?** Pada 20 kueri yang diuji, penggabungan skor BM25 dan E5-small menaikkan rata-rata nDCG@10 dari **0,4750** menjadi **0,7024**. Kedua metode menggunakan 100 kandidat yang sama untuk setiap kueri. Artinya, E5-small membantu menempatkan teks yang relevan lebih dekat ke urutan teratas.

[Hasil utama](#hasil-utama) · [Metode](#metode) · [Panduan Colab](#panduan-colab) · [Arsip eksperimen](#arsip-hasil-eksperimen)

## Hasil utama

Tabel berikut menggabungkan [skor pencarian](reported_metrics.csv) dan [waktu pemrosesan](recorded_latency.csv) dari Tabel 5 dan 7 dalam naskah. Angka menggunakan titik desimal seperti pada berkas CSV.

| Kode | Metode | nDCG@10 ↑ | MRR@10 ↑ | Recall@100 ↑ | Rata-rata ms/kueri ↓ |
|:--|:--|--:|--:|--:|--:|
| B | BM25 awal | 0.4714 | 0.4947 | 0.9367 | 11.11 |
| S | Kandidat B, diurutkan hanya dengan MiniLM | 0.4707 | 0.5396 | 0.9367 | 296.57 |
| T | BM25 setelah penyetelan | 0.4750 | 0.5026 | **0.9533** | **8.57** |
| M | BM25 setelah penyetelan + MiniLM | 0.5678 | 0.6028 | **0.9533** | 295.23 |
| E | BM25 setelah penyetelan + E5-small | **0.7024** | **0.7750** | **0.9533** | 443.36 |

**Cara membaca tabel.** nDCG@10 memberi nilai lebih tinggi jika teks relevan muncul lebih awal dalam sepuluh hasil teratas. MRR@10 berfokus pada posisi hasil relevan pertama. Recall@100 mengukur proporsi teks relevan yang masuk ke dalam 100 kandidat.

E5-small memberi hasil terbaik dalam sampel ini, tetapi membutuhkan rata-rata 443,36 ms per kueri. BM25 setelah penyetelan paling cepat dengan 8,57 ms per kueri. Waktu ini diukur pada sesi eksperimen dan dapat berubah pada perangkat lain.

### Berapa kueri yang membaik?

[Perbandingan berpasangan](recorded_paired.csv) menggunakan **BM25 awal (B)** sebagai acuan untuk setiap kueri. Selisih berikut berbeda dari perbandingan dengan BM25 setelah penyetelan (T) di atas.

| Metode | Membaik | Tetap | Menurun | Δ nDCG@10 | Interval bootstrap 95% |
|:--|--:|--:|--:|--:|:--|
| M · BM25 + MiniLM | 10 | 6 | 4 | +0.0964 | [−0.0153, 0.1995] |
| E · BM25 + E5-small | 12 | 8 | 0 | +0.2310 | [0.1235, 0.3571] |

Interval MiniLM mencakup nol, sehingga arah perubahan rata-ratanya masih belum pasti. Studi ini hanya mencakup **20 dari 960 kueri pengembangan**. Kinerja E5-small pada seluruh set pengembangan masih perlu diuji.

## Metode

Indeks MIRACL memuat **1.446.315 potongan teks Wikipedia bahasa Indonesia**. Peneliti memilih parameter pada 240 kueri latih, lalu membandingkan kelima metode pada sampel kueri pengembangan yang sama (*seed* 42).

```mermaid
flowchart TD
    Q["Kueri bahasa Indonesia"] --> B["BM25 awal · 100 kandidat"]
    Q --> T["BM25 setelah penyetelan · 100 kandidat"]
    B --> A["B · Skor BM25 awal"]
    B --> S["S · Skor MiniLM saja"]
    T --> C["T · Skor BM25 hasil penyetelan"]
    T --> M["M · BM25 + MiniLM"]
    T --> E["E · BM25 + E5-small"]
    style E fill:#dcfce7,stroke:#15803d,color:#14532d
```

BM25 menilai kecocokan kata. MiniLM dan E5-small menilai kedekatan makna antara kueri dan teks. Untuk metode M dan E, skor kedua komponen dinormalisasi ke rentang 0–1 per kueri sebelum digabungkan.

| Pengaturan terpilih | Panjang masukan | Bobot BM25 | Bobot semantik |
|:--|--:|--:|--:|
| [MiniLM](recorded_fusion_grid.csv) | 128 token | 50% | 50% |
| [E5-small](recorded_fusion_grid.csv) | 256 token | 30% | 70% |

[Kombinasi BM25 terpilih](recorded_bm25_grid.csv) adalah `k1 = 1.2` dan `b = 0.2`. Untuk melihat pengaruh penggabungan skor, bandingkan T, M, dan E. Metode S menggunakan kandidat dari B dan mengabaikan skor BM25 saat mengurutkan ulang.

## Panduan Colab

1. **[Buka Google Colab](https://colab.research.google.com/drive/1X7D37RkkjnWKppOvTkb9lTpMhsKXbLmi?usp=sharing)** lalu pilih **File → Save a copy in Drive** untuk mencoba perubahan di salinan sendiri. Jika tautan Drive meminta izin, [buka notebook GitHub langsung di Colab](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/MIRACL_20_Query_Review.ipynb).
2. Pilih **Runtime → Change runtime type → GPU**. Gunakan sesi baru dengan Python 3.12 atau lebih baru. Sediakan ruang untuk indeks Lucene dan kedua model.
3. Di sel kode pertama, pilih jumlah kueri dari tabel di bawah. Biarkan `GEMINI_MAX_CALLS = 0` untuk menjalankan kelima metode tanpa API Gemini.
4. Tinjau sel instalasi dan pemuatan data. Notebook memasang Java 21 serta pustaka Python. Opsi `trust_remote_code=True` menjalankan skrip pemuatan data MIRACL. Jika autentikasi diperlukan, simpan `HF_TOKEN` di **Secrets**.
5. Jalankan sel secara berurutan. Setelah sel terakhir selesai, simpan arsip ZIP dari unduhan atau panel **Files** sebelum sesi berakhir.

| Tujuan | Pengaturan | Hasil yang diperiksa |
|:--|:--|:--|
| Mencoba alur kerja | `EVAL_N = 4` | Periksa peringkat empat kueri. Penyetelan pada 240 kueri latih tetap berjalan. |
| Mengulang studi | `EVAL_N = 20` | Buka `MIRACL_Trial_20_Results.zip` dan bandingkan dengan Tabel 5. |
| Memperluas evaluasi | `EVAL_N = 960` | Gunakan seluruh set pengembangan. Siapkan waktu komputasi lebih lama. |

**Coba telusuri satu kueri.** Buka `per_query_metrics.csv`, pilih kueri dengan selisih nDCG@10 terbesar antara T dan E, lalu cari ID yang sama di `rankings.csv`. Periksa teks mana yang masuk atau keluar dari sepuluh besar setelah E5-small mengurutkan ulang kandidat.

### Memeriksa hasil eksperimen ulang

Ekstrak arsip hasil, lalu buka `dashboard.html`. Bandingkan `table_retrieval_metrics.csv` dengan tabel di atas. Urutan kelima metode di notebook sama dengan urutan pada tabel. Jika hasil berbeda, periksa berkas berikut.

- `run_summary.json` memuat konfigurasi eksperimen dan versi perangkat lunak.
- `evaluation_query_ids.csv` memuat ID kueri yang dievaluasi.
- `per_query_metrics.csv` memuat nilai metrik untuk setiap kueri.
- `rankings.csv` memuat urutan hasil pencarian.

Waktu pemrosesan dapat berbeda menurut perangkat keras dan kondisi sesi.

Arsip eksperimen awal hanya memuat ringkasan. Berkas peringkat per kueri yang dihasilkan notebook berasal dari sesi yang baru dijalankan.

<details>
<summary>Alternatif untuk pengguna VS Code</summary>

Buka folder repositori di VS Code dan pasang [ekstensi Google Colab](https://marketplace.visualstudio.com/items?itemName=Google.colab). Buka notebook, pilih **Select Kernel → Colab**, masuk ke akun Google, lalu pilih sesi dengan GPU. Pastikan GPU tersedia sebelum mengunduh data.

Untuk mengakses **Secrets** dan mengunduh arsip hasil dengan mudah, gunakan Colab di peramban. Jika ingin menjalankan notebook dengan Python di komputer sendiri, sesuaikan terlebih dahulu langkah instalasi, lokasi berkas, serta cara mengunggah dan mengunduh berkas.

</details>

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

