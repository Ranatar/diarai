"""Для имён выборки 3: первая фраза заметки Eldamo (кто/что назван) — сырьё для обезличивания.
Пишет ext/tmp/obr_nos_syroe.txt (номер записи + фраза)."""
import re, html, xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
k = [l.rstrip('\n').split('\t') for l in open(ROOT + 'ext/tmp/obr_klyuch3.tsv')]
want = {r[4]: r[0] for r in k if 'name' in r[6]}
out = {}
for w in ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml').iter('word'):
    pid = w.get('page-id')
    if pid in want:
        n = w.find('notes')
        if n is None: continue
        t = ''.join(n.itertext()) if n is not None else ''
        # ссылки <a v=".."/> без текста — подставить v
        for a in n.iter('a'):
            pass
        raw = html.unescape(''.join(n.itertext()))
        raw = re.sub(r'<a [^>]*v="([^"]*)"[^>]*/>', r'\1', raw)
        t = re.sub(r'<[^>]+>', '', raw)
        t = re.sub(r'\([^)]*\)', '', t).strip()
        s = re.split(r'(?<=[.!?])\s', t, 1)[0][:220]
        out[int(want[pid])] = s
with open(ROOT + 'ext/tmp/obr_nos_syroe.txt', 'w') as f:
    for i in sorted(out): f.write(f'{i}. {out[i]}\n')
print('имён', len(want), 'с заметкой', len(out))
