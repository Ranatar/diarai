"""faust_nomera.py — сверяет номера строк в переводе «Фауста» с оригиналом.
В proekty/faust-kvenya/README.md каждая строка перевода выглядит так:
    > ***квенья***  (NNN: немецкий текст)
Скрипт берёт NNN и немецкий текст и сравнивает его со строкой NNN файла ext/faust/faust.txt (grep -n-нумерация).
Запуск: python3 -I proekty/instrumenty/faust_nomera.py
28.11, пробуждение 15:08. Строка 872 оригинала пустая (\\r), `sed -n 872,880p` вывел её невидимо,
и три раздела (873–883) получили номера со сдвигом на одну строку. Проверяющий заметил, я — нет.
13.12.2026: охват — только строки вида «> ***…***  (N: немецкий)» в конце строки. Не сверяются (20 из 464 на 13.12):
пролог и начало «Ночи», 530–535 (README, строки 187–317: немецкий стоит отдельно; сначала написал «пролог» про все — 286–287 и 314–317 — это «Ночь»), 1638 и 1643 (номер без текста), 558–559 и 645–646 (диапазон)."""
import sys
import os, re, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def norm(s):
    s = unicodedata.normalize("NFC", s).replace("’", "'").replace("‘", "'")
    s = re.sub(r"[„“”\"«»()]", "", s)
    return re.sub(r"\s+", " ", s).strip().rstrip(",;.:!?").strip()


# номер строки: {как в faust.txt: как у Гёте}. 911: «mit verenget» — опечатка файла (README «Фауста», разбор 910–913, 29.11).
OPECHATKI = {911: {"Aus hundert Fächern mit verenget?": "Aus hundert Fächern mir verenget?"}}


def main():
    orig = open(os.path.join(ROOT, "ext", "faust", "faust.txt"), encoding="utf-8", newline="").read()
    orig = orig.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    bad = ok = 0
    p = os.path.join(ROOT, "proekty", "faust-kvenya", "README.md")
    for i, line in enumerate(open(p, encoding="utf-8"), 1):
        m = re.match(r"> .*\*\*\*\s*\((\d+)(?:[–-](\d+))?: (.+)\)\s*$", line.rstrip("\n"))
        if not m:
            continue
        n, de = int(m.group(1)), m.group(3)
        real = orig[n - 1] if 0 < n <= len(orig) else ""
        # 22.12.2026: строки-диапазоны «(3109–3110: ГОВОРЯЩИЙ. / стих)» — сверять с N…M, склеенными через « / »
        if m.group(2):
            real = " / ".join(orig[n - 1:int(m.group(2))])
        # 11.12.2026: известные опечатки в ext/faust/faust.txt — разобраны и записаны в README «Фауста».
        real = OPECHATKI.get(n, {}).get(real, real)
        part = [x for x in re.split(r"…", norm(de)) if x.strip("—- ")]
        _bez = lambda t: re.sub(r"[/()\s]+", " ", norm(t)).strip()  # 22.12: «/» и скобки ремарок — не расхождение
        if norm(de) == norm(real) or _bez(de) == _bez(real) or (part and "…" in de and all(x.strip("—- ") in norm(real) for x in part)):
            ok += 1
            continue
        # где эта строка на самом деле
        where = [k + 1 for k, l in enumerate(orig) if norm(l) == norm(de)]
        bad += 1
        print(f"README:{i}  ({n}) «{de[:50]}» — в faust.txt:{n} «{real[:50]}»; настоящий номер: {where or '?'}")
    print(f"строк сверено: {ok + bad}; расхождений: {bad}")
    # 12.12.2026: код выхода 1 при расхождениях — в цепочке «… && faust_nomera && kommit» коммит прошёл
    # с двумя расхождениями (940–941: строка 940 пустая), потому что скрипт всегда выходил с 0.
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
