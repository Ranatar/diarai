"""Пары «более раннее значение → более позднее» из записей drift/shift списка Quettamin,
по глоссам Eldamo (page-id). Слепо: без форм, языков и периодов. ext/tmp/obr_dreyf.txt + ключ."""
import json, random
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
ORD = {'eq': 0, 'en': 0, 'g': 0, 'ep': 0, 'mq': 1, 'n': 1, 'ilk': 1, 'mp': 1, 'q': 2, 's': 2, 'p': 2}
E = json.load(open(ROOT + 'inbox/quettamin/app/graph_unexpected.json'))['entries']
W = {}
for w in ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml').iter('word'):
    if w.get('page-id'): W[w.get('page-id')] = (w.get('l'), w.get('v'), w.get('gloss') or '')
pairs = []
for i, x in enumerate(E):
    if x['kind'] not in ('drift', 'shift'): continue
    ws = [W[p] for p in x['ids'] if p in W and W[p][0] in ORD and W[p][2]]
    if len(ws) < 2: continue
    ws.sort(key=lambda w: ORD[w[0]])
    a, b = ws[0], ws[-1]
    if ORD[a[0]] == ORD[b[0]] or a[2] == b[2]: continue
    pairs.append((i, a, b))
random.seed(20261129); random.shuffle(pairs)
with open(ROOT + 'ext/tmp/obr_dreyf_klyuch.tsv', 'w') as k, open(ROOT + 'ext/tmp/obr_dreyf.txt', 'w') as s:
    for n, (i, a, b) in enumerate(pairs, 1):
        k.write(f'{n}\t{i}\t{a[0]}\t{a[1]}\t{b[0]}\t{b[1]}\n')
        s.write(f'{n}. older: “{a[2]}”  →  newer: “{b[2]}”\n')
print(len(pairs))
import collections; print(collections.Counter((a[0][0:1] if a[0] not in ('eq','g','en','ep') else 'E', ORD[b[0]]) for _, a, b in pairs))
