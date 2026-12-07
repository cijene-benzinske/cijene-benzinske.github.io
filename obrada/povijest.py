"""Povijest cijena voda po postaji.

  python obrada/povijest.py dodaj    # iz obrada/sirovo/*.json (fetch.py) spremi cijene tog dana
  python obrada/povijest.py izgradi  # od svih dana slozi site/povijest.json za stranicu

Dnevni zapis: obrada/povijest/dani/<datum>-<lanac>.json = {postaja: {redni broj vode: cijena}}.
Vode su iste kao na stranici (obrada/osnova/proizvodi.json, po barkodu); cijene su s povratnom
naknadom (INA-i se dodaje 0,10 EUR po boci za cjenike u kojima je nije iskazivala).
Na stranici: za svaku postaju i vodu nizovi [prvi dan, cijena, zadnji dan], nova stavka kad se cijena promijeni.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(ROOT, 'povijest', 'dani')
APP = os.path.join(os.path.dirname(ROOT), 'site')


def num(s):
    s = (s or '').strip().replace(' ', '')
    if ',' in s:
        s = s.replace('.', '').replace(',', '.')
    try:
        return float(s)
    except ValueError:
        return None


def dodaj():
    P = json.load(open(os.path.join(ROOT, 'osnova', 'proizvodi.json'), encoding='utf-8'))['proizvodi']
    bc2p = {b: i for i, p in enumerate(P) for b in (p[5] or '').split('/') if b}
    os.makedirs(DIR, exist_ok=True)
    for cid in ('ina', 'petrol', 'tifon'):
        path = os.path.join(ROOT, 'sirovo', cid + '.json')
        if not os.path.exists(path):
            continue
        d = json.load(open(path, encoding='utf-8'))
        naknada = cid == 'ina' and not d.get('s_naknadom')
        out = {}
        for s in d['stations']:
            pr = {}
            for bc, price, *_ in s['r']:
                i = bc2p.get(bc)
                p = num(price)
                if i is None or p is None or p < 0.2:
                    continue
                if naknada:
                    p += 0.10 * (P[i][4] or 1)
                p = round(p, 2)
                if i not in pr or p < pr[i]:
                    pr[i] = p
            if pr:
                out[s['n']] = pr
        if out:
            fn = os.path.join(DIR, '%s-%s.json' % (d['date'], cid))
            json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
            print('povijest:', d['date'], cid, len(out), 'postaja')


def izgradi():
    files = sorted(glob.glob(os.path.join(DIR, '*.json')))
    dani = sorted({os.path.basename(f)[:10] for f in files})
    di = {d: i for i, d in enumerate(dani)}
    cijene, imali = {}, {}
    for f in sorted(files, key=lambda f: os.path.basename(f)[:10]):
        dan, cid = os.path.basename(f)[:10], os.path.basename(f)[11:-5]
        i = di[dan]
        for st, pr in json.load(open(f, encoding='utf-8')).items():
            imali.setdefault(cid, {}).setdefault(st, set()).add(i)
            w = cijene.setdefault(cid, {}).setdefault(st, {})
            for pid, p in pr.items():
                s = w.setdefault(pid, [])
                if s and s[-1][1] == p:
                    s[-1][2] = i
                else:
                    s.append([i, p, i])
    out = {'dani': dani,
           'imali': {c: {st: ''.join('1' if i in ds else '0' for i in range(len(dani))) for st, ds in v.items()} for c, v in imali.items()},
           'cijene': cijene}
    json.dump(out, open(os.path.join(APP, 'povijest.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('povijest.json:', len(dani), 'dana', {c: len(v) for c, v in imali.items()}, os.path.getsize(os.path.join(APP, 'povijest.json')) // 1024, 'KB')


if __name__ == '__main__':
    {'dodaj': dodaj, 'izgradi': izgradi}[sys.argv[1]]()
