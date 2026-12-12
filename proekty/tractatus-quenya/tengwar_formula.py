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
SOGL = {"nt": 0xE00C,  # anto — «+» (Q anta- «†to add to», PE17/147; ср. enta «one more», VT47/15; notaciya.md п. 7, 12.12.2026)
        "ngw": 0xE007, "hw": 0xE00B, "nw": 0xE013, "hy": 0xE028, "nd": 0xE004, "ss": 0xE026,
        "q": 0xE003, "c": 0xE002, "t": 0xE000, "p": 0xE001, "n": 0xE010, "m": 0xE011,
        "l": 0xE022, "r": 0xE020, "R": 0xE014, "s": 0xE024, "v": 0xE015, "h": 0xE00A, "y": 0xE016}
TEHTA = {"a": 0xE040, "e": 0xE046, "i": 0xE044, "o": 0xE04A, "u": 0xE04C}
# Сарати (1.12.2026, шрифт дал автор: inbox/sarati-eldamar-rtlb-glaemscrafu.ttf, Måns Björkman / Glǽmscrafu).
# Коды — по кодировке Glaemscribe ext/glaemscribe/sarati_eldamar.cst (SARATI_N = C0, SARATI_QUENYA_C = 23, …).
SARATI = os.path.join(root, "inbox", "sarati-eldamar-rtlb-glaemscrafu.ttf")
SAR_SOGL = {"n": 0xC0, "c": 0x23, "l": 0x3F, "m": 0x50, "t": 0x22, "p": 0x5A, "s": 0x178, "q": 0x70,
            "r": 0x46, "R": 0x46, "ss": 0xA6, "h": 0xCB, "v": 0x60, "nd": 0x20AC, "hy": 0xBD, "hw": 0xBA,
            "ngw": 0x73, "nw": 0x2C}
SAR_GL = {"i": 0xD2, "a": 0xD6, "e": 0xE8, "o": 0xDC, "u": 0xDE}
NOSITEL = 0xE02E  # telco — краткий носитель для гласной без согolasной
rx = re.compile(r"(_?)(ngw|hw|nw|nt|hy|nd|ss|[qctpnmlrRsvhy])([aeiou]?)|([aeiou])|(\d)|(.)")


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
            if so == "y" and not sar:
                # y — anna (U+E016) с двумя точками снизу (U+E043; inbox/niretequa/tools/inventory.py: «две точки снизу — y»).
                # Знак отношения R (Q yanwë «joining», VT49/45; notaciya.md, 10.12)
                out.append(("t", chr(0xE016) + chr(0xE043) + (chr(TEHTA[gl]) if gl else "")))
                continue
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


# --- Двумерные формулы (10.12.2026, для 4.27, 4.42) ---
# (a/b) — биномиал: a над b в высоких скобках (у Витгенштейна знака-буквы нет, говорит расположение).
# X<низ^верх> — пределы под знаком X и над ним (Σ). Внутри можно вкладывать.
# {a/b} — дробь с чертой (12.12.2026, вероятность 5.15–5.152).
def ploskiy(s, razmer):
    """Плоская формула → (картинка, базовая линия). Тот же разбор, что в risuj."""
    ft = ImageFont.truetype(TENGW, razmer, layout_engine=ImageFont.Layout.RAQM)
    fl = ImageFont.truetype(LAT, int(razmer * 0.8))
    fs = ImageFont.truetype(SARATI, int(razmer * 0.75), layout_engine=ImageFont.Layout.RAQM)
    kus = razbor(s)
    w = sum((razmer if v == "gap" else int((fs if v == "ts" else (ft if v != "l" else fl)).getlength(t))) + 2 for v, t in kus)
    h, base = int(razmer * 1.7), int(razmer * 1.2)
    im = Image.new("L", (max(w, 1), h), 255)
    d = ImageDraw.Draw(im)
    x = 0
    for v, t in kus:
        if v == "gap":
            x += razmer + 2
            continue
        f = fs if v == "ts" else (ft if v != "l" else fl)
        d.text((x, base), t, font=f, fill=0, anchor="ls")
        x += int(f.getlength(t)) + 2
    return im, base


def _par(s, i, otkr, zakr):
    """индекс закрывающей скобки для s[i] == otkr"""
    g = 0
    for j in range(i, len(s)):
        g += (s[j] == otkr) - (s[j] == zakr)
        if g == 0:
            return j
    raise ValueError("нет пары для %s в %r" % (otkr, s))


def _na_urovne(s, znak):
    """позиции znak вне скобок"""
    g, out = 0, []
    for j, c in enumerate(s):
        g += (c in "(<{") - (c in ")>}")
        if c == znak and g == 0:
            out.append(j)
    return out


def _ryad(kuski, zazor=2):
    """склеить (картинка, база) по базовой линии"""
    kuski = [k for k in kuski if k[0].size[0] > 1]
    if not kuski:
        return Image.new("L", (1, 1), 255), 0
    verh = max(b for _, b in kuski)
    niz = max(im.size[1] - b for im, b in kuski)
    W = sum(im.size[0] for im, _ in kuski) + zazor * (len(kuski) - 1)
    out = Image.new("L", (W, verh + niz), 255)
    x = 0
    for im, b in kuski:
        out.paste(im, (x, verh - b))
        x += im.size[0] + zazor
    return out, verh


def _stolbec(verh, sered, niz, base_ot):
    """поставить три картинки друг над другом по центру; база — у картинки base_ot (0, 1, 2)"""
    ims = [verh, sered, niz]
    W = max(im.size[0] for im, _ in ims)
    H = sum(im.size[1] for im, _ in ims)
    out = Image.new("L", (W, H), 255)
    y, base = 0, 0
    for k, (im, b) in enumerate(ims):
        out.paste(im, ((W - im.size[0]) // 2, y))
        if k == base_ot:
            base = y + b
        y += im.size[1]
    return out, base


def _obrez(im, b):
    """срезать пустые поля сверху и снизу (база сдвигается)"""
    bb = Image.eval(im, lambda p: 255 - p).getbbox()
    if not bb:
        return im, b
    return im.crop((0, bb[1], im.size[0], bb[3])), b - bb[1]


def sostav(s, razmer):
    kuski, i, buf = [], 0, ""
    def sbros():
        nonlocal buf
        if buf.strip():
            kuski.append(ploskiy(buf, razmer))
        buf = ""
    while i < len(s):
        c = s[i]
        if c == "(":
            j = _par(s, i, "(", ")")
            vnutri = s[i + 1:j]
            sbros()
            sl = _na_urovne(vnutri, "/")
            sk_size = razmer
            if sl:  # биномиал
                a = _obrez(*sostav(vnutri[:sl[0]], int(razmer * 0.8)))
                b = _obrez(*sostav(vnutri[sl[0] + 1:], int(razmer * 0.8)))
                pustota = (Image.new("L", (1, razmer // 6), 255), 0)
                st, _ = _stolbec(a, pustota, b, 0)
                vnutr = (st, st.size[1] // 2 + razmer // 3)  # середина стопки — чуть выше базы
                sk_size = int(st.size[1] * 1.05)
            else:
                vnutr = sostav(vnutri, razmer)
            sk = _obrez(*ploskiy("(", sk_size))
            # скобку — по центру содержимого
            ims, bs = vnutr
            sk_im = sk[0]
            sk_b = bs - (ims.size[1] - sk_im.size[1]) // 2 if sl else sk[1]
            kuski += [(sk_im, sk_b), vnutr, (sk_im, sk_b)]
            i = j + 1
        elif c == "{":
            # {a/b} — дробь: a над b с чертой, без скобок (12.12.2026, 5.15: «W_rs : W_r»; «:» занято
            # двойной точкой Рассела, биномиал (a/b) — в скобках и без черты, так что знаки разные)
            j = _par(s, i, "{", "}")
            vnutri = s[i + 1:j]
            sbros()
            sl = _na_urovne(vnutri, "/")
            if not sl:
                raise ValueError("в {…} нужна «/»: %r" % vnutri)
            a_ = _obrez(*sostav(vnutri[:sl[0]], int(razmer * 0.8)))
            b_ = _obrez(*sostav(vnutri[sl[0] + 1:], int(razmer * 0.8)))
            W = max(a_[0].size[0], b_[0].size[0]) + razmer // 4
            t = max(2, razmer // 24)
            cherta = Image.new("L", (W, t + razmer // 5), 255)
            ImageDraw.Draw(cherta).rectangle((0, razmer // 10, W - 1, razmer // 10 + t - 1), fill=0)
            st, base = _stolbec(a_, (cherta, 0), b_, 1)
            kuski.append((st, base + razmer // 10 + razmer // 4))  # черта — на высоте середины строчной
            i = j + 1
        elif c == "^" and s[i + 1:i + 2] == "<":
            # ^<верх> — показатель справа сверху (12.12.2026, 6.02: Ω^ν'x — «Die Zahl ist der Exponent», 6.021)
            j = _par(s, i + 1, "<", ">")
            sbros()
            e_im, _ = _obrez(*sostav(s[i + 2:j], int(razmer * 0.6)))
            kuski.append((e_im, e_im.size[1] + int(razmer * 0.45)))  # низ показателя — выше середины строчной
            i = j + 1
        elif c == "<":
            j = _par(s, i, "<", ">")
            # пределы — только к последнему знаку буфера, не ко всему куску (ошибка первой пробы: «m _n» целиком)
            m = re.search(r"_?(?:ngw|hw|nw|nt|hy|nd|ss|[qctpnmlrRsvh])[aeiou]?\s*$|\d\s*$", buf)
            posl = buf[m.start():] if m else ""
            buf = buf[:m.start()] if m else buf
            sbros()
            if posl:
                kuski.append(ploskiy(posl, int(razmer * 1.5)))  # большой оператор, как Σ
            niz_s, verh_s = s[i + 1:j].split("^")  # не «|»: он рвёт ячейку markdown-таблицы (10.12)
            op = kuski.pop() if kuski else (Image.new("L", (1, 1), 255), 0)
            op = _obrez(*op)
            v = _obrez(*sostav(verh_s, int(razmer * 0.55)))
            n = _obrez(*sostav(niz_s, int(razmer * 0.55)))
            kuski.append(_stolbec(v, op, n, 1))
            i = j + 1
        else:
            buf += c
            i += 1
    sbros()
    return _ryad(kuski, 4)


def risuj2(s, put, razmer=64):
    im, b = sostav(s, razmer)
    pad = razmer // 3
    out = Image.new("L", (im.size[0] + 2 * pad, im.size[1] + 2 * pad), 255)
    out.paste(im, (pad, pad))
    out.save(put)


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
    if "<" in a[0] or "/" in a[0] or "{" in a[0]:
        risuj2(a[0], a[1], rz)
        print(a[1], "двумерная (risuj2)")
        sys.exit(0)
    kus = risuj(a[0], a[1], rz)
    print(a[1], " ".join("%s:%s" % (v, " ".join("U+%04X" % ord(c) for c in t)) for v, t in kus))
