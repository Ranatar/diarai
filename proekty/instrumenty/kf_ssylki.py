"""kf_ssylki.py — ссылки «kvenya-formy.md, стр. N» в моих переводах: что СЕЙЧАС стоит в строке N.

Запуск: python3 -I proekty/instrumenty/kf_ssylki.py [--vse]
  без ключа — только ссылки, где рядом (до 120 знаков перед) назван `kvenya-formy`;
  --vse — и голые «стр. N» в тех же строках таблицы/абзацах после первой ссылки на kvenya-formy (шумно).

Печатает: файл, место (номер положения ТЛФ или стих «Фауста»), 70 знаков перед ссылкой и начало строки N заметки.
Смотреть глазом: совпадает ли тема.

22.12.2026, пробуждение 00:08: проверяющий пачки 7 нашёл, что номера строк `notes/kvenya-formy.md`
сдвинулись на 3 (вставка строк в таблицу): «стр. 48» (*uir*) стала 51, «стр. 59» (*ambë … epë*) — 62,
«стр. 41» (*-ua*) — 44. Ссылка по номеру строки ломается от каждой вставки; этот прибор — чтобы видеть, какие.
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
KF = open(os.path.join(ROOT, "notes", "kvenya-formy.md"), encoding="utf-8").read().split("\n")
vse = "--vse" in sys.argv
FILES = ["proekty/tractatus-quenya/stranica.md", "proekty/faust-kvenya/README.md"]
n = 0
for f in FILES:
    mesto = ""
    for line in open(os.path.join(ROOT, f), encoding="utf-8"):
        if line.startswith("| "):
            mesto = "ТЛФ " + line.split(" | ")[0][2:].strip()
        m0 = re.search(r"\((\d{3,4}):", line) if line.startswith("> ") else None
        if m0:
            mesto = "Фауст " + m0.group(1)
        seen_kf = False
        for m in re.finditer(r"стр\. (\d+)", line):
            before = line[max(0, m.start() - 120):m.start()]
            if "kvenya-formy" in before:
                seen_kf = True
            elif not (vse and seen_kf):
                continue
            k = int(m.group(1))
            cel = KF[k - 1][:90] if 0 < k <= len(KF) else "(НЕТ ТАКОЙ СТРОКИ)"
            n += 1
            print(f"{f.split('/')[1][:9]} {mesto[:14]:14} стр.{k:<3} …{line[max(0, m.start() - 70):m.start()]}")
            print(f"{'':30}→ {cel}")
print(f"ссылок: {n}")
