"""omonim.py — не совпадает ли слово моих квенийских строк с другим засвидетельствованным словом.

  python3 -I proekty/instrumenty/omonim.py N M          — стихи «Фауста» N–M (строки «> ***…***  (N: …)» в README)
  python3 -I proekty/instrumenty/omonim.py --tekst "…"   — любой квенийский текст
  --vse — не пропускать служебные слова (STOP)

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
    out = []
    for line in open(README, encoding="utf-8"):
        mm = re.match(r"^> .*?\*\*\*(.+?)\*\*\*\s+\((\d+)(?:–\d+)?:", line)
        if mm and n <= int(mm.group(2)) <= m:
            out.append((mm.group(2), mm.group(1)))
    return out

def main():
    a = sys.argv[1:]
    vse = "--vse" in a
    a = [x for x in a if x != "--vse"]
    if not a:
        print(__doc__); return
    if a[0] == "--tekst":
        stroki = [("—", " ".join(a[1:]))]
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
        golovy.setdefault(bare(v), []).append((l, v, w.get("gloss", ""), "статья"))
        for r in w.findall("ref"):
            b = bare(r.get("v", ""))
            if b and b != bare(v):
                formy.setdefault(b, []).append((l, r.get("v", ""), "форма в %s %s «%s» (%s)" % (l, v, w.get("gloss", ""), r.get("source", "")), "форма"))
    vsego = sovp = 0
    for nom, tekst in stroki:
        print("== %s: %s" % (nom, tekst))
        for slovo in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", tekst):
            vsego += 1
            b = bare(slovo)
            if b in STOP and not vse:
                continue
            h = golovy.get(b, [])
            f = formy.get(b, [])
            if not h and not f:
                continue
            sovp += 1
            print("  %s" % slovo)
            for l, v, g, _ in h:
                print("      %-3s %-18s %s" % (l, v, g))
            vidno = set()
            for l, v, g, _ in f:
                klyuch = g.rsplit(" (", 1)[0]          # одна статья — одна строка, источники вместе
                if klyuch in vidno:
                    continue
                vidno.add(klyuch)
                ist = [gg.rsplit(" (", 1)[1].rstrip(")") for ll, vv, gg, _ in f if gg.rsplit(" (", 1)[0] == klyuch]
                print("      %-3s %-18s %s (%s)" % (l, v, klyuch, "; ".join(ist)))
    print("слов: %d; совпавших с заглавием или формой Eldamo: %d" % (vsego, sovp))

main()
