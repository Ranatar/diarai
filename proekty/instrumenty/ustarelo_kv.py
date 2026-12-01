"""ustarelo_kv.py — слова моих квенийских строк «Трактата», которые в Eldamo есть ТОЛЬКО как устаревшие статьи
(q, nq, mq с <deprecated>, без живой одноимённой статьи в этих языках).
Зачем: eldamo_gloss.py (обратный поиск) пометку ⚠УСТАРЕЛО не показывает — 1.12.2026 так прошли *hrondo* и *lana*.
Ложные срабатывания: (1) вложенные статьи-отсылки регулярка не видит (mq *noa¹* «conception» — внутри другой статьи; устарело *noa²* «thigh», не оно); (2) формы, совпавшие с устаревшей леммой (*polë* — аорист *pol-*, *enno* — род. от *enna*): смотреть глазами.
Запуск: python3 -I proekty/instrumenty/ustarelo_kv.py [--segodnya ДАТА]  (только строки, где в ячейке есть ДАТА, напр. 1.12.2026)
1.12.2026, пробуждение 14:38."""
import os, re, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
x = open(os.path.join(root, "inbox", "eldamo", "src", "data", "eldamo-data.xml"), encoding="utf-8").read()
dep, ok = {}, set()
for m in re.finditer(r'<word l="(q|nq|mq)" v="([^"]+)"[^>]*>(.*?)</word>', x, flags=re.S):
    v = m.group(2).lower().rstrip("-¹²³⁴")
    inner = m.group(3).split("<word ")[0]
    if "<deprecated" in inner:
        dep.setdefault(v, set()).add(m.group(1))
    else:
        ok.add(v)
data = sys.argv[sys.argv.index("--segodnya") + 1] if "--segodnya" in sys.argv else None
kur = re.compile(r"\*((?:\\\*|[^*])+)\*")
hits, vt = {}, False
for l in open(os.path.join(root, "proekty", "tractatus-quenya", "stranica.md"), encoding="utf-8"):
    if l.startswith("|"):
        vt = True
    elif vt:
        break
    k = l.split(" | ")
    if len(k) < 3 or not re.match(r"\| \d", k[0]) or (data and data not in k[2]):
        continue
    m = kur.search(k[2])
    if not m:
        continue
    for w in re.findall(r"[a-zA-Záéíóúëäöü]{2,}", m.group(1)):
        w = w.lower()
        if w in dep and w not in ok:
            hits.setdefault(w, set()).add(k[0][2:].strip())
for w, s in sorted(hits.items()):
    print("%-14s %-10s %s" % (w, ",".join(sorted(dep[w])), " ".join(sorted(s))))
print("слов, которые в Eldamo только устаревшие: %d (формы проверять глазами)" % len(hits))
