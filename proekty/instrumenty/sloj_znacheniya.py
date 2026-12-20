"""sloj_znacheniya.py N M — слова моих строк «Фауста» N–M, у которых в нео-глоссе Eldamo есть значения
с меткой другого слоя (⚠️, [ᴱQ.], [ᴹQ.]). Решает человек: взял ли я слово в значении своего слоя.

  python3 -I proekty/instrumenty/sloj_znacheniya.py 1726 1740
  python3 -I proekty/instrumenty/sloj_znacheniya.py --tlf 5.6     — «Трактат» (номер начинается с префикса)

20.12.2026, пробуждение 21:08 (rody-oshibok, набл. 33). Q *quanta* — «full», а «whole» только ᴱQ; Q *onta-* —
«beget», а «create» только ᴹQ. ⚠УСТАРЕЛО у этих слов нет: живо слово, устарело значение. `eldamo_slovo`
печатает первый глосс, а метки слоя стоят в `ngloss`. Этот прибор печатает именно ngloss.
Совпадение ищется по заглавию без диакритики; если не нашлось — по заглавию после снятия одного частого
окончания (падеж, число, лицо, время). Снятие грубое: ложные совпадения возможны, пропуски — тоже
(сильные формы, удлинения). Это список для просмотра, не вердикт.
"""
import os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from omonim import bare, stroki_fausta, stroki_tlf, XML, STOP

if len(sys.argv) < 2:
    print(__doc__); sys.exit(1)

# окончания — от длинных к коротким; снимается одно
OKON = ["aina", "ina", "ssen", "nnar", "llon", "llor", "ínen", "inen", "ssë", "nna", "llo", "nen", "lyë", "nyë", "tyë",
        "ldë", "lmë", "lvë", "ntë", "uva", "úva", "va", "në", "ië", "ion", "on", "ron", "ar", "ir",
        "lya", "nya", "tya", "rya", "nta", "lma", "lva", "r", "n", "s", "o", "i", "a", "ë", "e"]
OKON = sorted({bare(o) for o in OKON}, key=len, reverse=True)

MET = re.compile(r"⚠|\[ᴱQ\.\]|\[ᴹQ\.\]")

idx = {}
for _, el in ET.iterparse(XML):
    if el.tag != "word":
        continue
    l = el.get("l")
    if l in ("q", "nq"):
        ng = el.get("ngloss") or ""
        if ng and MET.search(ng):
            v = el.get("v") or ""
            idx.setdefault(bare(v), []).append((l, v, el.get("gloss") or "", ng))
    el.clear()

if sys.argv[1] == "--tlf":
    # строки автора («(автор)» после текста) пропускаются — его фраз я не переписываю (как kv_lint)
    stroki = [(n, q) for n, q, rest in stroki_tlf(sys.argv[2] if len(sys.argv) > 2 else "") if not rest.lstrip().startswith("(автор)")]
else:
    stroki = [(n, q) for n, q, _ in stroki_fausta(int(sys.argv[1]), int(sys.argv[2]))]

vsego = 0
for nom, q in stroki:
    for w in re.findall(r"[^\s,.;:!?«»“”()\[\]—–\"'*·]+", q):
        b = bare(w)
        if not b or b in STOP:
            continue
        hit = idx.get(b)
        how = ""
        if not hit:
            for p in ("u", "ar", "an", "al", "en", ""):   # без диакритики, как bare()   # приставки: *úontaina* → *onta*; пустая — без приставки
              bb = b[len(p):] if p and b.startswith(p) and len(b) - len(p) >= 3 else (b if not p else None)
              if not bb:
                  continue
              hit = idx.get(bb)
              if hit:
                  how = f" (снято {p}-)"; break
              for o in OKON:
                if bb.endswith(o) and len(bb) - len(o) >= 3:
                    hit = idx.get(bb[:-len(o)]) or idx.get(bb[:-len(o)] + "a")
                    if hit:
                        how = f" (снято {p + '-' if p else ''}-{o})"
                        break
              if hit:
                  break
        if hit:
            for l, v, g, ng in hit:
                vsego += 1
                print(f"{nom:>6}  {w:<16}{how:<12} {l:<3} {v:<14} {ng}")
print(f"\nсовпадений со словами, где есть значения другого слоя: {vsego} (смотреть глазами: в каком значении взято)")
