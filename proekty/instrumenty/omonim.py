"""omonim.py — не совпадает ли слово моих квенийских строк с другим засвидетельствованным словом.

  python3 -I proekty/instrumenty/omonim.py N M          — стихи «Фауста» N–M (строки «> ***…***  (N: …)» в README)
  python3 -I proekty/instrumenty/omonim.py --tekst "…"   — любой квенийский текст
  python3 -I proekty/instrumenty/omonim.py --tlf [префикс] — «Трактат» (положения, чей номер начинается с префикса)
  --vse — не пропускать служебные слова (STOP)
  --mnogo — только слова, у которых при точном написании ≥2 разных значения (q/nq/mq, не устаревшие) — для «Трактата», где в пометках мало английских глоссов
  --podozr — «Фауст» и «Трактат»: совпадения с заглавиями q/nq/mq, глосса которых нет в заметке к стиху (вероятно, не замеченные);
             устаревшие статьи пропускает (--s-ustar — показать); метки [только регистр], [только ударение/знак]
13.12, по разбору субагента: аффиксы (speech suf/pref) не берутся; глосс в заметке ищется целым словом.

Для каждого слова печатает все статьи Eldamo (q, nq, mq, eq), чьё заглавное слово совпадает с ним без учёта
диакритики и конечного дефиса, и формы <ref v="…"> в чужих статьях, совпадающие так же. Решает человек: почти
всегда совпадение — само взятое слово (*lírë* «song»). Опасно, когда совпало то, чего я не брал.
Повод: 13.12.2026, пробуждение 18:07. Прошедшее *yallë* от *yal-* «summon» я вывел по курсу, а у Толкина
Q *yallë* — «as, like» (PE17/74): строка «Sina lírë yallë…» читалась бы «эта песнь — как…». Нашёл случайно,
вторым поиском по поводу `tolko`. Это род «выведенная форма совпадает с засвидетельствованным словом»."""
import os, re, sys, unicodedata
import xml.etree.ElementTree as ET

def bare(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()
    return s.strip("-¹²³⁴ ")

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
XML = os.path.join(ROOT, "inbox", "eldamo", "src", "data", "eldamo-data.xml")
README = os.path.join(ROOT, "proekty", "faust-kvenya", "README.md")
YAZ = ("q", "nq", "mq", "eq")
# служебные слова: совпадают со всем подряд (ar — 40 строк) и ни разу не были моей ошибкой; --vse — показать и их
STOP = {"ar", "i", "a", "á", "ni", "nin", "sí", "ter", "mi", "ve", "ná", "sa", "se", "ta", "ya", "ye", "na", "nó", "ó", "ú", "lá", "ui", "ma", "tyë", "tye"}
STOP = {bare(x) for x in STOP}   # сравнение — без диакритики, как и всё остальное

def stroki_fausta(n, m):
    """(номер стиха, квенийская строка, текст раздела README, где она стоит — от «# » до следующего «# »)"""
    out, razdel, tek = [], [], []
    for line in open(README, encoding="utf-8"):
        if line.startswith("# "):
            for x in tek:
                out.append((x[0], x[1], "".join(razdel)))
            razdel, tek = [], []
        razdel.append(line)
        mm = re.match(r"^> .*?\*\*\*(.+?)\*\*\*\s+\((\d+)(?:–\d+)?:", line)
        if mm and n <= int(mm.group(2)) <= m:
            tek.append((mm.group(2), mm.group(1)))
    for x in tek:
        out.append((x[0], x[1], "".join(razdel)))
    return out

def stroki_tlf(prefiks=""):
    """«Трактат»: (номер, квенья, остаток строки таблицы — пометки), как читает kv_lint."""
    out = []
    p = os.path.join(ROOT, "proekty", "tractatus-quenya", "stranica.md")
    for line in open(p, encoding="utf-8"):
        if not line.startswith("| "):
            continue
        c = line.split(" | ")
        if len(c) < 3:
            continue
        nom = c[0].strip("| ").strip()
        m = re.match(r"\*((?:\\\*|[^*])+)\*", c[2].strip())
        if m and nom.startswith(prefiks):
            out.append((nom, m.group(1), c[2].strip()[len(m.group(0)):]))
    return out

# 13.12: падежные окончания — чтобы видеть основу склонённой формы (*hwindessë* → *hwinde* = Q *hwindë* «birch», Фауст 895)
OKONCH = ["issen", "innar", "illon", "ínen", "inen", "ssen", "nnar", "llon", "sse", "nna", "llo", "nen", "ssë"]

def osnovy(b):
    """Кандидаты основы: отбросить одно окончание; к основе на согласный — добавить -e/-a (словарная форма)."""
    out = []
    for o in OKONCH:
        o = bare(o)
        if b.endswith(o) and len(b) - len(o) >= 3:
            st = b[: -len(o)]
            out += [st] if st[-1] in "aeiou" else [st + "e", st + "a", st]
    return list(dict.fromkeys(out))   # без повторов («-sse» и «-ssë» без диакритики — одно)

def dier(s):
    return s.translate(str.maketrans("ëöäïü", "eoaiu"))

def upomyanut(gloss, razdel):
    """Есть ли в заметке хоть одно значимое слово глосса (≥4 букв). Нет — значит, совпадение я, вероятно, не видел."""
    slova = [w for w in re.findall(r"[a-z]{4,}", gloss.lower()) if w not in ("with", "that", "which", "something", "being")]
    if not slova:
        return True
    r = razdel.lower()
    # 13.12: целым словом, а не подстрокой — «more» из «one more» глушил *entë¹* «moreover» (разбор субагента)
    return any(re.search(r"\b%s\b" % re.escape(w), r) for w in slova)

def main():
    a = sys.argv[1:]
    vse = "--vse" in a
    podozr = "--podozr" in a
    s_ustar = "--s-ustar" in a
    mnogo = "--mnogo" in a
    a = [x for x in a if x not in ("--vse", "--podozr", "--s-ustar", "--mnogo")]
    if not a:
        print(__doc__); return
    if a[0] == "--tlf":
        stroki = stroki_tlf(a[1] if len(a) > 1 else "")
    elif a[0] == "--tekst":
        stroki = [("—", " ".join(a[1:]), "")]
    else:
        n = int(a[0]); m = int(a[1]) if len(a) > 1 else n
        stroki = stroki_fausta(n, m)
        if not stroki:
            print("стихов %d–%d в README нет" % (n, m)); return
    golovy, formy = {}, {}
    for w in ET.parse(XML).getroot().iter("word"):
        l = w.get("l")
        if l not in YAZ:
            continue
        v = w.get("v", "")
        sp = w.get("speech", "")
        if ("suf" in sp or "pref" in sp) and (v.startswith("-") or v.endswith("-")):
            continue                     # аффиксы: совпадают со всем и словами не читаются (41 из 339 у субагента)
        ust = "⚠УСТ " if w.find("deprecated") is not None else ""
        golovy.setdefault(bare(v), []).append((l, v, w.get("gloss", ""), ust))
        for r in w.findall("ref"):
            b = bare(r.get("v", ""))
            if b and b != bare(v):
                formy.setdefault(b, []).append((l, r.get("v", ""), "форма в %s %s «%s» (%s)" % (l, v, w.get("gloss", ""), r.get("source", "")), "форма"))
    vsego = sovp = 0
    # 13.12: где ещё в МОИХ строках стоит та же форма. Повод: *yallë* «созывал» в Фаусте 1049 —
    # а 11.12 я уже вывел то же *yallë* в «Трактате» 6.1271; `moyo_slovo` по форме нашёл бы его сразу.
    moi = {}
    if not podozr and not mnogo:
        for kde, txt, _ in [("Фауст " + a_, b_, c_) for a_, b_, c_ in stroki_fausta(1, 99999)] + [("ТЛФ " + a_, b_, c_) for a_, b_, c_ in stroki_tlf()]:
            for w in re.findall(r"[^\W\d_]+", txt):
                moi.setdefault(bare(w), []).append(kde)
    for nom, tekst, razdel in stroki:
        if mnogo:
            for slovo in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", tekst):
                b = bare(slovo)
                if b in STOP:
                    continue
                zn = {}
                for l, v, g, ust in golovy.get(b, []):
                    vv = v.strip("-¹²³⁴ ")
                    if ust or l not in ("q", "nq", "mq") or not g or g == "[unglossed]":
                        continue
                    if dier(vv.lower()) != dier(slovo.lower()):
                        continue              # только точное написание (без учёта ë/e и регистра)
                    klyuch = (re.findall(r"[a-z]{3,}", g.lower()) or [g])[0]
                    zn.setdefault(klyuch, []).append("%s %s «%s»" % (l, v, g[:40]))
                if len(zn) >= 2:
                    sovp += 1
                    print("%s  %-14s %s" % (nom, slovo, " | ".join(x[0] for x in zn.values())))
            continue
        if podozr:
            for slovo in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", tekst):
                b = bare(slovo)
                if b in STOP:
                    continue
                kand = [(b, "")] + [(st, " [по основе: %s]" % st) for st in osnovy(b)]
                for l, v, g, ust, po in [(l_, v_, g_, u_, p_) for bb, p_ in kand for l_, v_, g_, u_ in golovy.get(bb, [])]:
                    if ust and not s_ustar:
                        continue
                    if po and v.rstrip("¹²³⁴ ").endswith("-"):
                        continue          # падежная форма — не глагол
                    if l in ("q", "nq", "mq") and g and g != "[unglossed]" and not upomyanut(g, razdel):
                        sovp += 1
                        vv = v.strip("-¹²³⁴ ")
                        metka = ""
                        if vv.lower() == slovo.lower() and vv != slovo and vv[:1].isupper() != slovo[:1].isupper():
                            metka = " [только регистр]"
                        elif dier(vv.lower()) != dier(slovo.lower()):     # ë/e, ö/o — только написание, не метка
                            metka = " [только ударение/знак]"
                        if po:
                            metka = po
                        print("%s  %-14s ~ %-3s %-16s %s%s%s" % (nom, slovo, l, v, ust, g, metka))
            continue
        print("== %s: %s" % (nom, tekst))
        for slovo in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", tekst):
            vsego += 1
            b = bare(slovo)
            if b in STOP and not vse:
                continue
            h = golovy.get(b, [])
            f = formy.get(b, [])
            gde = sorted(set(moi.get(b, [])) - {"Фауст " + nom, "ТЛФ " + nom})
            if not h and not f and not gde:
                continue
            sovp += 1
            print("  %s" % slovo + (("   [у меня ещё: %s%s]" % (", ".join(gde[:6]), " …" if len(gde) > 6 else "")) if gde else ""))
            for l, v, g, ust in h:
                print("      %-3s %-18s %s%s" % (l, v, ust, g))
            vidno = set()
            for l, v, g, _ in f:
                klyuch = g.rsplit(" (", 1)[0]          # одна статья — одна строка, источники вместе
                if klyuch in vidno:
                    continue
                vidno.add(klyuch)
                ist = [gg.rsplit(" (", 1)[1].rstrip(")") for ll, vv, gg, _ in f if gg.rsplit(" (", 1)[0] == klyuch]
                print("      %-3s %-18s %s (%s)" % (l, v, klyuch, "; ".join(ist)))
    if podozr:
        print("подозрительных совпадений (глосса нет в заметке): %d" % sovp)
    elif mnogo:
        print("слов с несколькими значениями: %d" % sovp)
    else:
        print("слов: %d; совпавших с заглавием или формой Eldamo: %d" % (vsego, sovp))

if __name__ == "__main__":   # 20.12: чтобы sloj_znacheniya.py мог взять функции
    main()
