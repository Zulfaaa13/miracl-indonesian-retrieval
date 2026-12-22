"""Uji tahap Gemini untuk MIRACL. Hanya menggunakan pustaka standar Python."""
import argparse
import csv
import getpass
import http.client
import json
import math
import os
from pathlib import Path
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parent
MODEL = 'gemini-3.5-flash-lite'
METRICS = ('nDCG@10', 'MRR@10', 'Recall@100')
METHODS = ('BM25 + MiniLM tuned', 'BM25 + MiniLM + Gemini')


def rows(name):
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def show(label, scores):
    print(f'{label:<25}' + ''.join(f'{v:>12.4f}' for v in scores))


def header():
    print('Metode'.ljust(25) + ''.join(m.rjust(12) for m in METRICS))


def offline():
    print('\nARSIP | 20 kueri tersimpan | tanpa koneksi API')
    data = rows('hasil/gemini_sample_per_query.csv')
    ids = [r['query_id'] for r in rows('hasil/evaluation_query_ids.csv')]
    check(len(set(ids)) == len(ids) == 20 and len(data) == 40, 'Jumlah kueri tidak cocok.')
    expected = {r['method']: r for r in rows('recorded_gemini.csv')}
    groups = []
    header()
    for method in METHODS:
        scores = {r['query_id']: tuple(float(r[k]) for k in METRICS)
                  for r in data if r['method'] == method}
        check(set(scores) == set(ids), 'Pasangan kueri tidak lengkap.')
        means = [statistics.mean(col) for col in zip(*scores.values())]
        check(all(math.isclose(v, float(expected[method][k]), abs_tol=1e-9)
                  for k, v in zip(METRICS, means)), 'Rata-rata berbeda dari arsip.')
        show(method, means)
        groups.append(scores)
    a, b = groups
    diffs = [b[i][0] - a[i][0] for i in ids]
    up, down = sum(d > 1e-12 for d in diffs), sum(d < -1e-12 for d in diffs)
    print(f'nDCG@10: {up} naik, {20-up-down} tetap, {down} turun.')
    print('Rata-rata cocok dengan arsip Tabel 8. Tidak ada permintaan Gemini baru.')


def score(ids, rel):
    hits = [i for i, d in enumerate(ids[:10], 1) if rel.get(d, 0) > 0]
    known = {d for d, v in rel.items() if v > 0}
    ideal = sum(1 / math.log2(i + 1) for i in range(1, min(len(known), 10) + 1))
    dcg = sum(1 / math.log2(i + 1) for i in hits)
    return (dcg / ideal if ideal else 0, 1 / hits[0] if hits else 0,
            len(known.intersection(ids[:100])) / len(known) if known else 0)


def request(prompt, key):
    body = {'contents': [{'parts': [{'text': prompt}], 'role': 'user'}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json',
                                 'responseSchema': {'items': {'type': 'INTEGER'}, 'type': 'ARRAY'}}}
    conn = http.client.HTTPSConnection('generativelanguage.googleapis.com', timeout=65)
    try:
        conn.request('POST', '/v1beta/models/' + MODEL + ':generateContent',
                     body=json.dumps(body).encode(),
                     headers={'Content-Type': 'application/json', 'x-goog-api-key': key})
        response = conn.getresponse()
        if response.status != 200:
            return response.status, None
        obj = json.loads(response.read())
        parts = obj['candidates'][0]['content']['parts']
        order = json.loads(''.join(p.get('text', '') for p in parts if not p.get('thought')))
        check(type(order) is list and all(type(i) is int for i in order)
              and sorted(order) == list(range(10)), 'Urutan tidak valid.')
        return 200, order
    except (ValueError, KeyError, TypeError, IndexError, AttributeError):
        raise RuntimeError('Format permintaan atau respons tidak valid. Periksa kunci dan model.') from None
    except (OSError, http.client.HTTPException):
        return 0, None
    finally:
        conn.close()


def live():
    sample = json.loads((ROOT / 'hasil/kueri_128.json').read_text(encoding='utf8'))
    check(sample['model'] == MODEL and sample['qid'] == '128', 'Data uji tidak sesuai.')
    prompt = sample['prompt']
    payload = json.loads(prompt.split('\n', 1)[1])
    check([p['id'] for p in payload['passages']] == list(range(10)), 'Kandidat tidak lengkap.')
    ids, rel = sample['ids'], sample['rel']
    print('\nUJI LANGSUNG |', MODEL, '| ID 128 |', payload['query'])
    print('Kueri dan 10 kutipan Wikipedia akan dikirim ke Google. Periksa kuota dan biaya.')
    print('Kandidat BM25 + MiniLM berasal dari arsip. Maksimal 3 permintaan API.')
    key = os.getenv('GEMINI_API_KEY', '').strip()
    if not key:
        if not sys.stdin.isatty():
            raise RuntimeError('Gunakan terminal interaktif atau GEMINI_API_KEY.')
        key = getpass.getpass('Kunci Gemini (tersembunyi, Enter untuk batal): ').strip()
    if not key:
        raise RuntimeError('Dibatalkan tanpa mengirim permintaan.')
    if not key.isascii() or not key.isprintable() or ' ' in key:
        raise RuntimeError('Format kunci tidak sesuai.')
    for attempt in range(3):
        if attempt:
            delay = 15 * attempt
            print(f'Gangguan sementara. Mencoba lagi dalam {delay} detik.')
            time.sleep(delay)
        print(f'Permintaan {attempt+1}/3 ...', flush=True)
        status, order = request(prompt, key)
        print('HTTP ' + str(status) if status else 'Koneksi gagal.')
        if status == 200:
            after = [ids[i] for i in order] + ids[10:]
            print('Respons baru valid. ID dokumen pada sepuluh posisi teratas:')
            print('Sebelum:', ', '.join(ids[:10]))
            print('Sesudah:', ', '.join(after[:10]))
            header()
            show(METHODS[0], score(ids, rel))
            show(METHODS[1], score(after, rel))
            print('Hasil baru untuk satu kueri. Arsip 20 kueri tetap utuh.')
            return
        if status not in (0, 408, 500, 502, 503, 504):
            msg = {429: 'Periksa kuota proyek di AI Studio.', 404: 'Periksa ketersediaan model.'}
            raise RuntimeError(msg.get(status, 'Periksa kunci API dan akses model.'))
    raise RuntimeError('Layanan belum tersedia. Tidak ada skor Gemini baru.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', nargs='?', choices=['arsip', 'gemini'])
    mode = parser.parse_args().mode
    if not mode:
        print('MIRACL Indonesia | Uji hasil penelitian')
        print('1. Periksa Tabel 8 dari arsip 20 kueri (tanpa API)')
        print('2. Uji langsung Gemini pada satu kueri (perlu kunci API)')
        mode = {'1': 'arsip', '2': 'gemini', '': 'arsip'}.get(input('Pilih 1 atau 2 [1]: ').strip())
        check(mode, 'Pilih 1 atau 2.')
    (offline if mode == 'arsip' else live)()


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit('Dibatalkan.')
    except (ValueError, RuntimeError, OSError, KeyError) as exc:
        sys.exit('Uji dihentikan. ' + str(exc))
