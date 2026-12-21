"""shpargalka.py — какие правила моей шпаргалки (notes/kvenya-formy.md) касаются этой квенийской строки.

Запуск:
  python3 -I proekty/instrumenty/shpargalka.py "Si cenilvë sallo, i hanyalvë … ú rastiéno men."
  python3 -I proekty/instrumenty/shpargalka.py --tlf 4.02      # взять квенья из строки таблицы «Трактата»

Для каждого слова строки ищу в шпаргалке строки таблицы, где курсивом стоит слово с той же основой
(общее начало не короче 4 букв, или слово целиком, если оно короче). Печатаю номер строки шпаргалки и её начало.

29.11, пробуждение 21:08. Зачем: за один вечер проверяющие трижды нашли нарушение правила, которое уже было
записано в шпаргалке, — *intë* как «друг друга» (стр. 29), *rasta-* с дательным лица (стр. 25), *mauya* без
дательного. Правило было, но при письме я его не вспоминал. Этот скрипт вспоминает за меня; он не судит,
верна ли строка, а только показывает, какие правила к ней прочесть.
"""
import os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(ch for ch in w if unicodedata.category(ch) != "Mn")


def osnova_sovpadaet(a, b):
    a, b = norm(a), norm(b)
    if min(len(a), len(b)) < 4:
        return a == b
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n >= 4


# Правила, которые срабатывают на окончание, а не на основу (29.11: строку 31 о герундии скрипт не показал
# для *estië*, потому что искал только по основе). Слово строки → ключ, который ищется в тексте строки шпаргалки.
OKONCHANIYA = [
    (r"(?<![aeiouáéíóú])i[eéë](?:no|nen|nna|llo|ssë|va|r|ron)?$", "ерунди"),   # герундий -ië
    (r"(?:a|i)ina$|ainë$|inë$", "традательн"),                                   # страдательное причастие
    (r"ila$|ilë$", "ействительн"),                                               # действительное причастие
    (r"^ui[a-zë]*$|^ú(?:va|në|ië)$", "ui-"),                                     # отрицательный глагол
    (r"[^aeiouáéíóú\W]e?va$", "Удлинение перед"),                            # притяжательный -va: удлинение (стр. 39)
]


def stroki_shpargalki():
    out = []
    for i, l in enumerate(open(os.path.join(ROOT, "notes", "kvenya-formy.md"), encoding="utf-8"), 1):
        if not l.startswith("| ") or l.startswith("| Что"):
            continue
        slova = set()
        for kurs in re.findall(r"\*+([^*]+)\*+", l):
            for w in re.findall(r"[A-Za-zÀ-ÿëéáíóúä\-]+", kurs):
                w = w.strip("-")
                if len(w) >= 2:
                    slova.add(w)
        out.append((i, l.strip(), slova))
    return out


def iz_tablicy(nomer):
    for l in open(os.path.join(ROOT, "proekty", "tractatus-quenya", "stranica.md"), encoding="utf-8"):
        if l.startswith(f"| {nomer} |") or l.startswith(f"| {nomer} "):
            c = re.split(r"(?<!\\)\|", l)  # 22.12: «\|» в формулах — не граница столбца
            m = re.match(r"\s*\*((?:\\\*|[^*])+)\*", c[3])
            return m.group(1) if m else ""
    sys.exit(f"нет строки {nomer}")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    tekst = iz_tablicy(sys.argv[2]) if sys.argv[1] == "--tlf" else " ".join(sys.argv[1:])
    slova = sorted(set(re.findall(r"[A-Za-zÀ-ÿëéáíóúä]+", tekst)), key=norm)
    pravila = stroki_shpargalki()
    naideno = {}
    for w in slova:
        for i, l, s in pravila:
            hit = [x for x in s if osnova_sovpadaet(w, x)]
            if hit:
                naideno.setdefault(i, (l, set()))[1].add(w)
        for rx, klyuch in OKONCHANIYA:
            if re.search(rx, norm(w)):
                for i, l, s in pravila:
                    if klyuch in l:
                        naideno.setdefault(i, (l, set()))[1].add(w + " (окончание)")
    print("строка:", tekst[:200])
    for i in sorted(naideno):
        l, ws = naideno[i]
        print(f"\nкурс-шпаргалка, стр. {i} (из-за: {', '.join(sorted(ws))}):\n  {l[:300]}")
    print(f"\nправил задето: {len(naideno)}; слов в строке: {len(slova)}. Прочесть задетые правила целиком: notes/kvenya-formy.md")


main()
