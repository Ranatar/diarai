"""moyo_slovo.py 'регулярка' [-q | -r] — как я уже переводил это слово: ищет в своих переводах на квенья.
Без -q — по немецкой стороне (Витгенштейн, Гёте), с -q — по квенийской. Без учёта регистра.
Источники: «Трактат» — таблица proekty/tractatus-quenya/stranica.md (строки «| номер | немецкий | квенья | русский |»);
«Фауст» — строки «> ***квенья***  (N: немецкий)» в proekty/faust-kvenya/README.md.
Печатает: где, номер, немецкий (окно вокруг совпадения), квенья.
Пример:  python3 -I proekty/instrumenty/moyo_slovo.py 'weist|aufweis'
         python3 -I proekty/instrumenty/moyo_slovo.py 'tëa' -q
2026-11-28, пробуждение 03:07: в 2.172 я перевёл «weist auf» как tana- и записал «одно слово на оба — потеря»,
а в моём же 4.121 оно уже было tëa-; в «Фаусте» 668 написал «Пролог 336» вместо 480. Забытое своё —
проверять до перевода, а не после проверяющего."""
import os, re, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
args = [a for a in sys.argv[1:] if a not in ("-q", "-r")]
po_ru = "-r" in sys.argv   # 28.11, 04:29: по русскому столбцу «Трактата» — по смыслу (2.21: «unrichtig» не нашло 6.372 «Unrecht»/raicë)
if not args:
    print(__doc__); sys.exit(1)
norm = lambda t: t.replace("ß", "ss").replace("ẞ", "SS")   # 28.11: «außerhalb» (6.41) и «ausserhalb» (2.17x) — одно слово
rx = re.compile(norm(args[0]), re.I)
po_kv = "-q" in sys.argv

# 11.12.2026, 00:3x: число совпадений — ПЕРВОЙ строкой, а не только последней. Я смотрел вывод через «| head -6»,
# увидел 3 совпадения из 7 и решил, что «Grund» у меня ещё не переведён (а он был: 6.3631 sundo) — и взял второе слово.
import io, atexit
_buf, _real = io.StringIO(), sys.stdout
sys.stdout = _buf
def _vyvod():
    sys.stdout = _real
    t = _buf.getvalue()
    m = re.search(r"найдено: (\d+)", t)
    if m:
        print("ВСЕГО СОВПАДЕНИЙ: %s (каждое — 2 строки; обрезка вывода прячет хвост)" % m.group(1))
    _real.write(t)
atexit.register(_vyvod)

def okno(t, m, w=60):
    return ("…" if m.start() > w else "") + t[max(0, m.start() - w): m.end() + w] + ("…" if m.end() + w < len(t) else "")

n = 0
for line in open(os.path.join(root, "proekty", "tractatus-quenya", "stranica.md"), encoding="utf-8"):
    if not line.startswith("| ") or line.startswith("| ---"):
        continue
    cols = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cols) < 3:
        continue
    num, de, qu = cols[0], cols[1], cols[2]
    ru = cols[3] if len(cols) > 3 else ""
    m = rx.search(ru) if po_ru else rx.search(qu if po_kv else norm(de))
    if not m:
        continue
    kv = re.sub(r"\s*\(.*$", "", qu)[:160]
    print("ТЛФ %-10s %s\n    %s" % (num, okno(ru, m) if po_ru else (okno(qu if po_kv else norm(de), m) if not po_kv else de[:90]), kv))
    n += 1

# 28.11, 04:32: с -q — и по переводу автора (inbox/Suite_.txt), целиком, а не только по совпадающим номерам
# (2.22: «истинности нет», а у автора в 3.04 — naitierya).
# 11.12.2026, 00:3x: сначала — ПОЗДНЯЯ редакция автора (proekty/tractatus-quenya/suite_pozdnyaya.txt); ранняя
# (inbox/Suite_.txt) — с пометкой «ранн.». До этого инструмент показывал только раннюю: на «Funktion» выдавал
# *sanwa*, а в поздней у автора *canwe* — правило «слово автора — по поздней редакции» он сам и нарушал.
if po_kv:
    pozdn = os.path.join(root, "proekty", "tractatus-quenya", "suite_pozdnyaya.txt")
    if os.path.exists(pozdn):
        for line in open(pozdn, encoding="utf-8"):
            m = rx.search(line)
            if m:
                print("АВТОР (поздн.) %s" % line.strip()[:160]); n += 1
    for line in open(os.path.join(root, "inbox", "Suite_.txt"), encoding="utf-8"):
        m = rx.search(line)
        if m:
            print("АВТОР (ранн., устар.) %s" % line.strip()[:150]); n += 1
if po_ru:
    print("найдено: %d (только «Трактат»: у «Фауста» русского столбца нет)" % n); sys.exit(0)
stih = re.compile(r"^> (?:[A-ZÄÖÜËÏ][^*]*?)?\*\*\*(.+?)\*\*\*\s+\((\d+): (.*)\)\s*$")   # 28.11: и строки с именем говорящего («> FAIRË. ***…***»)
for line in open(os.path.join(root, "proekty", "faust-kvenya", "README.md"), encoding="utf-8"):
    m0 = stih.match(line)
    if not m0:
        continue
    qu, num, de = m0.groups()
    m = rx.search(qu if po_kv else norm(de))
    if not m:
        continue
    print("Фауст %-8s %s\n    %s" % (num, de[:90], qu))
    n += 1
print("найдено: %d" % n)
