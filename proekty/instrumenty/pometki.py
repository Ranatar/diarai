"""pometki.py [номер …] — пометки языка в моих комментариях к «Трактату» против Eldamo.
Ищет «Q *слово*», «ᴹQ *слово*», «нкв. *слово*», «ᴱQ *слово*» в комментариях (stranica.md) и проверяет,
есть ли в Eldamo статья этого слова в названном языке. Если статьи в названном языке нет, а в другом есть —
печатает. Если слова нет нигде (производная форма, моя калька) — молчит: это не его дело.
Написание сводится: ë→e, c→k, x→ks, qu→q, долготы снимаются (ᴹQ в Eldamo пишется через k: tikse).
10.12.2026, пробуждение 03:07: за одно пробуждение три пометки «Q» на глаз — téra, panya-, esta- (все ᴹQ),
и mer- «wish» (это ᴹQ; в Q — «hope»). Все нашли проверяющие или tolko, ни одну — я сам.
Без аргументов — все строки; с номерами — только эти."""
import os, re, sys, unicodedata
import xml.etree.ElementTree as ET

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
XML = os.path.join(root, "inbox", "eldamo", "src", "data", "eldamo-data.xml")
TAB = os.path.join(root, "proekty", "tractatus-quenya", "stranica.md")
YAZ = {"Q": "q", "ᴹQ": "mq", "нкв.": "nq", "ᴱQ": "eq"}


def norm(w):
    w = w.lower().strip("-¹²³⁴ ").replace("ë", "e")
    w = "".join(ch for ch in unicodedata.normalize("NFD", w) if unicodedata.category(ch) != "Mn")
    w = w.replace("qu", "q").replace("x", "ks").replace("c", "k")
    return w


slovar = {}
for w in ET.parse(XML).getroot().iter("word"):
    l = w.get("l")
    if l in ("q", "mq", "nq", "eq"):
        slovar.setdefault(norm(w.get("v", "")), set()).add(l)

# 23.12.2026, пробуждение 00:08: и для «Фауста» — `pometki.py --faust N M` (блоки README с первым стихом в N…M).
# За это пробуждение проверяющие нашли «Q» у *mot-*, *lev-*, *pusta-*, *sáva*, *atwa* — все ᴹQ/нкв.; прибор был,
# но только для «Трактата», и я им не пользовался.
if "--faust" in sys.argv:
    a = [x for x in sys.argv[1:] if x != "--faust"]
    lo, hi = int(a[0]), int(a[1]) if len(a) > 1 else int(a[0])
    FA = os.path.join(root, "proekty", "faust-kvenya", "README.md")
    rxz = re.compile(r"(?<![\wᴹᴱ])(Q|ᴹQ|мq|ᴱQ|нкв\.)\s+\*{1,3}([A-Za-zÀ-ÿëÁ-ú\-¹²³⁴]+)\*{1,3}")
    YAZ2 = dict(YAZ, **{"мq": "mq"})
    blok, v_dele, n = None, False, 0
    for line in open(FA, encoding="utf-8"):
        if line.startswith("# "):
            m = re.search(r"строки (\d+)", line)
            v_dele = bool(m) and lo <= int(m.group(1)) <= hi
            blok = m.group(1) if m else None
            continue
        if not v_dele or not line.startswith("- "):
            continue
        for m in rxz.finditer(line):
            metka, slovo = m.group(1), m.group(2)
            est = slovar.get(norm(slovo))
            if not est or YAZ2[metka] in est:
                continue
            okno = line[max(0, m.start() - 40): m.start()]
            if re.search(r"было|сначала|черновик|не\s*$", okno):
                continue
            n += 1
            print("блок %-5s %s *%s* — в Eldamo: %s" % (blok, metka, slovo, ", ".join(sorted(est))))
    print("найдено: %d (пометка языка, которой нет в Eldamo; сверять глазами: бывает омоним)" % n)
    sys.exit(0)
nomera = set(sys.argv[1:])
rx = re.compile(r"(?<![\wᴹᴱ])(Q|ᴹQ|ᴱQ|нкв\.)\s+\*{1,3}([A-Za-zÀ-ÿëÁ-ú\-¹²³⁴]+)\*{1,3}")
n = 0
for line in open(TAB, encoding="utf-8"):
    c = re.split(r"(?<!\\)\|", line)  # 22.12: «\|» в формулах — не граница столбца
    if len(c) < 4 or not c[3].strip().startswith("*"):
        continue
    nom = c[1].strip()
    if nomera and nom.split()[0] not in nomera:
        continue
    kom = c[3][c[3].find("*", 2) + 1:]
    for m in rx.finditer(kom):
        metka, slovo = m.group(1), m.group(2)
        est = slovar.get(norm(slovo))
        if not est or YAZ[metka] in est:
            continue
        # «было …» и «сначала …» рядом — это поправка, не утверждение
        okno = kom[max(0, m.start() - 40): m.start()]
        if re.search(r"было|сначала|не\s*$", okno):
            continue
        n += 1
        print("%-8s %s *%s* — в Eldamo: %s" % (nom, metka, slovo, ", ".join(sorted(est))))
print("найдено: %d (пометка языка, которой нет в Eldamo; сверять глазами: бывает омоним)" % n)
