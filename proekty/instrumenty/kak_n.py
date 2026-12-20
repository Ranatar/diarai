"""kak_n.py — сверка ссылок «как N (*цитата*)» в README «Фауста» с самой строкой N.

Запуск:
  python3 -I proekty/instrumenty/kak_n.py            # весь README
  python3 -I proekty/instrumenty/kak_n.py 2480 2700  # только заметки к стихам в этом промежутке

Что делает: собирает квенийский текст стихов из строк «> ***…***  (N: …)» (и «(N–M: …)»),
потом в заметках («- ***…***») ищет «как N (*цитата*» и «как N, M (*цитата*» и проверяет,
что слова цитаты (без «…», без пунктуации) стоят в строке N (или в одной из перечисленных).
Печатает несовпадения: номер строки файла, N, цитату, что на самом деле в строке N.

Зачем (21.12.2026, пробуждение 00:08): за две ночи около двадцати неверных «как N» — номер строки
файла вместо стиха (1601 вместо 841, 1903 вместо 907, 1885 вместо 902), сдвиг на 1 (952/953),
цитата по памяти (*ó le* вместо *ó lye*). Проверяющий ловил их по одной; прибор — все сразу.
Режим --slovo: «*слово* … — как N» — слово (без диакритики, первые 3 буквы) в строке N. Первый прогон
(737 ссылок): 17 подозрительных, настоящих 5 (1391, 603, 1771, 1541, 2086); ложные — носовой инфикс
(*rac-/rancë*, *tuk-/tuncë*), слово в ремарке вне курсива, поясняющие скобки.
Чего не ловит: ссылку без цитаты в скобках («как 2038» про *tensi*); слово, взятое в другом значении;
строки ранних разделов без «(N:» (до ~600). Ложные срабатывания (первый прогон, 247 ссылок → 4): немецкая
цитата в скобках, приставка (*ú-*), пояснение вместо цитаты, строки без номера.
Первый прогон нашёл три настоящих: 895 «как 1041 (*lantanë*)» — в 1042; 1068 «как 1080 (*len…*)» — цитата
отстала от правки; 2141 «как 2099» — 2108.
"""
import re, sys, os

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
p = os.path.join(root, "proekty", "faust-kvenya", "README.md")
L = open(p, encoding="utf-8").read().split("\n")

rx_verse = re.compile(r"^>\s.*?\*{1,3}(.+?)\*{1,3}\s.*?\((\d+)(?:[–-](\d+))?:")
verse = {}
for ln in L:
    m = rx_verse.match(ln)
    if not m:
        continue
    q = m.group(1)
    a = int(m.group(2)); b = int(m.group(3) or a)
    for n in range(a, b + 1):
        verse.setdefault(n, []).append(q)


def norm(w):
    w = w.lower().replace("’", "'")
    return re.sub(r"[^\w'ëéáíóúäöü]", "", w)


lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) >= 3 else (0, 10 ** 6)
rx_ref = re.compile(r"как (?:в )?(\d{3,4}(?:(?:, | и )\d{3,4})*)\s*\(\*([^*]+)\*")
cur = None
bad = 0; total = 0
for i, ln in enumerate(L, 1):
    m = rx_verse.match(ln)
    if m:
        cur = int(m.group(2))
        continue
    if not ln.startswith("- "):
        continue
    if cur is None or not (lo <= cur <= hi):
        continue
    for r in rx_ref.finditer(ln):
        pre = ln[:r.start()]
        if pre.count("[") > pre.count("]"):
            seg = pre[pre.rfind("["):]
            if re.search(r"было|черновик|сначала", seg):
                continue  # ссылка внутри скобки о прежнем состоянии — цитата прошлого
        nums = [int(x) for x in re.split(r", | и ", r.group(1))]
        quote = r.group(2)
        words = [norm(w) for w in re.split(r"[\s/…]+|\.\.\.", quote) if norm(w)]
        if not words:
            continue
        total += 1
        texts = [" ".join(verse.get(n, [])) for n in nums]
        joined = " ".join(texts)
        toks = set(norm(w) for w in joined.split())
        missing = [w for w in words if w not in toks]
        if missing:
            bad += 1
            print(f"стр. файла {i} (заметка к {cur}): как {r.group(1)} (*{quote}*) — нет в строке: {', '.join(missing)}")
            for n, t in zip(nums, texts):
                print(f"    {n}: {t[:110] if t else '(строки нет в README)'}")
print(f"\nссылок с цитатой проверено: {total}; несовпадений: {bad}")

# Режим 2: «*слово* … — как N» без цитаты — слово (по первым 4 буквам) должно быть в строке N.
if "--slovo" in sys.argv:
    rx2 = re.compile(r"\*([^*\s]{3,})\*[^*;\[\]]{0,60}?— (?:\*\*)?как (?:в )?(\d{3,4}(?:(?:, | и )\d{3,4})*)(?![\d–-])(?!\s*\(\*)")
    cur = None; t2 = 0; b2 = 0
    for i, ln in enumerate(L, 1):
        m = rx_verse.match(ln)
        if m:
            cur = int(m.group(2)); continue
        if not ln.startswith("- ") or cur is None or not (lo <= cur <= hi):
            continue
        for r in rx2.finditer(ln):
            pre = ln[:r.start()]
            if pre.count("[") > pre.count("]"):
                continue
            w = norm(r.group(1))
            if len(w) < 3:
                continue
            nums = [int(x) for x in re.split(r", | и ", r.group(2))]
            texts = [" ".join(verse.get(n, [])) for n in nums]
            if not any(texts):
                continue
            t2 += 1
            import unicodedata
            def bare(x):
                x = unicodedata.normalize("NFD", norm(x))
                x = "".join(c for c in x if unicodedata.category(c) != "Mn")
                return x.replace("k", "c").replace("ks", "x")
            wb = bare(w).strip("-")
            k = wb[:3] if len(wb) >= 3 else wb
            hit = [n for n, tx in zip(nums, texts) if any(k in bare(x) for x in tx.split())]
            if len(hit) < len([x for x in texts if x]):
                b2 += 1
                miss = [n for n, tx in zip(nums, texts) if tx and n not in hit]
                print(f"стр. файла {i} (заметка к {cur}): *{r.group(1)}* — как {r.group(2)}: нет в {miss}")
                for n, tx in zip(nums, texts):
                    if n in miss: print(f"    {n}: {tx[:110]}")
    print(f"\n[--slovo] ссылок «*слово* — как N» проверено: {t2}; подозрительных: {b2}")
