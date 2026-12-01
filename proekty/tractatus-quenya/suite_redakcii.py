"""suite_redakcii.py — две редакции авторского перевода «Tractatus Suite»:
  ранняя — inbox/Suite_.txt (17.05.2022),
  поздняя — inbox/Доклад/Suite_Quenya_report.pdf, Приложение 1 (стр. 13–15; PDF создан 08.11.2022).
Печатает положения, где квенийская строка различается, и по словам: что ушло (−) и что пришло (+).
Квенийский столбец Приложения 1 берётся по координатам слов: x0 ≥ 298 pt (немецкий — левее).
Запуск: ext/venv-pdf/bin/python -I proekty/tractatus-quenya/suite_redakcii.py [--vse] [--slova]
  --vse    печатать и совпадающие строки
  --slova  сводка замен слов (ранняя → поздняя) по всем положениям
1.12.2026, пробуждение 14:38. Зачем: автор прислал доклад 1.12; до того я считал Suite_.txt единственным
авторским переводом, а в докладе слова другие (Funktion: sanwa → canwe; доклад, стр. 6–7, объясняет почему).
"""
import os, re, sys, difflib
import pymupdf

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
pdf = os.path.join(root, "inbox", "Доклад", "Suite_Quenya_report.pdf")
X_KV = 298


def norm_num(s):
    # «6.5.2.2.» → «6.522»; «2.0.1.» → «2.01»; «1.21» → «1.21»
    s = s.strip().rstrip(".")
    if "." not in s:
        return s
    a, b = s.split(".", 1)
    return a + "." + b.replace(".", "")


rannyaya = {}
for l in open(os.path.join(root, "inbox", "Suite_.txt"), encoding="utf-8"):
    m = re.match(r"(\d(?:\.\d)*)\.?\s+(.*)", l.strip())
    if m:
        rannyaya[norm_num(m.group(1))] = m.group(2).strip()

pozdnyaya, poryadok = {}, []
d = pymupdf.open(pdf)
for pn in (12, 13, 14):  # стр. 13–15
    words = d[pn].get_text("words")  # x0,y0,x1,y1,word,block,line,wordno
    # номера: слово слева вида «1.21» или «1», за которым идёт «:» (или слово само кончается на «:»)
    nomera = []
    for i, w in enumerate(words):
        if w[0] < 60 and re.fullmatch(r"\d(\.\d+)?:?", w[4]):
            nxt = words[i + 1][4] if i + 1 < len(words) else ""
            if w[4].endswith(":") or nxt == ":":
                nomera.append((w[1], w[4].rstrip(":")))
    nomera.sort()
    for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
        if w[0] < X_KV:
            continue
        # «Líre N» — заголовки частей посреди страницы; их цифра попадала в 2.012, 4.1212, 6.522
        # (сначала я принял её за номер страницы — проверил координаты: x=325, y=429, это «Líre 2»)
        if w[4] == "Líre" or re.fullmatch(r"\d", w[4]):
            continue
        cur = None
        for y, n in nomera:
            if y <= w[1] + 2:
                cur = n
        if cur is None:
            continue
        if cur not in pozdnyaya:
            pozdnyaya[cur] = []
            poryadok.append(cur)
        pozdnyaya[cur].append(w[4])
pozdnyaya = {k: " ".join(v) for k, v in pozdnyaya.items()}
# 1.11 «tulсaina» в PDF набрано с кириллической «с» (U+0441) — опечатка набора; в выгрузке — латинская c
pozdnyaya = {k: v.replace("с", "c") for k, v in pozdnyaya.items()}
if "--vygruzi" in sys.argv:
    # для sobrat.py (python без pymupdf): та же форма строк, что в Suite_.txt («6.5.2.2.   текст»)
    vyh = os.path.join(root, "proekty", "tractatus-quenya", "suite_pozdnyaya.txt")
    with open(vyh, "w", encoding="utf-8") as f:
        f.write("# Поздняя редакция перевода автора: доклад «Попробовал бы он сказать так в Валиноре!», "
                "PDF 08.11.2022, Приложение 1. Выгружено suite_redakcii.py --vygruzi.\n")
        for n in poryadok:
            a, b = (n.split(".", 1) + [""])[:2]
            f.write("%-10s %s\n" % (".".join([a] + list(b)) + ".", pozdnyaya[n]))
    print("выгружено:", vyh, len(poryadok))

# «1 : Die Welt … ist. Ea na …» — в однострочных положениях немецкий и квенья стоят в одной строке;
# квенийская часть всё равно правее X_KV, так что отделяется. Проверка — ниже: печатаются положения без пары.
vse = "--vse" in sys.argv
zameny = []
tokens = lambda s: re.findall(r"[^\s.,;:()«»\"„“\-–—]+", s.lower())
for n in poryadok:
    p, r = pozdnyaya[n], rannyaya.get(n)
    if r is None:
        print("== %s: только в поздней: %s" % (n, p))
        continue
    a, b = tokens(r), tokens(p)
    if a == b:
        if vse:
            print("== %s: одинаково: %s" % (n, p))
        continue
    sm = difflib.SequenceMatcher(None, a, b)
    ch = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            ch.append("%s → %s" % (" ".join(a[i1:i2]) or "∅", " ".join(b[j1:j2]) or "∅"))
            zameny.append((" ".join(a[i1:i2]) or "∅", " ".join(b[j1:j2]) or "∅", n))
    print("== %s\n  ранняя:  %s\n  поздняя: %s\n  %s" % (n, r, p, "; ".join(ch)))
for n in rannyaya:
    if n not in pozdnyaya:
        print("== %s: только в ранней: %s" % (n, rannyaya[n]))
print("\nположений: ранняя %d, поздняя %d, общих %d, различаются %d" % (
    len(rannyaya), len(pozdnyaya), len(set(rannyaya) & set(pozdnyaya)),
    len({z[2] for z in zameny})))
if "--slova" in sys.argv:
    from collections import defaultdict
    sv = defaultdict(list)
    for a, b, n in zameny:
        sv[(a, b)].append(n)
    print("\nзамены (ранняя → поздняя):")
    for (a, b), ns in sorted(sv.items(), key=lambda x: -len(x[1])):
        print("  %s → %s   [%s]" % (a, b, ", ".join(ns)))
