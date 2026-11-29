"""Пилот: доля «непрозрачных» сложений (глосса не делит ни одного значимого слова
с глоссами элементов) по языкам и главному источнику. Грубо, но одинаково для всех периодов."""
import re, sys, collections
import xml.etree.ElementTree as ET
ROOT = '/home/diarai/diarai/'
STOP = set('a an the of to in on or and with for by from as be is that which who one being make made thing person place'.split())
def toks(g):
    out = set()
    for t in re.findall(r'[a-z]+', g.lower()):
        if t in STOP or len(t) < 3: continue
        for suf in ('ing', 'ed', 'es', 's', 'er', 'ly'):
            if t.endswith(suf) and len(t) - len(suf) >= 3: t = t[:-len(suf)]; break
        out.add(t)
    return out
gl = collections.defaultdict(list)   # (l, v) -> glosses
comp = []
tree = ET.parse(ROOT + 'inbox/eldamo/src/data/eldamo-data.xml')
for w in tree.iter('word'):
    l, v, g = w.get('l'), w.get('v'), w.get('gloss') or ''
    if g: gl[(l, v)].append(g)
    refels = [e for r in w.findall('ref') for e in r.findall('element')]
    els = [e for e in w.findall('element')] or refels
    vs = []
    for e in els:
        key = (e.get('l') or l, e.get('v'))
        if key not in vs: vs.append(key)
    if len(vs) >= 2 and g and w.get('speech') not in ('root', 'phoneme', 'grammar', 'phrase', 'text', 'phonetic-rule', 'phonetic-group') and 'name' not in (w.get('speech') or ''):
        srcs = collections.Counter(re.split(r'[/:]', r.get('source', ''))[0] for r in w.findall('ref'))
        comp.append((l, v, g, vs, srcs.most_common(1)[0][0] if srcs else '', bool(refels)))
LANGS = sys.argv[1].split(',') if len(sys.argv) > 1 else ['eq', 'g', 'mq', 'n', 'q', 's']
by = collections.defaultdict(lambda: [0, 0, 0, 0])
import os
MODE = os.environ.get('MODE', '')
SAMPLE = []
MAXE = int(os.environ.get('MAXE', '99'))
for l, v, g, vs, src, tolk in comp:
    if MODE == 'tolk' and not tolk: continue
    if MODE == 'red' and tolk: continue
    if l not in LANGS: continue
    egl = [gg for k in vs for gg in gl.get(k, [])]
    if len(egl) < 1: continue
    resolved = sum(1 for k in vs if gl.get(k))
    if resolved < 2: continue          # обе части должны иметь глоссу
    et = set().union(*[toks(x) for x in egl])
    if len(et) > MAXE: continue
    opaque = not (toks(g) & et)
    if os.environ.get('SHOW') == l and opaque: SAMPLE.append((v, g, ' + '.join(f'{k[1]} «{gl[k][0]}»' for k in vs if gl.get(k))))
    for key in (l, l + ':' + src):
        b = by[key]; b[0] += 1; b[1] += opaque; b[2] += len(toks(g)); b[3] += len(et)
for k in sorted(by, key=lambda k: (k.split(':')[0], -by[k][0])):
    n, o, lg, le = by[k]
    if n >= 15 or ':' not in k:
        print(f'{k:12} n={n:5} непрозр={o:5} доля={o/n:.2f} ср.слов глоссы={lg/n:.1f} элементов={le/n:.1f}')

import random
random.seed(1)
for x in random.sample(SAMPLE, min(12, len(SAMPLE))): print(*x, sep=' | ')
