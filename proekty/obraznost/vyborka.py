"""Случайная выборка сложений из полнозначных частей (разбор Толкина, не имена) по периодам,
для слепой разметки. Пишет ext/tmp/obr_klyuch.tsv (ключ) и ext/tmp/obr_slepo.txt (без форм и языков)."""
import re, random, collections, os
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
PER = {'eq': 'E', 'g': 'E', 'mq': 'M', 'n': 'M', 'q': 'L', 's': 'L'}
NAMES = os.environ.get('NAMES') == '1'
FUNC = {'suf', 'pref', 'grammar', 'pron', 'prep', 'conj', 'interj', 'cardinal', 'ordinal', 'phoneme'}
info = {}
byv = {}
byv2 = {}
PRIM = {'E': ('ep', 'eq', 'g'), 'M': ('mp', 'mq', 'n', 'ilk'), 'L': ('p', 'q', 's')}
def look(k, p):
    """Глосса элемента: точная форма или форма без номера омонима, сперва в языке слова, потом в
    языках того же периода. Если подходят несколько омонимов с разными глоссами — неоднозначно ('', 'AMB')."""
    for l2 in (k[0],) + PRIM[p]:
        c = {g for (l3, g, s), vv in byv2.get(k[1], []) if l3 == l2 and g}
        if len(c) == 1:
            s = [s for (l3, g, s), vv in byv2.get(k[1], []) if l3 == l2 and g][0]
            return (c.pop(), s)
        if len(c) > 1: return ('', 'AMB')
    return ('', '')
words = []
for w in ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml').iter('word'):
    info[(w.get('l'), w.get('v'))] = (w.get('gloss') or '', w.get('speech') or '')
    byv.setdefault(w.get('v'), []).append((w.get('l'), w.get('gloss') or '', w.get('speech') or ''))
    byv2.setdefault((w.get('v') or '').rstrip('¹²³⁴⁵'), []).append(((w.get('l'), w.get('gloss') or '', w.get('speech') or ''), w.get('v')))
    words.append(w)
pool = collections.defaultdict(list)
seen = collections.defaultdict(set)
for w in words:
    l = w.get('l'); sp = w.get('speech') or ''
    if l not in PER or not w.get('gloss') or (('name' in sp) and not NAMES) or sp in FUNC | {'root', 'phrase', 'text', 'phonetic-rule', 'phonetic-group', '?'}:
        continue
    vs = []
    for r in w.findall('ref'):
        cand = []
        for e in r.findall('element'):
            k = (e.get('l') or l, e.get('v'))
            if k not in cand: cand.append(k)
        if len(cand) >= 2: vs = cand; break     # один разбор из одного места, а не смесь
    who = 'T'
    if len(vs) < 2 and os.environ.get('RED') == '1':   # разбор редактора: прямые <element>
        vs = []; who = 'R'
        for e in w.findall('element'):
            k = (e.get('l') or l, e.get('v'))
            if k not in vs: vs.append(k)
    if len(vs) < 2: continue
    parts = [look(k, PER[l]) for k in vs]
    if any(not g or s == 'AMB' or s in FUNC or (k[1] or '').startswith('-') or (k[1] or '').endswith('-') and s == 'pref' for (g, s), k in zip(parts, vs)):
        continue
    norm = lambda t: set(re.findall(r'[a-z]{3,}', t.lower().replace('(lit.)', ''))) - {'the', 'and', 'lit'}
    wg = norm(w.get('gloss').split('(lit.)')[0])
    if any(norm(g) and norm(g) <= wg | norm(w.get('gloss')) and len(norm(g) & wg) >= len(wg) for g, s in parts):
        continue                       # часть повторяет целое (hand + hand, twins + brother → twins)
    gkey = ' '.join(sorted(wg))
    if gkey in seen[PER[l]]: continue  # родственная пара / вариант с той же глоссой
    seen[PER[l]].add(gkey)
    src = collections.Counter(re.split(r'[/:]', r.get('source', ''))[0] for r in w.findall('ref')).most_common(1)[0][0] if w.findall('ref') else ''
    pool[PER[l]].append((l, w.get('v'), w.get('gloss'), [(k[1], g) for k, (g, s) in zip(vs, parts)], w.get('page-id') + '\t' + src + '\t' + sp + '\t' + who))
import os
random.seed(int(os.environ.get('SEED', '20261129')))
N = int(os.environ.get('N', '25'))
rows = []
for p in 'EML':
    print(p, 'в пуле', len(pool[p]))
    rows += [(p,) + x for x in random.sample(pool[p], min(N, len(pool[p])))]
random.shuffle(rows)
with open(ROOT + 'ext/tmp/obr_klyuch' + os.environ.get('TAG', '') + '.tsv', 'w') as k, open(ROOT + 'ext/tmp/obr_slepo' + os.environ.get('TAG', '') + '.txt', 'w') as s:
    for i, (p, l, v, g, parts, pid) in enumerate(rows, 1):
        k.write(f'{i}\t{p}\t{l}\t{v}\t{pid}\t{g}\n')
        s.write(f'{i}. parts: ' + ' + '.join(f'“{pg}”' for _, pg in parts) + f'  →  whole: “{g}”\n')
