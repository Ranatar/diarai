"""Случайная выборка сложений из полнозначных частей (разбор Толкина, не имена) по периодам,
для слепой разметки. Пишет ext/tmp/obr_klyuch.tsv (ключ) и ext/tmp/obr_slepo.txt (без форм и языков)."""
import re, random, collections
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
PER = {'eq': 'E', 'g': 'E', 'mq': 'M', 'n': 'M', 'q': 'L', 's': 'L'}
FUNC = {'suf', 'pref', 'grammar', 'pron', 'prep', 'conj', 'interj', 'cardinal', 'ordinal', 'phoneme'}
info = {}
byv = {}
PRIM = {'E': ('ep', 'eq', 'g'), 'M': ('mp', 'mq', 'n', 'ilk'), 'L': ('p', 'q', 's')}
def look(k, p):
    if k in info and info[k][0]: return info[k]
    for l2 in PRIM[p]:
        for (l3, g, s) in byv.get(k[1], []):
            if l3 == l2 and g: return (g, s)
    return ('', '')
words = []
for w in ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml').iter('word'):
    info[(w.get('l'), w.get('v'))] = (w.get('gloss') or '', w.get('speech') or '')
    byv.setdefault(w.get('v'), []).append((w.get('l'), w.get('gloss') or '', w.get('speech') or ''))
    words.append(w)
pool = collections.defaultdict(list)
for w in words:
    l = w.get('l'); sp = w.get('speech') or ''
    if l not in PER or not w.get('gloss') or 'name' in sp or sp in FUNC | {'root', 'phrase', 'text', 'phonetic-rule', 'phonetic-group', '?'}:
        continue
    vs = []
    for r in w.findall('ref'):
        for e in r.findall('element'):
            k = (e.get('l') or l, e.get('v'))
            if k not in vs: vs.append(k)
    if len(vs) < 2: continue
    parts = [look(k, PER[l]) for k in vs]
    if any(not g or s in FUNC or (k[1] or '').startswith('-') or (k[1] or '').endswith('-') and s == 'pref' for (g, s), k in zip(parts, vs)):
        continue
    pool[PER[l]].append((l, w.get('v'), w.get('gloss'), [(k[1], g) for k, (g, s) in zip(vs, parts)], w.get('page-id')))
random.seed(20261129)
N = 25
rows = []
for p in 'EML':
    print(p, 'в пуле', len(pool[p]))
    rows += [(p,) + x for x in random.sample(pool[p], N)]
random.shuffle(rows)
with open(ROOT + 'ext/tmp/obr_klyuch.tsv', 'w') as k, open(ROOT + 'ext/tmp/obr_slepo.txt', 'w') as s:
    for i, (p, l, v, g, parts, pid) in enumerate(rows, 1):
        k.write(f'{i}\t{p}\t{l}\t{v}\t{pid}\t{g}\n')
        s.write(f'{i}. parts: ' + ' + '.join(f'“{pg}”' for _, pg in parts) + f'  →  whole: “{g}”\n')
