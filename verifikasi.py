"""Verifikasi arsip eksperimen MIRACL tanpa GPU atau kunci API."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
METRIK = ["nDCG@10", "MRR@10", "Recall@100"]


def baca(nama):
    return pd.read_csv(ROOT / nama, dtype={"query_id": str, "docid": str})


def periksa():
    ids = baca("hasil/evaluation_query_ids.csv").query_id.tolist()
    assert len(set(ids)) == len(ids) == 20
    latih = baca("hasil/tuning_query_ids.csv").query_id
    assert latih.nunique() == 240 and not set(ids).intersection(latih)
    awal = baca("hasil/baseline_960.csv")
    assert awal.query_id.nunique() == 960 and set(ids) <= set(awal.query_id)
    skor = baca("hasil/gemini_sample_per_query.csv")
    lokal = baca("hasil/per_query_metrics.csv")
    urutan = baca("hasil/gemini_sample_rankings.csv").sort_values("rank")
    kandidat = baca("hasil/rankings.csv").sort_values("rank")
    acuan = baca("recorded_gemini.csv").set_index("method")
    sebelum, sesudah = acuan.index
    assert len(skor) == 40 and set(skor.query_id) == set(ids)
    assert len(lokal) == 100 and set(lokal.query_id) == set(ids)
    for q in ids:
        bagian = urutan[urutan.query_id == q]
        asal = kandidat[(kandidat.query_id == q) & (kandidat.method == sebelum)]
        a = bagian[bagian.method == sebelum]
        b = bagian[bagian.method == sesudah]
        assert a.docid.tolist() == asal.docid.tolist()
        assert sorted(a.docid[:10]) == sorted(b.docid[:10])
        assert a.docid.tolist()[10:] == b.docid.tolist()[10:]
        for g in (a, b):
            assert dict(zip(g.docid, g.relevance)) == dict(zip(asal.docid, asal.relevance))
            hit = np.flatnonzero(g.relevance.to_numpy()[:10])
            mrr = 1 / (hit[0] + 1) if len(hit) else 0
            baris = skor[(skor.query_id == q) & (skor.method == g.method.iloc[0])]
            assert len(baris) == 1
            np.testing.assert_allclose(baris["MRR@10"], mrr)
        nilai = skor[skor.query_id == q].set_index("method")
        np.testing.assert_allclose(nilai.loc[sebelum, METRIK],
            lokal[(lokal.query_id == q) & (lokal.method == sebelum)][METRIK].iloc[0])
        np.testing.assert_allclose(nilai.loc[sebelum, "Recall@100"], nilai.loc[sesudah, "Recall@100"])
    rerata = skor.groupby("method")[METRIK].mean().loc[acuan.index]
    np.testing.assert_allclose(rerata, acuan[METRIK])
    data = skor.pivot(index="query_id", columns="method", values="nDCG@10").loc[ids]
    delta = (data[sesudah] - data[sebelum]).to_numpy()
    sampel = np.random.default_rng(42).choice(delta, (2000, 20)).mean(axis=1)
    interval = np.quantile(sampel, [0.025, 0.975])
    np.testing.assert_array_equal(interval.round(4), [-0.0734, 0.1217])
    riwayat = json.loads((ROOT / "hasil/percobaan.json").read_text(encoding="utf8"))
    assert len(riwayat) == 25 and sum(x["http"] == 503 for x in riwayat) == 5
    assert {x["query_id"] for x in riwayat if x["http"] == 200} == set(ids)
    print(rerata.round(4).to_string())
    print("Selisih rata-rata nDCG@10", round(delta.mean(), 4))
    print("Interval bootstrap 95%", interval.round(4))
    print("Pemeriksaan selesai untuk 20 pasangan.")


if __name__ == "__main__":
    periksa()
