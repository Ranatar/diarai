"""Домены частей (src) по периодам, в слое имён и нарицательных (заход 3, где оба разметчика согласны);
перестановочный тест хи-квадрат «период × домен»."""
import collections, random, os
R = '/home/diarai/diarai/ext/tmp/'
k = {int(r[0]): r for r in (l.rstrip('\n').split('\t') for l in open(R + 'obr_klyuch3.tsv'))}
def load(f): return {int(p[0]): p for p in (l.rstrip('\n').split('\t') for l in open(R + f)) if p[0].isdigit()}
A, B = load('obr_razm3_A.tsv'), load('obr_razm3_B.tsv')
COL = int(os.environ.get('COL', '2'))  # 2 = src, 3 = tgt
def chi(pairs):
    t = collections.Counter(pairs); P = collections.Counter(p for p, _ in pairs); D = collections.Counter(d for _, d in pairs); n = len(pairs)
    return sum((t[(p, d)] - P[p] * D[d] / n) ** 2 / (P[p] * D[d] / n) for p in P for d in D)
for st in ('name', 'common'):
    xs = [(k[i][1], A[i][COL]) for i in k if A[i][COL] == B[i][COL] and (('name' in k[i][6]) == (st == 'name'))]
    D = collections.Counter(d for _, d in xs)
    top = [d for d, c in D.most_common() if c >= 5]
    xs2 = [(p, d if d in top else 'прочее') for p, d in xs]
    print(f'== {st}: n={len(xs2)}')
    for d in top + ['прочее']:
        print(f'  {d:9}', '  '.join(f'{p}:{sum(1 for q, e in xs2 if q == p and e == d):2}' for p in 'EML'))
    c0 = chi(xs2); lab = [p for p, _ in xs2]; ds = [d for _, d in xs2]; random.seed(1); m = 0
    for _ in range(5000):
        random.shuffle(lab); m += chi(list(zip(lab, ds))) >= c0
    print(f'  хи² {c0:.1f}, перестановочный p≈{(m + 1) / 5001:.3f}')
