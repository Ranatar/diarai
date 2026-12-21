"""antecedent.py N M — к кому прилипнет местоимение-окончание (свод стр. 65).

Запуск:
  python3 -I proekty/instrumenty/antecedent.py 1416 1424

Для каждого стиха «Фауста» N..M, где есть слово на -s / -ntë / -ltë (кандидат в глагол с местоимением-окончанием),
печатает этот стих и до трёх предыдущих квенийских стихов, а в них помечает [[так]] слова без падежных окончаний —
кандидатов в подлежащие. Читатель квенья отнесёт окончание к ближайшему подходящему ПОДЛЕЖАЩЕМУ; дополнение
(тоже без окончания!) в кандидаты попадает, и отличить его — дело глаз. Прибор не судит: он только заставляет
задать вопрос вслух.

Эвристика без словаря: «без падежа» — не оканчивается на -o, -on, -n, -nna, -nnar, -llo, -llon, -ssë, -ssen,
-nen, -inen, -va, -vë и не служебное слово. Ложных кандидатов много — так и задумано.

14.12.2026, пробуждение 00:07. Зачем: правило 65 записано в 00:38 и за час нарушено ещё четыре раза
(1298 *Ronganes* — скрипка; 1360 *alyuvas* — здоровье; 1422 *cavuvas* — дополнение принято за подлежащее;
991 — найдено досмотром). Шпаргалка перед куском не помогла: правило я помнил, а считал на глаз.
"""
import os, re, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
if len(sys.argv) < 3:
    print(__doc__); sys.exit(1)
n1, n2 = int(sys.argv[1]), int(sys.argv[2])

SLUZH = set("""i ar mal an ve sië tá sí sís sinomë qui yá ma manen mana ya ye sa ta tana sina sana nai á áva áldë
lá ui uin uir ná nár nánë náner nát mi et ó yó os or pá nu tenna rië illi ilyë ilya ilquen mo nin men ven lyen tyen
le lye lyë tye me ve se te tai sen ten hya yando yú tensi néya andavë faren""".split())
CASE = re.compile(r"(o|on|n|nna|nnar|llo|llon|ssë|ssen|nen|inen|va|vë|lë)$")
VERB = re.compile(r"\w+(s|ntë|ltë)$")

rows = []
for l in open(os.path.join(root, "proekty/faust-kvenya/README.md"), encoding="utf-8"):
    m = re.match(r"^> (?:[A-ZÄÖÜ ]+\.\s*)?(.*?)\s+\((\d+)(?:[–-]\d+)?: (.*)\)\s*$", l.rstrip("\n"))
    if m:
        q = re.sub(r"[*«»()]", "", m.group(1)).strip()
        rows.append((int(m.group(2)), q, m.group(3)))
idx = {n: i for i, (n, _, _) in enumerate(rows)}


def mark(q):
    out = []
    for w in q.split():
        core = re.sub(r"[^\wëéáíóú-]", "", w)
        if core and core.lower() not in SLUZH and not CASE.search(core.lower()) and len(core) > 2 and not VERB.match(core.lower()):
            out.append("[[" + w + "]]")
        else:
            out.append(w)
    return " ".join(out)


seen = 0
for n, q, de in rows:
    if not (n1 <= n <= n2):
        continue
    verbs = [w for w in re.findall(r"[\wëéáíóú]+", q) if VERB.match(w.lower()) and w.lower() not in SLUZH and len(w) > 3]
    if not verbs:
        continue
    seen += 1
    print("== %d  %s   ← %s" % (n, q, ", ".join(verbs)))
    print("   нем.: %s" % de)
    i = idx[n]
    for j in range(max(0, i - 3), i):
        print("   %5d  %s" % (rows[j][0], mark(rows[j][1])))
    print("   %5d  %s" % (n, mark(q)))
    print("   ВОПРОС: к какому [[подлежащему]] прилипнет %s? Совпадает ли с немецким er/sie/es/sie?" % "/".join(verbs))
print("\nстихов с окончаниями: %d" % seen)
