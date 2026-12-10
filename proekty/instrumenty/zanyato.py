"""zanyato.py НОМЕР [НОМЕР…] — не занято ли слово: для каждого квенийского слова строки «Трактата» НОМЕР
показывает другие строки, где стоит то же слово (по основе: первые 5 букв без диакритики, для коротких — целиком),
и сколько их. Редкие слова (в 1–6 других строках) печатаются с номерами — там и ищется «одно слово на два символа».
Частые (служебные, *ná*, *i*, *eques*…) — только счётом в конце.
11.12.2026, пробуждение 00:07. Повод: дважды за час я взял «новое» слово, не спросив свою же таблицу:
*cahta* «Grund» (а оно уже «Kausalität», 6.32), *sár* «Merkmal» (а оно уже «Teilstriche», 2.15121).
Правило «сперва в своих строках» было в разделе; выполнять его руками я забываю — пусть спрашивает инструмент.
Немецкое слово, стоящее за квенийским в другой строке, скрипт не знает — смотреть глазами по номеру."""
import os, re, sys, unicodedata
from collections import defaultdict

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
P = os.path.join(root, "proekty", "tractatus-quenya", "stranica.md")


def bare(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def osnova(w):
    b = bare(w)
    return b[:5] if len(b) > 5 else b


rows = {}
for l in open(P, encoding="utf-8"):
    if not l.startswith("| ") or l.startswith("| ---"):
        continue
    c = l.split(" | ")
    if len(c) < 3:
        continue
    # 11.12.2026: как в kv_lint — с экранированной \\* внутри (*talmëa\\**): по первой «*» резался хвост 23 строк
    m_ = re.match(r"\*((?:\\\*|[^*])+)\*", c[2].strip())
    if not m_:
        continue
    q = m_.group(1)
    rows[c[0][2:].strip()] = q

index = defaultdict(set)
for n, q in rows.items():
    for w in re.findall(r"[A-Za-zÀ-ÿĀ-ž]+", q):
        if len(w) >= 3:
            index[osnova(w)].add(n)

if len(sys.argv) < 2:
    print(__doc__); sys.exit(1)
# 11.12.2026, 03:4x: сперва — нет ли этого положения у автора (поздняя редакция). Я перевёл 5.44 целиком, хотя его
# первая фраза у автора есть (*Naitelie canwi lár nanwe canwi*): правило «до перевода — положения автора» я помнил
# в начале пробуждения и забыл к середине. zanyato я запускаю после каждой строки — пусть он и напоминает.
avtor = {}
_pz = os.path.join(root, "proekty", "tractatus-quenya", "suite_pozdnyaya.txt")
if os.path.exists(_pz):
    for _l in open(_pz, encoding="utf-8"):
        _m = re.match(r"^(\d)\.([\d.]*)\s+(.+)$", _l.strip())
        if _m:
            _c = _m.group(2).replace(".", "")
            avtor.setdefault(_m.group(1) + ("." + _c if _c else ""), []).append(_m.group(3))
for n in sys.argv[1:]:
    baza = n.split(" (")[0]
    if baza in avtor:
        for _t in avtor[baza]:
            print("!! У АВТОРА (поздн.) %s: %s" % (baza, _t[:200]))
    if n not in rows:
        print("нет строки", n); continue
    print("== %s" % n)
    chastye = []
    seen = set()
    for w in re.findall(r"[A-Za-zÀ-ÿĀ-ž]+", rows[n]):
        if len(w) < 3 or osnova(w) in seen:
            continue
        seen.add(osnova(w))
        drugie = sorted(index[osnova(w)] - {n})
        if not drugie:
            print("  %-16s — больше нигде (новое слово: проверить по Eldamo и `moyo_slovo.py -q`)" % w)
        elif len(drugie) <= 6:
            print("  %-16s — ещё в %d: %s" % (w, len(drugie), " ".join(drugie)))
        else:
            chastye.append("%s(%d)" % (w, len(drugie)))
    print("  частые: " + ", ".join(chastye))
