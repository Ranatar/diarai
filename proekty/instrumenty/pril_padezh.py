"""pril_padezh.py [номер] — кандидаты «имя в косвенном падеже ед. ч. + прилагательное после него без окончания».
Правило (курс 10055, «последнее склоняемое слово»; Толкин: *Elendil Vorondo*, *isilmë ilcalassë*): если прилагательное
стоит ПОСЛЕ имени, падеж ставится на прилагательное (*hala nattusta nailëo*). Перестановка прилагательного
перед именем проще, но 11.12 дважды дала новую двусмысленность (4.0641, 3.11 — прилагательное прилипло к
соседнему имени слева): сперва пробовать толкиновский перенос падежа, перестановку — смотреть глазами.
Не нарушение: *-va* (притяжательный — сам падеж; курс там же: правило не применяется, если у последнего слова
уже есть падежное окончание), мн. ч. (у Толкина *ondolissë mornë*, *rámainen elvië*, MC/222), сказуемое
(«equesso nailëa» в 4.464 — эллипсис), прилагательное следующего имени («limissë únehtëa equesso»).
Это эвристика: регулярки на окончания, без словаря. Печатает всё, решать глазами.
11.12.2026, пробуждение 00:07: находка проверяющего на 4.124, скан нашёл ещё пять строк (4.0641, 3.333, 3.11, 3.1432, 3.323)."""
import os, re, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
CASE = r"\w+(?:ssë|nen|llo|nna|[^aeiouëáéíóú\s]o|ëo|en)"
ADJ = r"\w+(?:ëa|ima|ina|aina|nwa|wa|ua|ya)"
SKIP = {"sina", "tana", "enta", "imya", "ilya", "yára", "hyana", "er", "hya", "mauya"}
only = sys.argv[1] if len(sys.argv) > 1 else None
n = 0
for l in open(os.path.join(root, "proekty", "tractatus-quenya", "stranica.md"), encoding="utf-8"):
    x = l.split(" | ")
    if len(x) < 3 or not l.startswith("| "):
        continue
    num = x[0][2:].strip()
    if only and num != only:
        continue
    # 11.12.2026: как в kv_lint — с экранированной \\* внутри (*talmëa\\**): по первой «*» резался хвост 23 строк
    m_ = re.match(r"\*((?:\\\*|[^*])+)\*", x[2].strip())
    if not m_:
        continue
    q = m_.group(1)
    for m in re.finditer(r"\b(%s) (%s)\b" % (CASE, ADJ), q):
        if m.group(2) in SKIP or m.group(2).endswith("va"):
            continue
        n += 1
        print("%-10s …%s…" % (num, q[max(0, m.start() - 30): m.end() + 30]))
print("кандидатов: %d (смотреть глазами: сказуемое, прилагательное следующего имени — не нарушение)" % n)
