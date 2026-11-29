"""Пары «раннее значение → среднее» (ᴱ → ᴹ) из гнёзд Eldamo, тот же критерий, что в gnezda.py:
статья средней концепции (mq, n, ilk, mp) с вложенной статьёй ранней (eq, g, en, ep), глоссы без общих
значимых слов. Нужны, чтобы проверить, есть ли наклон «конкретное → абстрактное» и на шаге E→M
(в gn_full E→поздн. всего 4 / 1). Слепой файл + ключ в ext/tmp/. 29.11, пробуждение 21:08."""
import re, random, collections, os
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
MID = {'mq', 'n', 'ilk', 'mp'}
EARLY = {'eq', 'g', 'en', 'ep'}
STOP = set('a an the of to in on or and with for by from as be is that which who one being make made thing person place'.split())
def toks(g):  # как в gnezda.py
    out = set()
    for t in re.findall(r'[a-z]+', g.lower()):
        if t in STOP or len(t) < 3: continue
        for suf in ('ing', 'ed', 'es', 's', 'er', 'ly'):
            if t.endswith(suf) and len(t) - len(suf) >= 3: t = t[:-len(suf)]; break
        out.add(t)
    return out
pool = []
for w in ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml').iter('word'):
    if w.get('l') not in MID or not w.get('gloss'): continue
    for c in w.findall('word'):
        if c.get('l') in EARLY and c.get('gloss') and toks(c.get('gloss')) and not (toks(c.get('gloss')) & toks(w.get('gloss'))):
            pool.append(('E', c.get('l'), c.get('v'), c.get('gloss'), w.get('l'), w.get('v'), w.get('gloss')))
print('пул', len(pool), collections.Counter(p[1] + '→' + p[4] for p in pool).most_common())
random.seed(int(os.environ.get('SEED', '2921')))
smp = random.sample(pool, min(int(os.environ.get('N', '9999')), len(pool)))
with open(ROOT + 'ext/tmp/obr_em_klyuch.tsv', 'w') as k, open(ROOT + 'ext/tmp/obr_em.txt', 'w') as s:
    for i, p in enumerate(smp, 1):
        k.write('\t'.join([str(i)] + list(p)) + '\n')
        s.write(f'{i}. older: “{p[3]}”  →  newer: “{p[6]}”\n')
print('в выборке', len(smp))
