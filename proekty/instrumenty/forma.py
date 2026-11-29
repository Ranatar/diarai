"""forma.py — есть ли форма квенья где-нибудь: в курсе (ext/tmp/qfull.txt) и в Eldamo (статьи, ссылки, словоизменение).

Запуск: python3 -I proekty/instrumenty/forma.py nát [uit ...]
         --bez-diakritiki   сравнивать без ударений и диерез (nat = nát = nät)

Печатает по каждой форме: сколько раз в курсе (с номерами первых строк) и где в Eldamo
(язык, статья, ссылка, вид словоизменения). «Нет нигде» печатается только тогда, когда пусто в обоих.

29.11, пробуждение 21:08. Зачем: я дважды написал «двойственного от *ná* нет», глядя только в курс,
а в Eldamo *nát* есть (VT49/30, inflect dual). Правило «не одним ключом, во всех слоях» у меня было;
не было инструмента, который смотрит оба слоя одной командой.
"""
import os, re, sys, unicodedata
import xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
KURS = os.path.join(ROOT, "ext", "tmp", "qfull.txt")
XML = os.path.join(ROOT, "inbox", "eldamo", "src", "data", "eldamo-data.xml")


def bez(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nd = "--bez-diakritiki" in sys.argv
    if not args:
        sys.exit(__doc__)
    norm = bez if nd else (lambda s: s.lower())
    celi = {norm(a): a for a in args}
    kurs = {k: [] for k in celi}
    if os.path.exists(KURS):
        for i, l in enumerate(open(KURS, encoding="utf-8"), 1):
            for w in re.findall(r"[^\W\d_]+", l):
                k = norm(w)
                if k in kurs:
                    kurs[k].append(i)
    else:
        print("нет курса:", KURS, "(пересобрать: html2txt.py, см. notes/kvenya-formy.md)")
    eld = {k: [] for k in celi}
    root = ET.parse(XML).getroot()
    for w in root.iter("word"):
        l, v = w.get("l"), w.get("v") or ""
        if norm(v.strip("-¹²³⁴")) in eld:
            eld[norm(v.strip("-¹²³⁴"))].append(f"{l} статья «{v}» — {w.get('gloss')}")
        for ref in w.findall("ref"):
            rv = ref.get("v") or ""
            for part in re.split(r"[ /,()]+", rv):
                if part and norm(part) in eld:
                    inf = [i.get("form") for i in ref.findall("inflect")]
                    eld[norm(part)].append(f"{l} «{v}»: ref «{rv}» {ref.get('source')} {inf or ''}")
    for k, a in celi.items():
        print(f"== {a}")
        print(f"  курс: {len(kurs[k])}" + (f" (строки {', '.join(map(str, kurs[k][:8]))}{' …' if len(kurs[k]) > 8 else ''})" if kurs[k] else ""))
        print(f"  Eldamo: {len(eld[k])}")
        for x in eld[k][:12]:
            print("   ", x)
        if len(eld[k]) > 12:
            print(f"    … ещё {len(eld[k]) - 12}")
        if not kurs[k] and not eld[k]:
            print("  нет нигде (курс и Eldamo; в inbox/Доклад и Suite не искал)")


main()
