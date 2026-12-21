"""osnovy.py — падежная форма, построенная от именительного, когда у слова особая основа (Eldamo, атрибут stem).

Запуск:
  python3 -I proekty/instrumenty/osnovy.py            # весь «Фауст» и «Трактат»
  python3 -I proekty/instrumenty/osnovy.py 1447 1454  # только эти стихи «Фауста»

Берёт из ext/tmp/qm/eldamo-0.8.14.xml все слова q/nq/mq с атрибутом stem (Anar — Anár-, tál — tal-, nér — ner-…).
Для каждого моего квенийского слова: если оно = заглавие + падежное/притяжательное окончание (-o, -en, -nna, -ssë, -nya…)
и НЕ начинается с основы — печатает: «Anaro ← Anar, основа Anár-».
Ложные срабатывания будут (сложные слова, другое слово с тем же началом) — решать глазами.

15.12.2026, пробуждение 00:07. Зачем: проверяющий нашёл *Anaro* (надо *Anáro*: основа *Anár-*) в «Фаусте» 1449;
досмотр нашёл ещё «Фауст» 966 *Anaren* и «Трактат» 6.3611 *Anaro* — причём мой первый досмотр «Трактата»
был grep'ом с шаблоном, который таблицу не видел. Род ошибки — «форма от именительного при особой основе».
(15.12, позже: проверяющий нашёл *lírerya* при *lírë* (líri-) — прибор его не видел, потому что перед окончанием ë → e;
теперь сравнивает и так.)

Первый прогон (15.12, 00:3x): 21 форма; исправлено 9 (Фауст 539 nengwinen, 651 hyerunen, 1399 carmendi, 1461 palwi;
ТЛФ 5.154 cornion, uncussë, uncunna; 6.341 neltildion, cantildion). ИЗВЕСТНЫЕ ЛОЖНЫЕ (сверено по Eldamo):
aranion, arano (Q aran без основы; у Толкина *aranion*, *arano* PE23/134); astossë/astonen (asto¹ «dust» без основы; astu- — у asto² «bone»);
ehten (нкв. ehten «spectacle»); lómessë/lómello (Q lómë без основы); maloron (нкв. malo «moth»); sundonen (sundo + -nen);
ómanen (óma «voice» + -nen). lissetya (Q lissë² «grace», у Толкина *lisseo* — основа lisse-; lissi- — у lissë¹ «sweet»); sinter (прош. мн. от *ista-*, не *sintë* «esteem»); alassë (Q *alassë* «joy», не нкв. *alas*); aratë (мн. от *arata*, не ᴹQ *arat*); astollo (*asto¹*). equesi/equesion — строки АВТОРА (у Толкина equessi, WJ/392; его фраз не переделываю).
"""
import os, re, sys
import xml.etree.ElementTree as ET

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
xmlp = os.path.join(root, "ext", "tmp", "qm", "eldamo-0.8.14.xml")

def chist(s):
    return re.sub(r"[*\-¹²³⁴⁵⁶⁷⁸⁹⁰()\s]", "", s)

lemmy = []   # (v, stem, lang)
for ev, el in ET.iterparse(xmlp, events=("end",)):
    if el.tag == "word":
        st = el.get("stem")
        if st and el.get("l") in ("q", "nq", "mq"):
            v = chist(el.get("v", ""))
            for s1 in st.split(","):
                s1 = chist(s1)
                if v and s1 and v != s1 and len(v) >= 2:
                    lemmy.append((v, s1, el.get("l")))
        el.clear()

n1 = n2 = None
if len(sys.argv) >= 3:
    n1, n2 = int(sys.argv[1]), int(sys.argv[2])

stroki = []  # (метка, квенья)
fr = os.path.join(root, "proekty", "faust-kvenya", "README.md")
LINE = re.compile(r"^> (.*?)\s+\((\d+)(?:[–-]\d+)?: (.*)\)\s*$")
for l in open(fr, encoding="utf-8"):
    m = LINE.match(l.rstrip("\n"))
    if m:
        num = int(m.group(2))
        if n1 is None or n1 <= num <= n2:
            stroki.append((f"Фауст {num}", m.group(1).replace("*", "")))
if n1 is None:
    tr = os.path.join(root, "proekty", "tractatus-quenya", "stranica.md")
    for l in open(tr, encoding="utf-8"):
        if l.startswith("| "):
            cols = l.split(" | ")
            if len(cols) >= 3:
                m = re.search(r"\*((?:\\\*|[^*])*)\*", cols[2])
                if m:
                    stroki.append((f"ТЛФ {cols[0][2:].strip()}", m.group(1)))

OKON = set("o on n en in nna nnar llo llon ssë ssen ssë nen inen va vë wa wë i ë r ion ron s nya rya lya tya mmo lmo lvo nyo ryo".split())
# 15.12: и слитые с последней согласной основы (oron + nnar → *oronnar*, а надо *orontinnar*, «Фауст» 1242)
OKON |= {"nar", "na", "lon", "lo", "sen", "së", "innar", "illon", "issen"}
# заглавия короче 4 букв (sin, san, nan, mar, nó…) дают сплошной шум: sinë, sanen, nanwa — другие слова
lemmy = [x for x in lemmy if len(x[0]) >= 4]
from collections import defaultdict
gde = defaultdict(list)
for metka, kv in stroki:
    for w in re.findall(r"[A-Za-zÁÉÍÓÚáéíóúëäöüÄËÖÜ]+", kv):
        for v, st, lang in lemmy:
            ve = v[:-1] + "e" if v.endswith("ë") else v   # перед окончанием ë пишется e: lírë → lírerya
            hit = None
            for vv in {v, ve}:
                if len(w) > len(vv) and w.startswith(vv) and not w.startswith(st) and w[len(vv):] in OKON:
                    hit = vv
            if hit:
                # только «заглавие + падежное окончание»: сложные слова (equestehta, nanparta) не ловить
                gde[(w, lang, v, st)].append(metka)
for (w, lang, v, st), ms in sorted(gde.items(), key=lambda x: x[0][2]):
    print(f"{w:<18} ← {lang} {v}, основа {st}-   [{len(ms)}] {', '.join(ms[:6])}{' …' if len(ms) > 6 else ''}")
print(f"\nстрок: {len(stroki)}; разных подозрительных форм: {len(gde)}; слов с особой основой (от 4 букв): {len(lemmy)}")
