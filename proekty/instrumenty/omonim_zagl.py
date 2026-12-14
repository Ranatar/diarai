"""omonim_zagl.py N M — из вывода omonim.py N M: слова, у которых ≥2 НЕустаревших заглавия q/mq/nq с разными глоссами.

Запуск:
  python3 -I proekty/instrumenty/omonim_zagl.py 1431 1534

15.12.2026, пробуждение 00:07. Зачем: весь вечер я смотрел omonim.py через `grep -E "^==|⚠|форма в"` — и этот фильтр
прятал простые омонимы-заглавия (строки без ⚠ и без «форма в»). Так прошло *hwindë* «водоворот» (ᴹQ *hwinde*) —
в моём написании это Q *hwindë* «берёза» (PE17/23); нашёл проверяющий. Этот прибор показывает ровно то, что фильтр прятал.
Совпадение значений по слоям («q new ; mq new») тоже печатается — пропускать глазами.
"""
import os, re, sys, subprocess
if len(sys.argv) < 3:
    print(__doc__); sys.exit(1)
here = os.path.dirname(os.path.abspath(__file__))
out = subprocess.run([sys.executable, "-I", os.path.join(here, "omonim.py"), sys.argv[1], sys.argv[2]],
                     capture_output=True, text=True).stdout.split("\n")
line = word = None; ents = []; n = 0
def flush():
    global n
    if word and len(ents) >= 2 and len(set(g for _, g in ents)) >= 2:
        n += 1
        print(f"{line[3:50]:<48} | {word:<12} | " + " ; ".join(f"{l} {g[:32]}" for l, g in ents))
for l in out:
    if l.startswith("== "):
        flush(); line = l; word = None; ents = []
    elif re.match(r"^  \S", l):
        flush(); word = l.split()[0]; ents = []
    elif re.match(r"^      (q|mq|nq) ", l) and "⚠" not in l and "форма в" not in l:
        parts = l.split(None, 2)
        g = re.sub(r"^\S+\s+", "", parts[2] if len(parts) > 2 else "").strip()
        ents.append((parts[0], g))
flush()
print(f"\nслов с несколькими живыми заглавиями: {n}")
