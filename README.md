# Pencarian teks bahasa Indonesia di MIRACL dengan BM25, MiniLM, dan E5

[**Uji satu kueri di Colab**](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/Uji_Dosen.ipynb) · [**Eksperimen lengkap di Colab**](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/MIRACL_20_Query_Review.ipynb) · [Artikel PDF](Jurnal/JIKI_Lecturer.pdf) · [Artikel Word](Jurnal/JIKI_Lecturer.docx)

*Combining BM25 with MiniLM and E5 for Indonesian Passage Retrieval on MIRACL* · Naskah penelitian

**Apakah pencarian membaik jika BM25 juga mempertimbangkan kemiripan makna?** Pada 20 kueri yang diuji, penggabungan skor BM25 dan E5-small menaikkan rata-rata nDCG@10 dari **0,4750** menjadi **0,7024**. Kedua metode memakai kandidat yang sama, yaitu 100 untuk masing-masing dari 19 kueri dan 75 untuk kueri 1041. Artinya, E5-small membantu menempatkan teks yang relevan lebih dekat ke urutan teratas.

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

### Pemeringkatan ulang dengan Gemini

Anggaran API membatasi percobaan pada 20 dari 960 kueri pengembangan. Gemini 3.5 Flash-Lite mengurutkan ulang sepuluh kandidat teratas metode M pada **20 kueri yang sama**. Penilaian relevansi tidak dikirim ke model.

| Tabel 8 · 20 pasangan | nDCG@10 | MRR@10 | Recall@100 |
|:--|--:|--:|--:|
| BM25 + MiniLM | 0.5678 | 0.6028 | 0.9533 |
| BM25 + MiniLM + Gemini | 0.5955 | 0.7017 | 0.9533 |

Nilai nDCG@10 naik pada 8 kueri, tetap pada 8 kueri dan turun pada 4 kueri. Rata-rata selisih sebesar +0,0277 memiliki interval bootstrap 95% [−0,0734, 0,1217]. Interval ini mencakup nol, sehingga manfaatnya pada kueri lain masih belum pasti.

Dari 25 permintaan, 20 menghasilkan peringkat valid dan 5 mengalami gangguan sementara (HTTP 503). Rata-rata waktu respons yang berhasil adalah 4,19 detik, di luar waktu pencarian, permintaan gagal dan jeda percobaan ulang.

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
    Q["Kueri bahasa Indonesia"] --> B["BM25 awal · hingga 100 kandidat"]
    Q --> T["BM25 setelah penyetelan · hingga 100 kandidat"]
    B --> A["B · Skor BM25 awal"]
    B --> S["S · Skor MiniLM saja"]
    T --> C["T · Skor BM25 hasil penyetelan"]
    T --> M["M · BM25 + MiniLM"]
    T --> E["E · BM25 + E5-small"]
    M --> G["Gemini 3.5 Flash-Lite · 10 teratas"]
    style E fill:#dcfce7,stroke:#15803d,color:#14532d
```

BM25 menilai kecocokan kata. MiniLM dan E5-small menilai kedekatan makna antara kueri dan teks. Untuk metode M dan E, skor kedua komponen dinormalisasi ke rentang 0–1 per kueri sebelum digabungkan.

| Pengaturan terpilih | Panjang masukan | Bobot BM25 | Bobot semantik |
|:--|--:|--:|--:|
| [MiniLM](recorded_fusion_grid.csv) | 128 token | 50% | 50% |
| [E5-small](recorded_fusion_grid.csv) | 256 token | 30% | 70% |

[Kombinasi BM25 terpilih](recorded_bm25_grid.csv) adalah `k1 = 1.2` dan `b = 0.2`. Untuk melihat pengaruh penggabungan skor, bandingkan T, M, dan E. Metode S menggunakan kandidat dari B dan mengabaikan skor BM25 saat mengurutkan ulang.

## Panduan Colab

**Uji dosen.** [Buka Uji_Dosen.ipynb](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/Uji_Dosen.ipynb). Gunakan CPU dan jalankan semua sel. Notebook menggunakan kandidat tersimpan untuk kueri 128 dan meminta satu peringkat baru dari Gemini. Jika terjadi gangguan sementara, tersedia hingga tiga percobaan. Skor satu kueri tidak mewakili Tabel 8.

**Akses Gemini.** Sebelum menjalankan Gemini, simpan kunci sendiri sebagai `GEMINI_API_KEY` di Colab Secrets dan aktifkan akses notebook. Periksa kuota dan biaya proyek. Jangan memasukkan kunci ke kode atau mengunggahnya ke GitHub. Kueri dan sepuluh kutipan Wikipedia akan dikirim ke Google. Respons dapat berubah saat eksperimen diulang.

**Eksperimen lengkap.** [Buka notebook penelitian](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/MIRACL_20_Query_Review.ipynb) dengan GPU T4 dan Python 3.12 atau lebih baru. Sel awal memasang Java 21 dan pustaka Python. Tinjau skrip data MIRACL sebelum menjalankan `trust_remote_code=True`. Untuk evaluasi lokal tanpa API, cukup jalankan sampai bagian 5. Bagian 6 opsional dan menguji dua metode awal pada 960 kueri.

Pada bagian 7, pilih `RISET_20` untuk sampel artikel, `RISET_10` untuk sepuluh kueri awal atau `UJI_DOSEN` untuk satu kueri baru. Batas awal per eksekusi adalah 20 permintaan dan 15 menit untuk memulai permintaan. Jika belum selesai, jalankan ulang hanya sel terakhir dalam sesi yang sama. Untuk memulihkan hasil setelah sesi berakhir, jalankan kembali bagian lokal lalu aktifkan `PULIHKAN_ZIP` dan unggah ZIP hasil terbaru dari eksperimen yang sama. Simpan ZIP sebelum menutup sesi.

[Tautan Drive versi sebelumnya](https://colab.research.google.com/drive/1X7D37RkkjnWKppOvTkb9lTpMhsKXbLmi?usp=sharing) disertakan sebagai arsip. Gunakan tautan Colab dari GitHub di atas untuk versi terbaru.

## Arsip hasil eksperimen

- [Ringkasan Gemini](recorded_gemini.csv), [perubahan tiap kueri](recorded_gemini_case.csv) dan [waktu respons dalam milidetik](recorded_gemini_time.csv).
- [Skor berpasangan](hasil/gemini_sample_per_query.csv), [peringkat sebelum dan sesudah](hasil/gemini_sample_rankings.csv), [respons valid](hasil/gemini_audit.csv) dan [riwayat permintaan](hasil/percobaan.json).
- [Skor lokal](hasil/per_query_metrics.csv), [peringkat lokal](hasil/rankings.csv), [ID penyetelan](hasil/tuning_query_ids.csv) dan [ID evaluasi](hasil/evaluation_query_ids.csv).
- [Periksa hasil tanpa API](verifikasi.py) dengan Python, NumPy dan pandas. Jalankan `python verifikasi.py` dari folder repositori. Skrip memeriksa kandidat, hasil per kueri, dan interval bootstrap.

Waktu lokal berasal dari eksperimen awal. Pemeringkatan lokal pada uji ulang cocok untuk seluruh 100 daftar. Pengukuran MiniLM semantik berhenti sebelum pengurutan, sedangkan metode fusi menyertakan pengurutan.

## Eksperimen awal pada 960 kueri

[Skor per kueri](hasil/baseline_960.csv) berasal dari eksperimen awal yang dibahas dalam Pendahuluan. Hanya dua metode awal yang diuji pada keseluruhan 960 kueri.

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

