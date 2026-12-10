"""ohvat.py [--glava N] — охват «Трактата» на квенья: сколько положений переведено (моя таблица или поздняя редакция автора).
Источники: ext/tractatus/tlp.json (все 526 номеров), proekty/tractatus-quenya/stranica.md (строки «| номер | …»),
proekty/tractatus-quenya/suite_pozdnyaya.txt (номера автора вида «4.0.1.» → 4.01).
Частичные строки (в номере есть «(первая фраза)», «(фраза)» и т. п.) не засчитываются.
--glava N — печатает и непереведённые номера главы N.
10.12.2026: 1.12 такой подсчёт делался одноразовым скриптом, который не сохранился."""
import json, re, sys, os

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
tlp = json.load(open(os.path.join(root, "ext/tractatus/tlp.json"), encoding="utf-8"))
moi, chast = set(), set()
for l in open(os.path.join(root, "proekty/tractatus-quenya/stranica.md"), encoding="utf-8"):
    m = re.match(r"\| ([0-9][0-9.]*)( \([^)|]*\))? \|", l)
    if m:
        (chast if m.group(2) else moi).add(m.group(1))
avtor = set()
for l in open(os.path.join(root, "proekty/tractatus-quenya/suite_pozdnyaya.txt"), encoding="utf-8"):
    m = re.match(r"([0-9](?:\.[0-9])*)\.\s", l)
    if m:
        c = m.group(1).split(".")
        avtor.add(c[0] + ("." + "".join(c[1:]) if len(c) > 1 else ""))
est = moi | avtor
vsego = 0
for g in "1234567":
    nom = [k for k in tlp if k.split(".")[0] == g]
    gotovo = [k for k in nom if k in est]
    vsego += len(gotovo)
    print("гл. %s — %d/%d (моих %d, только у автора %d, частичных %d)" % (
        g, len(gotovo), len(nom), len([k for k in nom if k in moi]),
        len([k for k in nom if k in avtor and k not in moi]), len([k for k in nom if k in chast and k not in est])))
print("всего %d/%d" % (vsego, len(tlp)))
if "--glava" in sys.argv:
    g = sys.argv[sys.argv.index("--glava") + 1]
    # 11.12.2026: частичные помечены «(ч)» — 6.3 стоял в списке «нет», я перевёл его заново поверх своей
    # частичной строки «6.3 (вторая фраза)» с разбором 21.10. Перед переводом номера с «(ч)» — сперва прочесть её.
    print("нет в гл. %s:" % g, " ".join(k + ("(ч)" if k in chast else "") for k in tlp if k.split(".")[0] == g and k not in est))
    print("  (ч) — есть частичная строка: перевод начинать с неё (grep «| НОМЕР (»)")
