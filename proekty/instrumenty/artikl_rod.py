"""artikl_rod.py — кандидаты «артикль при имени с родительным» в квенийских строках «Фауста».

Запуск:
  python3 -I proekty/instrumenty/artikl_rod.py            # весь README
  python3 -I proekty/instrumenty/artikl_rod.py 2480 2800  # только стихи в промежутке

Правило (свод, стр. 59; PE17/13): «артикль как правило не употреблялся, когда существительное определено
притяжательным [-va] или родительным [-o] падежом» — *hanië equessíva*, *nótë nómion*, не *i hanië …*.
Прибор печатает «i X Yo» / «i X Yion» / «i X Yron» — где Y похоже на родительный. Смотреть глазами:
ложные — «i + прилагательное + имя на -o» (*i morë huo*, *i penya seldo*, *i varna ando*), исходный (*-llo*).

21.12.2026, пробуждение 00:08: проверка 2623–2734 нашла четыре нарушения (*i ingolë Eruo* и др.),
хотя в 2646 я сам сослался на это правило. Первый прогон по всему «Фаусту»: 42 кандидата, 24 правки.
Второй проход (по проверке 21.12): прибор не видел «i X Z Y-o» (слово между) — пропустил 16; теперь
одно слово между допускается.
"""
import re, sys, os

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
L = open(os.path.join(root, "proekty", "faust-kvenya", "README.md"), encoding="utf-8").read().split("\n")
rx = re.compile(r"^>\s.*?\*\*\*(.+?)\*\*\*.*?\((\d+)")
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) >= 3 else (0, 10 ** 6)
SKIP = {"ilyo", "yo", "mo", "sio", "tyo", "lo", "vo", "ono"}
n_all = 0
for ln in L:
    m = rx.match(ln)
    if not m:
        continue
    q, n = m.group(1), int(m.group(2))
    if not (lo <= n <= hi):
        continue
    for mm in re.finditer(r"\b[iI] (\w+)(?: \w+)? (\w+(?:ëo|iéno|io|ion|ron|uo|eo|o))\b", q):
        w2 = mm.group(2)
        if w2.lower() in SKIP or w2.endswith("llo"):
            continue
        n_all += 1
        print(f"{n}: {mm.group(0)}    | {q[:90]}")
print(f"\nкандидатов: {n_all} (смотреть глазами: прилагательное + имя на -o — не нарушение)")
