"""Разметка неожиданных этимологий Quettamin по периодам и источникам Eldamo.
Выход: TSV (индекс записи, kind, периоды слов, источники) в stdout."""
import json, re, sys, collections
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
E = json.load(open(ROOT + 'inbox/quettamin/app/graph_unexpected.json'))['entries']
PER = {'eq': 'E', 'en': 'E', 'g': 'E', 'ep': 'E', 'eilk': 'E', 'eon': 'E',
       'mq': 'M', 'n': 'M', 'ilk': 'M', 'mp': 'M', 'mt': 'M', 'on': 'M', 'dor': 'M', 'dan': 'M', 'ln': 'M', 'oss': 'M',
       'q': 'L', 's': 'L', 'p': 'L', 't': 'L', 'ad': 'L', 'kh': 'L', 'av': 'L', 'nan': 'L', 'tel': 'L',
       'nq': 'N', 'ns': 'N', 'np': 'N'}
words = {}
for ev, el in ET.iterparse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml'):
    if el.tag == 'word' and el.get('page-id'):
        refs = [r.get('source', '') for r in el.findall('ref')]
        srcs = collections.Counter(re.split(r'[/:]', s)[0] for s in refs if s)
        words[el.get('page-id')] = (el.get('l'), el.get('v'), el.get('gloss') or el.get('ngloss') or '',
                                     srcs.most_common(1)[0][0] if srcs else '')
    if el.tag == 'word':
        pass
print('# всего page-id', len(words), file=sys.stderr)
miss = collections.Counter()
for i, x in enumerate(E):
    ls, ps, ss = [], [], []
    for pid in x['ids']:
        w = words.get(pid)
        if not w:
            miss['нет id'] += 1; continue
        ls.append(w[0]); ps.append(PER.get(w[0], '?' + w[0])); ss.append(w[3])
    print(i, x['kind'], ','.join(ps), ','.join(ls), ','.join(ss), x['en'][:90], sep='\t')
print('#', dict(miss), file=sys.stderr)
