"""Случайная (не отобранная) выборка пар «раннее значение → позднее» из гнёзд Eldamo:
статья позднего языка (q, s, p) с вложенными статьями ранних/средних концепций, у которых
глосса не делит ни одного значимого слова с поздней. Слепой файл + ключ в ext/tmp/."""
import re, random, collections, os
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
LATE = {'q', 's', 'p'}
EARLY = {'eq': 'E', 'g': 'E', 'en': 'E', 'ep': 'E', 'mq': 'M', 'n': 'M', 'ilk': 'M', 'mp': 'M'}
STOP = set('a an the of to in on or and with for by from as be is that which who one being make made thing person place'.split())
def toks(g):
    out = set()
    for t in re.findall(r'[a-z]+', g.lower()):
        if t in STOP or len(t) < 3: continue
        for suf in ('ing', 'ed', 'es', 's', 'er', 'ly'):
            if t.endswith(suf) and len(t) - len(suf) >= 3: t = t[:-len(suf)]; break
        out.add(t)
    return out
pool = []
for w in ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml').iter('word'):
    if w.get('l') not in LATE or not w.get('gloss'): continue
    for c in w.findall('word'):
        if c.get('l') in EARLY and c.get('gloss') and toks(c.get('gloss')) and not (toks(c.get('gloss')) & toks(w.get('gloss'))):
            pool.append((EARLY[c.get('l')], c.get('l'), c.get('v'), c.get('gloss'), w.get('l'), w.get('v'), w.get('gloss')))
print('пул', len(pool), collections.Counter(p[0] for p in pool))
random.seed(int(os.environ.get('SEED', '2911')))
smp = random.sample(pool, min(int(os.environ.get('N', '150')), len(pool)))
with open(ROOT + 'ext/tmp/obr_gn_klyuch.tsv', 'w') as k, open(ROOT + 'ext/tmp/obr_gn.txt', 'w') as s:
    for i, p in enumerate(smp, 1):
        k.write('\t'.join([str(i)] + list(p)) + '\n')
        s.write(f'{i}. older: “{p[3]}”  →  newer: “{p[6]}”\n')
