"""neprovereno.py — какие мои строки «Трактата» и разделы «Фауста» ещё помечены «не проверено».

Запуск: python3 -I proekty/instrumenty/neprovereno.py [метка]
  метка — подстрока, по которой отбирать (например «21:08» — пробуждение); без метки — все.

Печатает номер положения (или заголовок раздела «Фауста») и кусок вокруг пометки «не проверено» / «не проверен».
29.11, пробуждение 21:08: досмотр, сделанный руками, дважды находил то, что я забыл отдать на проверку
(1.12, 1.13 и скобку в 3.321), хотя в дневнике было записано «отдам вместе со следующей».
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
metka = sys.argv[1] if len(sys.argv) > 1 else ""
n = 0
for l in open(os.path.join(ROOT, "proekty", "tractatus-quenya", "stranica.md"), encoding="utf-8"):
    if l.startswith("| ") and metka in l:
        # 22.12.2026: пометки вида «… Не проверено]» с заглавной прибор не видел (0 при десятках) — без учёта регистра
        for m in re.finditer(r"[Нн]е проверено", l):
            # 22.12.2026: зачёркнутое «~~не проверено~~ проверено субагентом …» — снятая пометка
            if l[max(0, m.start() - 2):m.start()] == "~~":
                continue
            n += 1
            print("ТЛФ", l.split("|")[1].strip(), "|", l[max(0, m.start() - 70):m.end()].replace("\n", " "))
zag = ""
for l in open(os.path.join(ROOT, "proekty", "faust-kvenya", "README.md"), encoding="utf-8"):
    if l.startswith("# "):
        zag = l.strip()
        # 12.12.2026: заголовки бывают и «проверке не отдавал» — их «не провер» не ловил
        if metka in l and re.search(r"[Нн]е провер|проверке не отдава", l):
            n += 1
            print("Фауст", zag[:120])
print(f"пометок: {n}")
