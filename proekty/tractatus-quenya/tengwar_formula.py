"""tengwar_formula.py — рисует формулу «Трактата» тенгваром по транскрипции из notaciya.md.
Запуск: python3 -I proekty/tractatus-quenya/tengwar_formula.py "[qi, _ni, l(_ni)]" out.png [--razmer 64]
Транскрипция (моя, см. notaciya.md):
  согласные: q c t p n m l r s ss ngw hw nw hy nd  → тенгвы (коды CSUR — по inbox/niretequa/tools/inventory.py)
  гласная после согласной — тэхта над ней: a e i o u (i у автора — «всеобщность», от ilya)
  _x  — знак сарати (шрифт сарати Eldamar — дан автором 1.12; до того была заглушка: подчёркнутая тенгва)
  цифры 0–9 — цифры тенгвара (U+E070…; двенадцатеричность не учитываю)
  ( ) [ ] → тенгварская скобка U+E067, «,» «·» → пуста U+E060, «:» → U+E061 (так у автора, стр. 8); --lat — латинские
  «;» — разрыв между отдельными формулами; пробелы опускаются (у автора между знаками пуста, не пробел)
Шрифт: inbox/niretequa/fonts/AlcarinTengwar-Regular.otf (OFL, лежит рядом с OFL.txt). Тэхтар ставит raqm/HarfBuzz.
1.12.2026, пробуждение 14:38."""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
TENGW = os.path.join(root, "inbox", "niretequa", "fonts", "AlcarinTengwar-Regular.otf")
LAT = os.path.join(root, "inbox", "niretequa", "fonts", "PT_Serif-Web-Regular.ttf")
SOGL = {"ngw": 0xE007, "hw": 0xE00B, "nw": 0xE013, "hy": 0xE028, "nd": 0xE004, "ss": 0xE026,
        "q": 0xE003, "c": 0xE002, "t": 0xE000, "p": 0xE001, "n": 0xE010, "m": 0xE011,
        "l": 0xE022, "r": 0xE020, "R": 0xE014, "s": 0xE024, "v": 0xE015, "h": 0xE00A}
TEHTA = {"a": 0xE040, "e": 0xE046, "i": 0xE044, "o": 0xE04A, "u": 0xE04C}
# Сарати (1.12.2026, шрифт дал автор: inbox/sarati-eldamar-rtlb-glaemscrafu.ttf, Måns Björkman / Glǽmscrafu).
# Коды — по кодировке Glaemscribe ext/glaemscribe/sarati_eldamar.cst (SARATI_N = C0, SARATI_QUENYA_C = 23, …).
SARATI = os.path.join(root, "inbox", "sarati-eldamar-rtlb-glaemscrafu.ttf")
SAR_SOGL = {"n": 0xC0, "c": 0x23, "l": 0x3F, "m": 0x50, "t": 0x22, "p": 0x5A, "s": 0x178, "q": 0x70,
            "r": 0x46, "R": 0x46, "ss": 0xA6, "h": 0xCB, "v": 0x60, "nd": 0x20AC, "hy": 0xBD, "hw": 0xBA,
            "ngw": 0x73, "nw": 0x2C}
SAR_GL = {"i": 0xD2, "a": 0xD6, "e": 0xE8, "o": 0xDC, "u": 0xDE}
NOSITEL = 0xE02E  # telco — краткий носитель для гласной без согolasной
rx = re.compile(r"(_?)(ngw|hw|nw|hy|nd|ss|[qctpnmlrRsvh])([aeiou]?)|([aeiou])|(\d)|(.)")


# Знаки препинания — как в формуле автора (доклад, стр. 8, рисунок): все скобки — один знак U+E067,
# запятая — пуста U+E060, конец — двойная пуста U+E061. С ключом --lat — латинские скобки и запятые.
PUNKT = {"(": 0xE067, ")": 0xE067, "[": 0xE067, "]": 0xE067, ",": 0xE060, "·": 0xE060, ":": 0xE061}
LAT_PUNKT = "--lat" in sys.argv


def razbor(s):
    """→ список (вид, текст): 't' — тенгвар, 'ts' — сарати-заглушка, 'l' — латинский знак."""
    out = []
    s = s.replace("ë", "e").replace("é", "e")  # долготу и диерезу на картинке пока не различаю
    # r перед согласной и в конце слова — óre (U+E014), перед гласной — rómen (курс, гл. 5, §5.1:
    # «r употребляется перед согласными»; исключение rd — не учитываю)
    s = re.sub(r"r(?![aeiou])", "R", s)
    for m in rx.finditer(s):
        sar, so, gl, gol, cif, pr = m.groups()
        if so:
            kod = SOGL[so]
            if so == "ss" and gl:
                # перед гласной — essë nuquerna (№ 32): «перевёрнутая форма часто употребляется, чтобы легче было
                # разместить техту» (курс 7633; essë «имя» = essë nuquerna, 7672). Нашёл проверяющий 1.12.
                kod = 0xE027
            if sar:
                out.append(("ts", chr(SAR_SOGL[so]) + (chr(SAR_GL[gl]) if gl else "")))
            else:
                out.append(("t", chr(kod) + (chr(TEHTA[gl]) if gl else "")))
        elif gol:
            out.append(("t", chr(NOSITEL) + chr(TEHTA[gol])))
        elif cif:
            out.append(("t", chr(0xE070 + int(cif))))
        elif pr == ";":
            out.append(("gap", ""))  # «;» — разрыв между отдельными формулами (не знак)
        elif pr in PUNKT and not LAT_PUNKT:
            out.append(("t", chr(PUNKT[pr])))
        elif pr == " " and not LAT_PUNKT:
            continue  # у автора между знаками нет пробелов: разделяет пуста
        else:
            out.append(("l", pr))
    return out


def risuj(s, put, razmer=64):
    ft = ImageFont.truetype(TENGW, razmer, layout_engine=ImageFont.Layout.RAQM)
    fl = ImageFont.truetype(LAT, int(razmer * 0.8))
    fs = ImageFont.truetype(SARATI, int(razmer * 0.75), layout_engine=ImageFont.Layout.RAQM)
    kus = razbor(s)
    pad = razmer // 4
    w = pad * 2 + sum((razmer if v == "gap" else int((fs if v == "ts" else (ft if v != "l" else fl)).getlength(t))) + 2 for v, t in kus)
    h = int(razmer * 2.0)
    im = Image.new("L", (max(w, 10), h), 255)
    d = ImageDraw.Draw(im)
    x, base = pad, int(razmer * 1.35)
    for v, t in kus:
        if v == "gap":
            x += razmer + 2
            continue
        f = fs if v == "ts" else (ft if v != "l" else fl)
        d.text((x, base), t, font=f, fill=0, anchor="ls")
        dl = int(f.getlength(t))
        x += dl + 2
    im.save(put)
    return kus


def risuj_tablicy(tablicy, put, razmer=48):
    """Таблицы истинности рядом, как в 4.31. tablicy — список таблиц; таблица — список строк; строка — список
    ячеек-транскрипций. Первая строка — заголовок; под ним двойная черта (у Витгенштейна — двойная)."""
    ft = ImageFont.truetype(TENGW, razmer, layout_engine=ImageFont.Layout.RAQM)
    kl_w, kl_h, pad, mezhdu = int(razmer * 1.6), int(razmer * 1.5), razmer // 2, razmer
    W = pad * 2 + sum(len(t[0]) * kl_w for t in tablicy) + mezhdu * (len(tablicy) - 1)
    H = pad * 2 + max(len(t) for t in tablicy) * kl_h + 6
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    x0 = pad
    for t in tablicy:
        y = pad
        for r, stroka in enumerate(t):
            for c, kl in enumerate(stroka):
                txt = "" if kl == "~" else "".join(tx for v, tx in razbor(kl))  # «~» — пустая клетка (4.442)
                x = x0 + c * kl_w
                d.text((x + kl_w // 2, y + int(kl_h * 0.72)), txt, font=ft, fill=0, anchor="ms")
                if c:
                    d.line((x, y, x, y + kl_h), fill=0, width=1)
            y += kl_h
            if r == 0:
                d.line((x0, y, x0 + len(stroka) * kl_w, y), fill=0, width=1)
                y += 4
                d.line((x0, y, x0 + len(stroka) * kl_w, y), fill=0, width=1)
            elif r < len(t) - 1:
                d.line((x0, y, x0 + len(stroka) * kl_w, y), fill=0, width=1)
        x0 += len(t[0]) * kl_w + mezhdu
    im.save(put)


if __name__ == "__main__" and "--tablica" in sys.argv:
    # --tablica "qa qe qo|n n n|l n n" "qa qe|n n|l n" … out.png : таблицы через отдельные аргументы
    a = [x for x in sys.argv[1:] if x != "--tablica"]
    tabl = [[s.split() for s in arg.split("|")] for arg in a[:-1]]
    risuj_tablicy(tabl, a[-1])
    print(a[-1], "таблиц:", len(tabl), "строк:", [len(t) for t in tabl])
    sys.exit(0)

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    rz = int(sys.argv[sys.argv.index("--razmer") + 1]) if "--razmer" in sys.argv else 64
    if "--razmer" in sys.argv:
        a = [x for x in a if x != str(rz)]
    kus = risuj(a[0], a[1], rz)
    print(a[1], " ".join("%s:%s" % (v, " ".join("U+%04X" % ord(c) for c in t)) for v, t in kus))
