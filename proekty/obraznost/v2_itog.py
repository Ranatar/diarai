"""Сводка перепроверки по инструкции v2: что стало с 58 согласными CA/AC парами E→M (смешаны с 58 маскировочными).
Ключ: ext/tmp/obr_em_v2_klyuch.tsv (номер v2, номер в obr_em, shift|fill, прежнее dir). 29.11, пробуждение 21:08."""
import collections, os, math
R = os.environ.get('DIR', '/home/diarai/diarai/ext/tmp/')
key = {int(p[0]): p[1:] for p in (l.rstrip('\n').split('\t') for l in open(R + 'obr_em_v2_klyuch.tsv'))}
def load(f): return {int(p[0]): p[1:5] for p in (l.rstrip('\n').split('\t') for l in open(R + f)) if p[0].isdigit()}
A, B = load('obr_em_v2_razm_A.tsv'), load('obr_em_v2_razm_B.tsv')
ids = sorted(set(A) & set(B))
ag = sum(A[i][1] == B[i][1] for i in ids); print(f'dir: согласие {ag}/{len(ids)}')
def sg(a, b):
    n = a + b; k = min(a, b); return min(1, 2 * sum(math.comb(n, x) for x in range(k + 1)) / 2 ** n) if n else 1
for old in ('CA', 'AC'):
    s = [i for i in ids if key[i][1] == 'shift' and key[i][2] == old]
    c = collections.Counter(A[i][1] if A[i][1] == B[i][1] else 'расходятся' for i in s)
    print(f'прежние {old} (n={len(s)}): теперь {dict(c)}')
s = [i for i in ids if key[i][1] == 'shift']
d = collections.Counter(A[i][1] for i in s if A[i][1] == B[i][1])
print(f"среди 58 переходов, где v2-разметчики согласны: CA {d['CA']} / AC {d['AC']} (p≈{sg(d['CA'], d['AC']):.2f})")
f = [i for i in ids if key[i][1] == 'fill']
df = collections.Counter(A[i][1] for i in f if A[i][1] == B[i][1])
print(f"маскировочные 58: {dict(df)} (прежде у них CA/AC не было по согласию)")
