"""Сводка слепой разметки: согласие A/B, доли по периодам, перестановочный тест."""
import collections, random, sys
ROOT = '/home/diarai/diarai/ext/tmp/'
key = {int(l.split('\t')[0]): l.split('\t')[1] for l in open(ROOT + 'obr_klyuch.tsv')}
def load(f):
    d = {}
    for l in open(ROOT + f):
        p = l.rstrip('\n').split('\t')
        if len(p) >= 5 and p[0].strip().isdigit(): d[int(p[0])] = p[1:5]
    return d
A, B = load('obr_razm_A.tsv'), load('obr_razm_B.tsv')
ids = sorted(set(A) & set(B))
print('размечено A', len(A), 'B', len(B), 'общих', len(ids))
for j, name in enumerate(['rel', 'src', 'tgt', 'dir']):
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
    print(lab, {p: f'{per[p][1]}/{per[p][0]}' for p in 'EML'})
    def stat(pairs):
        c = collections.defaultdict(lambda: [0, 0])
        for p, f in pairs: c[p][0] += 1; c[p][1] += bool(f)
        r = [c[p][1] / c[p][0] for p in 'EML' if c[p][0]]
        return max(r) - min(r)
    s0 = stat(xs); labels = [p for p, _ in xs]; fs = [f for _, f in xs]
    random.seed(1); k = 0
    for _ in range(10000):
        random.shuffle(labels)
        k += stat(list(zip(labels, fs))) >= s0
    print(f'   размах {s0:.2f}, p≈{(k + 1) / 10001:.3f} (перестановки, 10000)')
test('образные (MET/MTN):', lambda r: fig(r[0]))
test('метафора (MET):', lambda r: r[0] == 'MET')
test('к абстрактному (CA/AA):', lambda r: r[3] in ('CA', 'AA'))
for j, name in ((1, 'src'), (2, 'tgt')):
    t = collections.defaultdict(collections.Counter)
    for i in ids:
        if A[i][j] == B[i][j]: t[key[i]][A[i][j]] += 1
    print(name, {p: dict(t[p].most_common(5)) for p in 'EML'})
