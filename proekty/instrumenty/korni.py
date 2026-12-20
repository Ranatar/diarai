"""korni.py N M — у каждого слова в стихах «Фауста» N..M: как я писал слова с тем же началом раньше.

Запуск:
  python3 -I proekty/instrumenty/korni.py 3050 3071

Для каждого квенийского слова (от 4 букв, не служебного) берётся «ключ» — первые 4 буквы без диакритики
(ë→e, á→a…). Печатаются все прочие стихи «Фауста» (вне N..M), где есть слово с тем же ключом, — формой и номером.
Если таких стихов больше 8 — печатается число и 8 первых различных форм.
Прибор не судит. Он показывает рядом: *saminen* (3051) и *saminda* (2058) — та же ли основа?

21.12.2026, пробуждение 03:07. Зачем: за ночь четыре ошибки «против себя» одного рода — слово взято по памяти
с другой основой или другим глаголом, чем у меня же раньше: *saminen* при моём *samind-* (2058), *nyasa* при моём
*nyas-* (2886), *seldo* при «Bursche», *kuv-* при моём *luhta-* (1363). `prezhnee.py` ищет по немецкому слову
и этого не видит, если немецкие слова разные («Seide» — «seiden»). Чего этот прибор не видит: другой корень того же
понятия (*kuv-* / *luhta-*) — это по-прежнему `prezhnee.py` и `moyo_slovo 'немецкое'`; и «Трактат».
"""
import os, re, sys, unicodedata

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
if len(sys.argv) < 3:
    print(__doc__); sys.exit(1)
n1, n2 = int(sys.argv[1]), int(sys.argv[2])

SLUZH = set("""sinomë tensi ilquen illi ilyë ilya andavë yando manen mana náner nánë nauva nauvar
arrongo sinë sina tana quanta""".split())

def plain(w):
    w = unicodedata.normalize("NFD", w)
    return "".join(c for c in w if unicodedata.category(c) != "Mn").lower()

rows = []
for l in open(os.path.join(root, "proekty/faust-kvenya/README.md"), encoding="utf-8"):
    m = re.match(r"^> (?:[A-ZÄÖÜ ]+\.\s*)?(.*?)\s+\((\d+)(?:–\d+)?: (.*)\)\s*$", l.rstrip("\n"))
    if m:
        q = re.sub(r"[*«»()]", " ", m.group(1))
        q = re.sub(r"\b[A-ZÄÖÜ]{3,}\b", " ", q)  # имена говорящих в ремарках
        rows.append((int(m.group(2)), q))

WORD = re.compile(r"[A-Za-zÀ-ÿ]+")
def words(q):
    return [w for w in WORD.findall(q)]

# индекс: ключ -> [(номер, форма)]
index = {}
for n, q in rows:
    if n1 <= n <= n2:
        continue
    for w in words(q):
        if len(w) < 4 or w[0].isupper():
            continue
        index.setdefault(plain(w)[:4], []).append((n, w))

seen = set()
vsego = 0
for n, q in rows:
    if not (n1 <= n <= n2):
        continue
    for w in words(q):
        if len(w) < 4 or w[0].isupper() or w.lower() in SLUZH:
            continue
        k = plain(w)[:4]
        if (w, k) in seen:
            continue
        seen.add((w, k))
        prev = index.get(k, [])
        if not prev:
            print(f"{n:5}  {w:16}  прежде: —")
            continue
        drugie = [(pn, pw) for pn, pw in prev if pw != w]
        stih = sorted(set(pn for pn, _ in prev))
        formy = []
        for pn, pw in sorted(prev):
            if pw not in [f for _, f in formy]:
                formy.append((pn, pw))
        pokaz = ", ".join(f"{pw} {pn}" for pn, pw in formy[:8])
        metka = "" if drugie else "  (та же форма)"
        hvost = f" … (стихов: {len(stih)})" if len(stih) > 8 else ""
        print(f"{n:5}  {w:16}  прежде: {pokaz}{hvost}{metka}")
        vsego += 1
print(f"\nслов с прежними формами того же начала: {vsego}. Сверить: та же ли основа? тот же ли глагол?")
