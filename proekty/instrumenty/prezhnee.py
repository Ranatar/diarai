"""prezhnee.py N M — как я раньше переводил те же немецкие слова («Фауст»).

Запуск:
  python3 -I proekty/instrumenty/prezhnee.py 1447 1454

Для каждого стиха N..M, уже записанного в README («> квенья  (N: немецкий)»), берёт значимые немецкие слова
(от 4 букв, не служебные), снимает одно окончание (-es, -en, -er, -em, -e, -s, -n; основа не короче 4) и ищет эту основу
в начале слов немецкой части ПРЕЖНИХ стихов (номер < N). Печатает до 4 совпадений: номер, немецкий, квенья.
Если стихов N..M в README ещё нет — берёт немецкий из faust.txt (через faust_stroki-формат), чтобы
спросить ДО перевода.

Прибор не судит: он только ставит рядом прежний перевод того же слова. Совпадение основы — не тождество
(«Lauf» ~ «laufen», «Augen» ~ «Augenblick»): решать глазами.

15.12.2026, пробуждение 00:07. Зачем: за десять минут (по меткам дневника) три расхождения с прежними строками, найденные поздно:
1442 *ulya* при *sirya* «fließen» (868, 615) — нашёл проверяющий; 1444 *ranta* при *tië* «Lauf» (602) и
1431 *vanya* при *vanima* «schön» (1104, 1145…) — нашёл я, вызывая moyo_slovo.py по немецкому вручную.
Правило «и по слову источника» в разделе есть; исполнялось оно через раз.
"""
import os, re, sys, subprocess

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
if len(sys.argv) < 3:
    print(__doc__); sys.exit(1)
n1, n2 = int(sys.argv[1]), int(sys.argv[2])

STOP = set("""doch dies diese dieser dieses diesen diesem nicht noch auch eine einer eines einen einem keine kein
keinen keiner sich mich dich mein meine meinen meinem meiner dein deine deinen deinem deiner sein seine seinen
seinem seiner ihre ihren ihrem ihrer unser unsere euch eure wird werd werden wurde wurden habe haben hatte hatten
hast hat bist sind ist war waren wäre wenn dann dort hier über unter nach immer schon allein alle allen aller
alles jeder jedes jedem jeden jede wie was wer wohl gar sehr nur denn aber oder ohne durch gegen zwischen
mit vom von zum zur zu den dem der die das und uns ihr sie ihn ihm""".split())

readme = os.path.join(root, "proekty", "faust-kvenya", "README.md")
LINE = re.compile(r"^> (.*?)\s+\((\d+)(?:[–-]\d+)?: (.*)\)\s*$")
prezh = []   # (num, de, kv)
novye = {}
for l in open(readme, encoding="utf-8"):
    m = LINE.match(l.rstrip("\n"))
    if not m:
        continue
    kv, num, de = m.group(1), int(m.group(2)), m.group(3)
    kv = kv.replace("*", "").strip()
    if num < n1:
        prezh.append((num, de, kv))
    elif num <= n2:
        novye[num] = (de, kv)

if len(novye) < (n2 - n1 + 1):
    # немецкий из источника для недостающих
    src = os.path.join(root, "proekty", "instrumenty", "faust_stroki.py")
    out = subprocess.run([sys.executable, "-I", src, str(n1), str(n2)], capture_output=True, text=True).stdout
    for l in out.splitlines():
        m = re.match(r"\s*(\d+): (.*)$", l)
        if m and int(m.group(1)) not in novye and m.group(2).strip() != "(пусто)":
            novye[int(m.group(1))] = (m.group(2), "(ещё не переведено)")

def osnova(w):
    """Снять одно падежное/личное окончание (-es, -en, -er, -em, -e, -s, -n), если остаётся ≥ 4 букв."""
    w = w.lower()
    for e in ("es", "en", "er", "em", "e", "s", "n"):
        if w.endswith(e) and len(w) - len(e) >= 4:
            return w[: -len(e)]
    if len(w) >= 6 and w.endswith("t"):      # глагольное -t (strebt, schwebt); короткие (Nacht, Licht) не трогать
        return w[:-2] if w.endswith("et") and len(w) >= 7 else w[:-1]
    return w

vsego = 0
for num in sorted(novye):
    de, kv = novye[num]
    print(f"== {num}  {de}\n   {kv}")
    slova = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß’']+", de) if len(w) >= 4 and w.lower().strip("’'") not in STOP]
    for w in slova:
        o = osnova(w.strip("’'"))
        # 15.12: основа от 5 букв ищется и внутри сложных слов («liebe» — в «Himmelsliebe» 1041; иначе *emel* не нашлось)
        pat = re.compile((r"(?<![A-Za-zÄÖÜäöüß])" if len(o) < 5 else "") + re.escape(o), re.I)
        hits = [(n, d, k) for (n, d, k) in prezh if pat.search(d)]
        if not hits:
            print(f"   {w:<16} [{o}] — прежде не было")
            continue
        vsego += 1
        print(f"   {w:<16} [{o}] — прежде {len(hits)}:")
        for n, d, k in hits[-4:]:
            print(f"       {n:>5}  {d[:55]:<55} | {k[:60]}")
print(f"\nслов с прежними переводами: {vsego}. Сверить: то же ли понятие — тогда то же слово квенья (или довод, почему нет).")
