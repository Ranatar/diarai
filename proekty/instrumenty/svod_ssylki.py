"""svod_ssylki.py — к чему ведут мои ссылки «свод стр. N» (номер строки notes/kvenya-formy.md).

Запуск: python3 -I proekty/instrumenty/svod_ssylki.py [файл] [метка-начала]
  файл — по умолчанию proekty/faust-kvenya/README.md;
  метка-начала — подстрока, с которой начинать (например заголовок блока «строки 3346–3365»).
Печатает: N, заголовок строки свода N и кусок перед ссылкой — тему, о которой я говорил.
Сверять глазами: совпадает ли тема с заголовком. Совпадение номера ничего не значит.

22.12.2026, пробуждение 21:07 (rody-oshibok, набл. 40): в трёх кусках «Фауста» я ссылался на свод
номером строки КРАТКОГО свода (kvenya-kratko.md, сдвиг на 5) — 6 неверных ссылок из 29, все выглядели
проверенными. Контрольный образец: в README «Фауста» ссылка «свод стр. 59» должна вести
к «Артикль при имени с родительным…».
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
fn = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "proekty", "faust-kvenya", "README.md")
start = sys.argv[2] if len(sys.argv) > 2 else ""
F = open(os.path.join(ROOT, "notes", "kvenya-formy.md"), encoding="utf-8").read().split("\n")
t = open(fn, encoding="utf-8").read()
if start:
    i = t.find(start)
    if i < 0:
        sys.exit(f"метка «{start}» не найдена")
    t = t[i:]
n = 0
for m in re.finditer(r"свод[^)\]\n]{0,3}стр\. (\d+)|стр\. (\d+) свода", t):  # 23.12: и «стр. N свода» — так велит раздел, а прибор этого не видел
    k = int(m.group(1) or m.group(2))
    line = F[k - 1] if 0 < k <= len(F) else ""
    title = line.split("|")[1].strip()[:55] if line.startswith("|") else "(не строка таблицы!)"
    ctx = t[max(0, m.start() - 70):m.start()].replace("\n", " ")
    n += 1
    print(f"{k:3} [{title}] <- …{ctx[-65:]}")
print(f"ссылок: {n}. Совпадение номера — не проверка: сверить тему с заголовком.")
