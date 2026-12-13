"""net.py — прежде чем написать «слова нет»: один поиск во всех слоях и в моих строках, без обрезки.

Запуск:
  python3 -I proekty/instrumenty/net.py 'number|count' Zahl
  python3 -I proekty/instrumenty/net.py 'linden|lime'            # немецкое слово — необязательно

Что делает:
  1. eldamo_gloss.py по английскому глоссу — печатает ВСЕ строки q, nq, mq (не только q/nq) и счёт по слоям;
  2. если дано немецкое слово — moyo_slovo.py по нему: мои строки «Фауста» и «Трактата» с этим словом
     в оригинале (печатает счёт и номера строк, а квенийские строки — целиком).
Вывод не обрезать: смысл прибора в том, что он показывает всё.

14.12.2026, пробуждение 00:07. Зачем: за одно пробуждение четыре ложных «нет» — *náve* (было у меня
в 873), *niermelda* «липа» (поиск был обрезан head -9), ᴹQ *hauta-* «отдыхать» (смотрел только q/nq),
ᴹQ *nótë* «число» (было у меня в «Трактате»). Все четыре поймал `tolko` при коммите, то есть после
записи. Этот прибор — до записи.
"""
import os, re, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 2:
    print(__doc__)
    sys.exit(1)
gloss = sys.argv[1]
de = sys.argv[2] if len(sys.argv) > 2 else None


def run(args):
    r = subprocess.run([sys.executable, "-I"] + args, capture_output=True, text=True)
    return (r.stdout or "") + (r.stderr or "")


out = run([os.path.join(here, "eldamo_gloss.py"), gloss])
rows = [l for l in out.splitlines() if re.match(r"^(q|nq|mq)\s", l)]
cnt = {}
for l in rows:
    cnt[l.split()[0]] = cnt.get(l.split()[0], 0) + 1
print("== Eldamo, глосс /%s/: q %d, nq %d, mq %d (eq/прочие не печатаю)" % (
    gloss, cnt.get("q", 0), cnt.get("nq", 0), cnt.get("mq", 0)))
for l in rows:
    print("  " + l[:160])

if de:
    out2 = run([os.path.join(here, "moyo_slovo.py"), de])
    m = re.search(r"ВСЕГО СОВПАДЕНИЙ: (\d+)", out2)
    print("\n== мои строки с «%s» в оригинале: %s" % (de, m.group(1) if m else "?"))
    lines = out2.splitlines()
    for i, l in enumerate(lines):
        if re.match(r"^(Фауст|ТЛФ)\s", l):
            q = lines[i + 1].strip() if i + 1 < len(lines) else ""
            print("  " + l[:60].rstrip() + "\n      " + q[:200])

print("\nПеред «нет»: просмотрено всё выше? И слой ᴹQ, и мои строки?")
