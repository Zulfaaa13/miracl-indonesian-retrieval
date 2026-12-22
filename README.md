# Pencarian teks bahasa Indonesia di MIRACL

*Combining BM25 with MiniLM and E5 for Indonesian Passage Retrieval on MIRACL*

[![Buka eksperimen lengkap di Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1WJPQXo0N7rviD98D0jeLgtWXyoT_XP5j?usp=sharing) · [Lihat notebook](MIRACL_20_Query_Review.ipynb) · [Lihat hasil (CSV)](reported_metrics.csv)

**Seberapa besar manfaat menambahkan kemiripan makna ke skor BM25?** Pada 20 kueri yang sama, penggabungan BM25 dengan E5-small menghasilkan nDCG@10 tertinggi, yakni **0,7024**, dibandingkan dengan **0,4750** untuk BM25 setelah penyetelan. Pada jalur MiniLM, Gemini menaikkan skor rata-rata dari **0,5678** menjadi **0,5955**.

[Hasil utama](#hasil-utama) · [Gemini](#pemeringkatan-ulang-dengan-gemini) · [Metode](#metode) · [Panduan Colab](#panduan-colab) · [Arsip eksperimen](#arsip-hasil-eksperimen)

**[Unduh ZIP lengkap](https://github.com/Zulfaaa13/miracl-indonesian-retrieval/archive/refs/heads/main.zip)** · [Panduan Windows dan VS Code](#uji-lokal) · [Uji singkat di Colab](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/Uji_Dosen.ipynb)

## Uji lokal

Untuk mencoba tahap Gemini, gunakan Python 3.10 atau lebih baru. Uji ini tidak membutuhkan GPU, Colab, pengunduhan indeks, atau instalasi pustaka tambahan.

1. Unduh dan ekstrak seluruh ZIP. Pertahankan folder `hasil` di samping `uji.py`.
2. Di **Windows**, klik dua kali `Mulai_Windows.cmd`. Di **VS Code**, pilih **File → Open Folder**, buka folder berisi `uji.py`, lalu jalankan `python uji.py` di **Terminal → New Terminal**. Di macOS atau Linux gunakan `python3 uji.py`.
3. Tekan **1** untuk memeriksa hasil tersimpan atau **2** untuk meminta peringkat baru dari Gemini.

| Pilihan | Perintah langsung | Hasil |
|:--|:--|:--|
| 1 · Tanpa internet | `python uji.py arsip` | Menghitung ulang rata-rata dari 20 pasangan skor tersimpan dan membandingkannya dengan Tabel 8. |
| 2 · Gemini langsung | `python uji.py gemini` | Mengirim kueri 128 dan sepuluh kutipan Wikipedia ke Gemini 3.5 Flash-Lite, lalu menampilkan urutan dan skor sebelum dan sesudah. |

Untuk pilihan 2, gunakan kunci dari [Google AI Studio](https://aistudio.google.com/apikey). Masukkan saat diminta di terminal. Masukan disembunyikan dan program tidak menyimpan kunci. Jika `GEMINI_API_KEY` sudah tersedia di lingkungan, program langsung menggunakannya. Periksa kuota dan biaya sebelum menjalankan. Jika layanan terganggu, program mencoba hingga tiga kali.

[Kandidat kueri 128](hasil/kueri_128.json) berasal dari eksperimen BM25 dan MiniLM yang tersimpan. Label relevansi hanya dipakai untuk menghitung skor secara lokal. Respons baru dapat berbeda dari arsip. Untuk menjalankan pencarian dan penyetelan dari awal, ikuti [panduan Colab](#panduan-colab).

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

### Pemeringkatan ulang dengan Gemini

Anggaran API membatasi percobaan pada 20 dari 960 kueri pengembangan. Gemini 3.5 Flash-Lite mengurutkan ulang sepuluh kandidat teratas metode M pada **20 kueri yang sama**. Penilaian relevansi tidak dikirim ke model.

| Tabel 8 · 20 pasangan | nDCG@10 | MRR@10 | Recall@100 |
|:--|--:|--:|--:|
| BM25 + MiniLM | 0.5678 | 0.6028 | 0.9533 |
| BM25 + MiniLM + Gemini | 0.5955 | 0.7017 | 0.9533 |

Nilai nDCG@10 naik pada 8 kueri, tetap pada 8 kueri dan turun pada 4 kueri. Rata-rata selisih sebesar +0,0277 memiliki interval bootstrap 95% [−0,0734, 0,1217]. Interval ini mencakup nol, sehingga manfaatnya pada kueri lain masih belum pasti.

Dari 25 permintaan, 20 menghasilkan peringkat valid dan 5 mengalami gangguan sementara (HTTP 503). Rata-rata waktu respons yang berhasil adalah 4,19 detik, di luar waktu pencarian, permintaan gagal dan jeda percobaan ulang.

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

Untuk 19 kueri, BM25 menemukan 100 kandidat per kueri. Untuk kueri 1041, BM25 menemukan 75 kandidat. Ketiga metode T, M, dan E menggunakan himpunan kandidat yang sama pada setiap kueri.

## Panduan Colab

| Tujuan | Buka di Colab | Kebutuhan |
|:--|:--|:--|
| Mencoba Gemini pada kueri 128 | [Uji satu kueri](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/Uji_Dosen.ipynb) | CPU dan kunci Gemini |
| Mengulang lima metode lokal | [Eksperimen lengkap](https://colab.research.google.com/drive/1WJPQXo0N7rviD98D0jeLgtWXyoT_XP5j?usp=sharing) · bagian 1–5 | GPU T4, tanpa kunci Gemini |
| Memeriksa dua metode awal pada 960 kueri | [Eksperimen lengkap](https://colab.research.google.com/drive/1WJPQXo0N7rviD98D0jeLgtWXyoT_XP5j?usp=sharing) · bagian 6 | GPU T4, aktifkan `UJI_960` |
| Mengulang perbandingan Gemini pada 20 kueri | [Eksperimen lengkap](https://colab.research.google.com/drive/1WJPQXo0N7rviD98D0jeLgtWXyoT_XP5j?usp=sharing) · bagian 7 | Hasil bagian 1–5 dan kunci Gemini |

1. **[Buka Google Colab](https://colab.research.google.com/drive/1WJPQXo0N7rviD98D0jeLgtWXyoT_XP5j?usp=sharing)** lalu pilih **File → Save a copy in Drive**. Jika tautan Drive meminta izin, [buka salinan GitHub di Colab](https://colab.research.google.com/github/Zulfaaa13/miracl-indonesian-retrieval/blob/main/MIRACL_20_Query_Review.ipynb).
2. Untuk eksperimen lengkap, pilih **Runtime → Change runtime type → T4 GPU**. Gunakan Python 3.12 atau lebih baru. Tinjau sel instalasi Java 21 dan pustaka Python. Opsi `trust_remote_code=True` menjalankan skrip pemuatan data MIRACL.
3. Jika menggunakan Gemini, tambahkan `GEMINI_API_KEY` di **Secrets** dan aktifkan **Notebook access**. Periksa kuota serta biaya proyek. Setiap permintaan mengirim satu kueri dan sepuluh kutipan Wikipedia ke Google. Jangan menuliskan kunci di dalam kode.
4. Jalankan sel secara berurutan sampai bagian yang diperlukan. Untuk hasil yang sebanding dengan Tabel 8, pilih `RISET_20` dan pastikan status akhir menunjukkan **20/20**. Simpan ZIP sebelum sesi berakhir.

<details>
<summary><strong>Mode Gemini dan cara melanjutkan eksperimen yang terhenti</strong></summary>

| Mode | Kueri | Cara kerja |
|:--|--:|:--|
| `UJI_DOSEN` | 1 | Meminta peringkat baru untuk kueri 128 secara terpisah. |
| `RISET_10` | 10 | Menguji sepuluh kueri pertama sesuai urutan sampel. |
| `RISET_20` | 20 | Menguji seluruh sampel dan memakai kembali respons valid yang sudah tersimpan. |

Batas awal untuk mode penelitian adalah 20 permintaan baru dan 15 menit untuk memulai permintaan per eksekusi. Percobaan ulang juga dihitung. Jika sesi masih aktif, jalankan ulang hanya sel terakhir. Jika sesi sudah berakhir, jalankan kembali bagian 1–5, aktifkan `PULIHKAN_ZIP` lalu unggah ZIP terbaru dari eksperimen yang sama.

Respons baru dapat berbeda dari hasil arsip. Bandingkan metode pada kueri yang sama dan laporkan jumlah pasangan valid.

</details>

## Arsip hasil eksperimen

| Data | Berkas |
|:--|:--|
| Sampel MIRACL | [240 kueri latih](hasil/tuning_query_ids.csv) · [20 kueri evaluasi](hasil/evaluation_query_ids.csv) |
| Penyetelan | [BM25](recorded_bm25_grid.csv) · [MiniLM dan E5-small](recorded_fusion_grid.csv) |
| Evaluasi lokal | [Ringkasan](reported_metrics.csv) · [Skor per kueri](hasil/per_query_metrics.csv) · [Peringkat](hasil/rankings.csv) |
| Perbandingan lokal | [Selisih berpasangan](recorded_paired.csv) · [Latensi](recorded_latency.csv) |
| Gemini | [Ringkasan](recorded_gemini.csv) · [Perubahan per kueri](recorded_gemini_case.csv) · [Skor berpasangan](hasil/gemini_sample_per_query.csv) · [Peringkat](hasil/gemini_sample_rankings.csv) |
| Permintaan API | [Waktu respons](recorded_gemini_time.csv) · [Respons valid](hasil/gemini_audit.csv) · [Riwayat permintaan](hasil/percobaan.json) |

### Verifikasi tanpa API

Unduh repositori dan buka terminal di folder utama. [Skrip verifikasi](verifikasi.py) memeriksa kandidat, skor berpasangan dan interval bootstrap untuk 20 kueri.

```bash
python -m pip install numpy pandas
python verifikasi.py
```

Waktu lokal berasal dari eksperimen awal. Seluruh 100 daftar peringkat lokal cocok pada uji ulang. Pengukuran MiniLM semantik berhenti sebelum pengurutan, sedangkan pengukuran metode fusi mencakup pengurutan.

## Eksperimen awal pada 960 kueri

[Skor per kueri](hasil/baseline_960.csv) berasal dari eksperimen awal yang dibahas dalam Pendahuluan. Hanya dua metode awal yang diuji pada keseluruhan 960 kueri.

| Metode awal | nDCG@10 | MRR@10 | Recall@100 |
|---|---:|---:|---:|
| BM25 awal | 0.4486 | 0.5306 | 0.9041 |
| BM25 awal dengan pemeringkatan ulang oleh MiniLM | 0.3886 | 0.4638 | 0.9041 |

Setelah pemeringkatan ulang, nDCG@10 meningkat pada 341 kueri, tetap pada 178 kueri, dan menurun pada 441 kueri. Sebanyak 20 kueri yang digunakan dalam studi pendahuluan merupakan bagian dari 960 kueri tersebut.

<details>
<summary><strong>Versi model dan sumber data</strong></summary>

### Versi model

Model pemeringkatan ulang yang digunakan adalah `gemini-3.5-flash-lite` dengan suhu 0. Notebook menggunakan ID revisi Hugging Face berikut agar eksperimen ulang memuat berkas model yang sama. Kedua ID sudah tercantum dalam kode.

| Model | Repositori | ID revisi |
|---|---|---|
| MiniLM | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | `e8f8c211226b894fcb81acc59f3b34ba3efd5f42` |
| E5-small | intfloat/multilingual-e5-small | `614241f622f53c4eeff9890bdc4f31cfecc418b3` |

### Sumber data dan model

- [Artikel MIRACL](https://aclanthology.org/2023.tacl-1.63/) dan [kumpulan kueri beserta penilaian relevansi](https://huggingface.co/datasets/miracl/miracl)
- [Indeks MIRACL untuk Pyserini](https://castorini.github.io/pyserini/2cr/miracl.html)
- [MiniLM multibahasa](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) dan [E5-small multibahasa](https://huggingface.co/intfloat/multilingual-e5-small)

</details>
