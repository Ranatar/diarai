"""tractatus_nem.py — сверяет немецкую колонку таблицы «Трактата» с оригиналом (ext/tractatus/tlp.json, Gutenberg 5740).
Строка таблицы: | номер [пометка] | немецкий | квенья | русский |. Если в номере есть пометка («первая фраза» и т. п.),
немецкий может быть частью положения — тогда достаточно, чтобы он входил в оригинал.
Запуск: python3 -I proekty/instrumenty/tractatus_nem.py
28.11, пробуждение 15:08: в 3.313 я поставил в немецкую колонку свои кавычки вокруг «Satzvariable».
Пара к faust_nomera.py.
Первый прогон 28.11: 159 строк, 115 совпали целиком, 34 выдержки (из них ~20 без пометки в номере — оформление, не ошибка),
10 «расхождений» — все артефакты источника: двойные слова-правки Gutenberg (MasstabMassstab, methaphysischesmetaphysisches),
обратные слэши, сознательно выпущенная скобка (3.321), строка «7 ′». Ошибок текста не найдено."""
import os, re, json, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"%[^%]*?png—", " ", s)            # метки страниц Gutenberg
    s = re.sub(r"\d+pt % enlarge to make the last (?:line|word) fit", " ", s)  # служебные пометки вёрстки
    s = s.replace("$", "").replace("nameName", "Name")
    s = s.replace("ß", "ss").replace("’", "'")
    s = re.sub(r"[„“”\"«»]", "", s)
    s = re.sub(r"\s*[—–-]\s*", "-", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([.,;:!?)])", r"\1", s)
    return re.sub(r"\(\s+", "(", s)


def main():
    tlp = json.load(open(os.path.join(ROOT, "ext", "tractatus", "tlp.json"), encoding="utf-8"))
    p = os.path.join(ROOT, "proekty", "tractatus-quenya", "stranica.md")
    ok = bad = chast = 0
    for i, line in enumerate(open(p, encoding="utf-8"), 1):
        if not line.startswith("| "):
            continue
        c = line.split(" | ")
        if len(c) < 4 or re.search(r"[Ѐ-ӿ]", c[1]):   # вторая колонка — немецкий, не русский
            continue
        m = re.match(r"\|\s*(\d(?:\.\d+)?)\s*(.*)$", c[0])
        if not m or m.group(1) not in tlp:
            continue
        num, mark = m.group(1), m.group(2).strip()
        de, real = norm(c[1]), norm(tlp[num]["G"])
        parts = [x.strip(" .-") for x in de.split("…") if x.strip(" .-")]
        if de == real:
            ok += 1
            continue
        if parts and all(x in real for x in parts):
            chast += 1
            if not mark and "…" not in de:
                print(f"stranica:{i}  {num}: выдержка без пометки в номере — «{de[:60]}…»")
            continue
        bad += 1
        print(f"stranica:{i}  {num} {mark}\n   у меня: {de[:150]}\n   ориг.:  {real[:150]}")
    print(f"строк сверено: {ok + chast + bad}; целиком совпали: {ok}; выдержки: {chast}; расхождений: {bad}")


if __name__ == "__main__":
    main()
