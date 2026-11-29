"""Сводка разметки случайных гнёзд: каппа и асимметрии CA/AC, чувственное→нет (знаковый тест), по срезам."""
import collections, math
import os
R = os.environ.get('DIR', '/home/diarai/diarai/ext/tmp/')
PREF = os.environ.get('PREF', 'obr_gn')  # 29.11, 21:08: PREF=obr_em — пары E→M (gnezda_em.py)
key = {int(r[0]): r for r in (l.rstrip('\n').split('\t') for l in open(R + PREF + '_klyuch.tsv'))}
def load(f): return {int(p[0]): p[1:5] for p in (l.rstrip('\n').split('\t') for l in open(R + f)) if p[0].isdigit()}
A, B = load(PREF + '_razm_A.tsv'), load(PREF + '_razm_B.tsv')
ids = sorted(set(A) & set(B))
for j, n in enumerate(['rel', 'dir', 'sens', 'sens2']):
    ag = sum(A[i][j] == B[i][j] for i in ids); ca = collections.Counter(A[i][j] for i in ids); cb = collections.Counter(B[i][j] for i in ids)
    pe = sum(ca[x] * cb[x] for x in ca) / len(ids) ** 2; po = ag / len(ids)
    print(f'{n}: {ag}/{len(ids)} каппа {(po - pe) / (1 - pe):.2f}')
print('rel (согласно):', dict(collections.Counter(A[i][0] for i in ids if A[i][0] == B[i][0])))
def sg(a, b):
    n = a + b; k = min(a, b); return min(1, 2 * sum(math.comb(n, x) for x in range(k + 1)) / 2 ** n) if n else 1
for name, f in [('все', lambda i: True), ('без UNREL у кого-либо', lambda i: 'UNREL' not in (A[i][0], B[i][0])),
                ('E→поздн.', lambda i: key[i][1] == 'E'), ('M→поздн.', lambda i: key[i][1] == 'M')] + [
                (f'{a}→{b}', (lambda a, b: lambda i: key[i][2] == a and key[i][5] == b)(a, b)) for a, b in [('eq', 'mq'), ('ep', 'mp'), ('g', 'n'), ('en', 'n')] if PREF == 'obr_em']:
    s = [i for i in ids if f(i)]
    d = collections.Counter(A[i][1] for i in s if A[i][1] == B[i][1])
    e = collections.Counter((A[i][2], A[i][3]) for i in s if A[i][2:4] == B[i][2:4])
    print(f"{name}: n={len(s)} CA {d['CA']} / AC {d['AC']} (p≈{sg(d['CA'], d['AC']):.2f}); чувств.→нет {e[('Y','N')]} / нет→чувств. {e[('N','Y')]} (p≈{sg(e[('Y','N')], e[('N','Y')]):.2f})")
