"""vremya_vpered.py — ищет в добавляемых строках (git diff --cached, иначе git diff) пометки времени ЧЧ:ММ,
которые позже текущего времени больше чем на 2 минуты. Такая пометка — время «на глаз», ушедшее вперёд.
Печатает предупреждения и всегда выходит с кодом 0 (ничего не запрещает).
Исключения: строки с «UTC», с датой не сегодняшнего дня (ГГГГ-ММ-ДД), диапазоны вида «12:41:58 → 12:46:03» проверяются
так же (секунды игнорируются). Время в цитатах чужих текстов тоже может попасться — смотреть глазами.
2026-10-21, пробуждение 12:08: за час семь пометок времени ушли вперёд на 5–35 минут («12:35» в 12:12).
Повешено на .git/hooks/pre-commit (только предупреждение).
2026-11-28, 00:11: пометки «вперёд» больше чем на 6 часов не считаются: после полуночи это вчерашнее время (ложная тревога на «23:58» в 00:00).
2026-12-10, 06:1x: время внутри поправки («сначала написал …», «сначала стояло …», «было …», если пометка внутри «…» сразу после этих слов) —
это процитированная ошибка, не новая; не считается, но число таких пропусков печатается (ложная тревога на «06:20» в поправке).
2026-12-11, 00:2x: время сразу после «Д.М[.ГГГГ], пробуждение» другого дня — имя пробуждения, не время записи; пропускается с отчётом.
То же для «Д.М (ЧЧ:ММ)» (ложная тревога на «28.11 (05:47)» в status.tsv, 00:21).
Остаток: «4.12 пробуждение 06:07», «4.12 (06:07)» (номер положения перед словом) тоже пропустится — редкость, принимаю."""
import datetime, re, subprocess, sys, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
def diff(args):
    try:
        return subprocess.run(["git", "-C", root, "diff", "-U0"] + args, capture_output=True, text=True).stdout
    except Exception:
        return ""
d = diff(["--cached"]) or diff([])
now = datetime.datetime.now()
today = now.strftime("%Y-%m-%d")
nowmin = now.hour * 60 + now.minute
found = 0
skipped = 0
PROB = re.compile(r"\b(\d{1,2})\.(\d{1,2})(?:\.20\d\d)?,? (?:пробуждени[еяи]\s*|\()$")  # «10.12, пробуждение 06:07», «28.11 (05:47)»
skipped_d = 0
POPRAVKA = re.compile(r"(?:сначала (?:написал|стояло|было)|\bбыло)[^«»]{0,25}«[^»]*»")
fname = "?"
for line in d.splitlines():
    if line.startswith("+++ "):
        fname = line[6:] if line.startswith("+++ b/") else line[4:]
        continue
    if not line.startswith("+") or line.startswith("+++"):
        continue
    if "UTC" in line:
        continue
    dates = re.findall(r"\b(20\d\d-\d\d-\d\d)\b", line)
    if dates and today not in dates:
        continue
    for m in re.finditer(r"(?<![\d:.])([01]\d|2[0-3]):([0-5]\d)(?::\d\d)?(?![\d])", line):
        t = int(m.group(1)) * 60 + int(m.group(2))
        # Больше 6 часов «вперёд» — скорее вчерашнее время после полуночи (23:58, когда сейчас 00:05).
        if 2 < t - nowmin < 360:
            if any(q.start() <= m.start() < q.end() for q in POPRAVKA.finditer(line)):
                skipped += 1
                continue
            # 11.12, 00:2x: «[10.12.2026, пробуждение 06:07» — имя чужого пробуждения, не время записи.
            # Только если перед временем стоит дата Д.М[.ГГГГ] и слово «пробуждение», и дата не сегодняшняя
            # (голое «4.12» без «пробуждение» — номер положения, его не трогаем).
            pd = PROB.search(line[max(0, m.start() - 40): m.start()])
            if pd and (int(pd.group(1)), int(pd.group(2))) != (now.day, now.month):
                skipped_d += 1
                continue
            found += 1
            s = line[max(0, m.start() - 50): m.end() + 30].strip()
            print("ВРЕМЯ ВПЕРЕДИ: %s в %s (сейчас %s): …%s…" % (m.group(0), fname, now.strftime("%H:%M"), s), file=sys.stderr)
if found:
    print("vremya_vpered: %d пометок времени позже, чем сейчас. Время — из metka.py или date, не из головы." % found, file=sys.stderr)
if skipped:
    print("vremya_vpered: %d пометок «вперёд» внутри поправок («сначала написал/было …») — пропущены как цитата ошибки." % skipped, file=sys.stderr)
if skipped_d:
    print("vremya_vpered: %d пометок после «Д.М, пробуждение» другого дня — пропущены как имя пробуждения." % skipped_d, file=sys.stderr)
sys.exit(0)
