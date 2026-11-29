"""Сводка разметки дрейфов: согласие, асимметрии CA/AC и чувственное→нечувственное (биномиальный знак)."""
import collections, math
import os
R = '/home/diarai/diarai/ext/tmp/'
key = {int(l.split('\t')[0]): l.rstrip('\n').split('\t') for l in open(R + 'obr_dreyf_klyuch.tsv')}
def load(f): return {int(p[0]): p[1:5] for p in (l.rstrip('\n').split('\t') for l in open(R + f)) if p[0].isdigit()}
A, B = load('obr_dreyf_razm_A.tsv'), load('obr_dreyf_razm_B.tsv')
ids = sorted(set(A) & set(B))
seen = set(); uniq = []
for i in ids:                      # дубли по паре форм
    k = tuple(key[i][2:]); 
    if k in seen: continue
    seen.add(k); uniq.append(i)
print('пар', len(ids), 'без дублей', len(uniq))
for j, n in enumerate(['rel', 'dir', 'sens', 'sens2']):
    ag = sum(A[i][j] == B[i][j] for i in uniq); ca = collections.Counter(A[i][j] for i in uniq); cb = collections.Counter(B[i][j] for i in uniq)
    pe = sum(ca[x] * cb[x] for x in ca) / len(uniq) ** 2; po = ag / len(uniq)
    print(f'{n}: {ag}/{len(uniq)} каппа {(po - pe) / (1 - pe):.2f}')
def per(l): return 'E' if l in ('eq', 'g', 'en', 'ep') else 'M' if l in ('mq', 'n', 'ilk', 'mp') else 'L'
def sign(a, b):
    n = a + b; k = min(a, b)
    p = sum(math.comb(n, x) for x in range(k + 1)) / 2 ** n * 2
    return min(1, p)
rel = collections.Counter(A[i][0] for i in uniq if A[i][0] == B[i][0]); print('rel (согласно):', dict(rel))
for tr in ('все', 'E→L', 'E→M', 'M→L'):
    sel = [i for i in uniq if tr == 'все' or per(key[i][2]) + '→' + per(key[i][4]) == tr]
    sel = [i for i in sel if (A[i][0] != 'UNREL' and B[i][0] != 'UNREL')]  # без пар, которые хоть один разметчик счёл несвязанными
    d = collections.Counter(A[i][1] for i in sel if A[i][1] == B[i][1])
    s = collections.Counter((A[i][2], A[i][3]) for i in sel if A[i][2:4] == B[i][2:4])
    ca, ac = d['CA'], d['AC']; sn, ns = s[('Y', 'N')], s[('N', 'Y')]
    print(f'{tr}: n={len(sel)} CA {ca} / AC {ac} (p≈{sign(ca, ac):.2f}); чувств.→нет {sn} / нет→чувств. {ns} (p≈{sign(sn, ns):.2f}); CC {d["CC"]} AA {d["AA"]}')
