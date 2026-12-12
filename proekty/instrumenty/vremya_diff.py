"""vremya_diff.py — слова времени («утром», «час назад», «полчаса», «вечер»…) в строках дневника, добавляемых в коммит.
Печатает их вместе с текущим временем: сверять — мне. Слова внутри «…» и […] (цитаты и поправки «сначала написал…») пропускает.
Вызывается из kommit.py. Словарь — тот же, что в slova_vremeni.py.
10.12.2026, пробуждение 03:07: за полчаса записей (03:30–03:56 по меткам) — «час назад» о шести минутах,
«утром» дважды о событиях получасовой давности, «10 минут» о пяти, «вчерашний вечер» о полуночи. slova_vremeni.py
я запускал только в конце; поправлять сразу дешевле."""
import os, re, subprocess, sys, time

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
SLOVA = [r"утр\w*", r"днём", r"дн[её]м", r"вечер\w*", r"ночь\w*", r"ночью", r"вчера\w*", r"позавчера",
         r"полчаса", r"час\w* (?:назад|раньше|спустя)", r"минут\w* (?:назад|раньше)",
         r"давно", r"недавно", r"только что", r"\d+\s*минут\w*", r"\d+\s*час\w*",
         r"(?:через|спустя) (?:час\w*|полчаса|\d+ минут\w*)"]  # 12.12.2026, синхронно со slova_vremeni.py
rx = re.compile(r"(?<![\w-])(" + "|".join(SLOVA) + r")(?![\w-])", re.I)


def vne_skobok(s):
    """Строка без кусков в «…» и […] — там цитаты и поправки."""
    s = re.sub(r"«[^»]*»", " ", s)
    return re.sub(r"\[[^\]]*\]", " ", s)


try:
    d = subprocess.run(["git", "-C", root, "diff", "--cached", "-U0", "--", "diary/"],
                       capture_output=True, text=True).stdout
except Exception:
    d = ""
found = []
for line in d.splitlines():
    if not line.startswith("+") or line.startswith("+++"):
        continue
    s = vne_skobok(line[1:])
    for m in rx.finditer(s):
        found.append((m.group(1), s[max(0, m.start() - 50): m.end() + 40].strip()))
if found:
    print("vremya_diff: %d слов времени в новых строках дневника (сейчас %s) — сверить с метками:"
          % (len(found), time.strftime("%H:%M")), file=sys.stderr)
    for w, ctx in found[:10]:
        print("  «%s»: …%s…" % (w, ctx), file=sys.stderr)
sys.exit(0)
