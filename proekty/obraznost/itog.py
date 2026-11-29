"""Сводка слепой разметки: согласие A/B, доли по периодам, перестановочный тест."""
import collections, random, sys, os
TAG = os.environ.get('TAG', '')
STRAT = os.environ.get('STRAT', '')  # '', 'name', 'common'
ROOT = '/home/diarai/diarai/ext/tmp/'
rows = [l.rstrip('\n').split('\t') for l in open(ROOT + 'obr_klyuch' + TAG + '.tsv')]
key = {int(r[0]): r[1] for r in rows}
src = {int(r[0]): (r[5] if len(r) > 7 else '') for r in rows}
isname = {int(r[0]): (len(r) > 7 and 'name' in r[6]) for r in rows}
if os.environ.get('BYSRC'):
    key = {i: key[i] + ':' + src[i] for i in key}
def load(f):
    d = {}
    for l in open(ROOT + f):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 5 and p[0].strip().isdigit(): d[int(p[0])] = (p[1:5] + [p[5] if len(p) > 6 else ''])[:5]
    return d
A, B = load('obr_razm' + TAG + '_A.tsv'), load('obr_razm' + TAG + '_B.tsv')
ids = sorted(set(A) & set(B))
if STRAT: ids = [i for i in ids if isname[i] == (STRAT == 'name')]
who = {int(r[0]): (r[7] if len(r) > 8 else 'T') for r in rows}
if os.environ.get('WHO'): ids = [i for i in ids if who[i] == os.environ['WHO']]
if os.environ.get('BYSRC'):
    cnt = collections.Counter(key[i] for i in ids)
    PERS = sorted(k for k in cnt if cnt[k] >= int(os.environ.get('MINCELL', '15')))
    ids = [i for i in ids if key[i] in PERS]
else:
    PERS = list('EML')
print('размечено A', len(A), 'B', len(B), 'общих', len(ids))
for j, name in enumerate(['rel', 'src', 'tgt', 'dir', 'img']):
    agree = sum(A[i][j] == B[i][j] for i in ids)
    ca, cb = collections.Counter(A[i][j] for i in ids), collections.Counter(B[i][j] for i in ids)
    pe = sum(ca[k] * cb[k] for k in ca) / len(ids) ** 2
    po = agree / len(ids)
    print(f'{name}: совпало {agree}/{len(ids)}  каппа Коэна {(po - pe) / (1 - pe):.2f}')
def fig(r): return r in ('MET', 'MTN')
def test(lab, feat):
    # только где оба согласны
    xs = [(key[i], feat(A[i])) for i in ids if feat(A[i]) == feat(B[i])]
    per = collections.defaultdict(lambda: [0, 0])
    for p, f in xs: per[p][0] += 1; per[p][1] += bool(f)
    print(lab, {p: f'{per[p][1]}/{per[p][0]}' for p in PERS})
    def stat(pairs):
        c = collections.defaultdict(lambda: [0, 0])
        for p, f in pairs: c[p][0] += 1; c[p][1] += bool(f)
        r = [c[p][1] / c[p][0] for p in PERS if c[p][0]]
        return max(r) - min(r)
    s0 = stat(xs); labels = [p for p, _ in xs]; fs = [f for _, f in xs]
    random.seed(1); k = 0
    for _ in range(10000):
        random.shuffle(labels)
        k += stat(list(zip(labels, fs))) >= s0
    print(f'   размах {s0:.2f}, p≈{(k + 1) / 10001:.3f} (перестановки, 10000)')
test('образные (MET/MTN):', lambda r: fig(r[0]))
test('метафора (MET):', lambda r: r[0] == 'MET')
test('образ в частях (img=Y):', lambda r: r[4] == 'Y')
test('к абстрактному (CA/AA):', lambda r: r[3] in ('CA', 'AA'))
for j, name in ((1, 'src'), (2, 'tgt')):
    t = collections.defaultdict(collections.Counter)
    for i in ids:
        if A[i][j] == B[i][j]: t[key[i]][A[i][j]] += 1
    print(name, {p: dict(t[p].most_common(5)) for p in PERS})
