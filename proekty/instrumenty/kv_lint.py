"""kv_lint.py — ищет во всех моих квенийских строках формы, которые уже признаны ошибочными.
Источники строк — те же, что у moyo_slovo.py: «Трактат» (proekty/tractatus-quenya/stranica.md, столбец квенья,
только текст между первыми *…*, без пометок) и «Фауст» (строки «> ***…***» в proekty/faust-kvenya/README.md).
Запуск: python3 -I proekty/instrumenty/kv_lint.py
28.11, пробуждение 09:08. Ms-105: «Wir dürfen nicht die unendliche Möglichkeit der Anwendung mit dem verwechseln,
was wirklich bewiesen ist». Форма *nar* стояла в девяти «проверенных» положениях с октября: каждая проверка
смотрела свою строку, ни одна — форму. Этот скрипт проверяет форму во всех строках сразу.
Список ПРАВИЛ пополнять, когда форма признана ошибкой (с источником в notes/kvenya-formy.md)."""
import os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")

# (регулярка по квенийскому тексту, что не так, где правило)
PRAVILA = [
    (r"\buir? (?:ná|nár|nauva)\b", "*ui* само — «не есть» (*I nauco ui halla*), будущее — *úva*; не *ui ná*, *ui nauva*", "курс 8936–8952; Трактат 4.0641, 4.431 (1.12)"),
    (r"\bsampanër\b", "мн. ч. *sampanë* — *sampani* (имена на *-ë*, не *-lë*/*-ië*, — на *-i*: *aiwë → aiwi*)", "курс 6420; Трактат 4.466 (1.12)"),
    (r"\blana\b", "нкв. *lana* «no, not any» в Eldamo устарело → mq *alla²*", "Eldamo: deprecated; Трактат 4.461–4.463 (1.12)"),
    (r"\bhrond(?:o|on|or|ova)\b", "Q *hrondo* «(physical) body» устарело → Q *hröa* (MR/209, 217)", "Eldamo: deprecated; Трактат 4.463 (1.12)"),
    (r"\brant(?:a|ar|on|i)\b", "ᴱQ *ranta²* «part» устарело (→ Q *asta*; позднее *ranta* — «course»); у автора «часть» — *estatië*", "Eldamo: deprecated; Трактат 4.442, 4.4611 (1.12)"),
    (r"\b(?:nail|nostal|tanal|tëal|quettal|laitil|naitel|vircanti|tancati)(?:i|ion|in)\b", "мн. ч. имён на *-lë*/*-ië* — на *-r* (*tyellë → tyeller*), род. мн. *-eron*; дательного мн. ч. курс не даёт — перестроить (Трактат, 1.12)", "курс 6422, 16549; kvenya-formy: Имена на -lë"),
    (r"\b(?:panwi|panwion|panwessen|panwennar|panwellon|panwínen|quettaler|equessi|equession|equessin|equessissen|equessinnar|equessillon|equessínen|tannar|tehtar|anwar|nati|naili)\s+\w+(?:íva|iva|va)\b", "притяжательное при определяемом во мн. ч. — на *-vë* (*atanwë macili*, *atanívë macili*): *panwi nattuivë* (Трактат, 1.12)", "курс 10184; WJ/407 (Eldamo, -va)"),
    # 20.12.2026: «Фауст» 1504, 2383, 2402 *cartya*, *carlyanna* — после основы на согласный нужен соединительный гласный (курс 4900–4928); нашёл проверяющий 2373–2393
    (r"\bcar(?:tya|lya|nya|lma|lva|lda|nta)\w*", "у *cas* основа *car-*: притяжательный через соединительный гласный — *caretya*, *carelya*, *carinya*, *carinta* (курс 4900–4928: *-(e)tya*, *-(i)nya*)", "kvenya-formy: Притяжательный после согласного"),
    (r"\bnar\b", "мн. ч. связки — *nár* (PE22/166; *nar* VT43/34 отвергнуто)", "kvenya-formy: Связка мн. ч."),
    (r"\byar\b", "мн. ч. от *ya* у Толкина нет; подлежащее — несклоняемое *i*", "kvenya-formy: Склоняемое ya"),
    (r"\besseron\b", "род. мн. от *essë* — *ession*", "курс 16537 (lassion)"),
    (r"\b\w*[^lií\W\d_]eron\b", "род. мн. на *-eron* — только у имён на *-lë*/*-ië* (*tyelleron*); прочие на *-ë* — *-ion* (*sanwë → sanwion*)", "свод стр. 57; Фауст 2552 (21.12, *sanweron*)"),
    (r"\bhísëo\b", "у *hísë* основа *hísi-*: *hísio*", "Eldamo stem"),
    (r"\bnó ve\b|\bve (?=[a-zA-Z]+ saila)", "независимое *ve* «мы» Толкин заменил на *me* (PE17/130)", "kvenya-formy: Местоимение ve"),
    (r"\b\w+itima\b", "проверить: *-ima* у слабых глаголов прямо к основе (*tultaima*)", "kvenya-formy: -ima"),
    # 28.11, 12:07: в «Фаусте» 834 *cenintа* с кириллической «а» (U+0430) — глазом не видно, прежние правила молчали
    (r"[Ѐ-ӿ]", "кириллица внутри квенийского текста (подмена буквы)", "kv_lint: смешанное письмо"),
    # 28.11, 15:08: найдено проверяющим в «Фаусте» 859, 863, 868, 869
    (r"\bepello\b", "нкв. *epello* в Eldamo устаревшее → Q *tensi* «already»", "Eldamo: deprecated"),
    (r"\b\w+(?:ar|er|ir|or|ur|i) atta\b", "проверить: при *atta* «два» имя в ед. ч. (*atan atta*)", "курс 8275"),
    # 10.12.2026: «Трактат» 4.46 *ëa telusta atta* — глагол перед *X atta* без двойственного -t (широкий шаблон дал 4 ложных из 4 — сужен до бытийного)
    # 13.12.2026: ТЛФ 6.3751 *ëa nómessë atta* — падежное «в двух местах», не подлежащее; падежи исключены
    (r"\b(?:ëa|ëar|ná|nár) (?!\w+(?:ssë|sse|nna|llo|nen|nó) )\w+ atta\b", "проверить: при *atta* глагол в двойственном на *-t* (*nai elen atta siluvat*)", "курс 8096–8100"),
    # 10.12.2026: «Трактат» 4.016 — нашёл проверяющий
    (r"\bcilta\w*|\bciltië\w*", "нкв. *cilta-* «divide, separate» устарело → нкв. *nec-* (ᴹ√KIL «divide» вытеснено √KIL «choose», 2015); *cil-* у меня «выбирать» (2.02331); «различие» — нкв. *hyanwë*", "Eldamo: deprecated; Трактат 4.04 (10.12)"),
    # 10.12: шаблон на *munta* снят тем же пробуждением — «nichts» = *munta* у автора (6.11 *quetir munta*); *alla* — «kein»
    # 13.12.2026: *yú qui* «auch wenn» — моя калька (в курсе нет); «even if» — нкв. *equi* (6.374, 6.52, Фауст 669)
    (r"\b[Yy]ú qui\b", "калька *yú qui* «auch wenn»; «even if» — нкв. *equi*", "Eldamo nq equi; ТЛФ 5.31 (13.12)"),
    # 13.12.2026: «Фауст» 1016–1021, 1064, 1067 — хоры с *-mmë* (двойственное!) вместо мн. *-lmë*
    (r"\b\w+(?:nemmë|ammë|immë|uvammë)\b|\bnammë\b", "проверить число: *-mmë* — двойственное «мы двое», мн. ч. исключ. — *-lmë*", "курс 11266–11288; kvenya-formy: «мы»"),
    # 13.12.2026: «Фауст» 1168–1169 *ambë lá illumë* — нарушил своё же правило (kvenya-formy, «Сравнение»): *lá* у меня «не»
    (r"\b(?:ambë|amba|an\w+) lá\b", "сравнение через *lá* не беру: у меня *lá* — «не» (а *epë* — и «после»)", "kvenya-formy: Сравнение «больше, чем»"),
    # 13.12.2026: «Фауст» 1176 *Áva lavë nin* — Q *lav-* «to lick», «позволять» — только ᴹQ *lav-²*
    (r"\blav(?:ë|e|uva\w*|in|ir|is|ëa\w*)\b", "омоним: Q *lav-* — «to lick» (PE17/72); «позволять» — ᴹQ *lav-²* (нео принимает) — оговорить или заменить (*ecë* + дат.)", "Eldamo q lav-; Фауст 1176 (13.12)"),
    # 14.12.2026: выразительное местоимение + глагол с тем же суффиксом («Фауст» 1351, ТЛФ 5.4733)
    (r"\b(?:inyë\s+\w+(?<!inyë)n|elyë\s+\w+lyë|elmë\s+\w+lmë|elvë\s+\w+lvë|eldë\s+\w+ldë)\b", "при выразительном местоимении глагол без суффикса (*intë túler*, *Nai elyë hiruva*)", "kvenya-formy: Выразительное местоимение-подлежащее"),
    # 14.12.2026: «Фауст» 1391 *ui valastaner* — при мн. ч. число несёт *uir*, смысловой глагол — только время
    (r"\bui \w+(?:ner|uvar|ir|ar)\b", "проверить: при подлежащем мн. ч. — *uir* + время у смыслового (*uir laituva*), не *ui …-r*", "kvenya-formy: Отрицательный глагол ui-"),
    # 14.12.2026: «Фауст» 1258 *lungë* — прилагательные на *-o* во мн. ч. на *-wi* (курс 6306)
    (r"\blungë\b", "мн. ч. *lungo* — *lungwi* (курс 6306)", "kvenya-formy: Мн. ч. прилагательных на -o"),
    # 13.12.2026: «Фауст» 1192, ТЛФ 6.3611, 6.362, 6.37, 6.3631 — *tulluva*; у глаголов на *-u* будущее *-úva*
    (r"\b(?:tullu|liru|haru|tolu|celu|nicu)va\w*|\btulluva\w*", "будущее у глаголов на *-u*: *u* удлиняется (*lirúva*, *tullúva*)", "kvenya-formy: Будущее u-глаголов"),
    # 13.12.2026: «Фауст» 1211 *vá omenis* — у *vá* в 3-м лице запрет (*váse* «he mustn’t»), отказ — только 1-е лицо
    (r"\b[Vv]á(?:se)? \w+(?:s|r|ntë)\b", "*vá* с 3-м лицом — запрет («ему нельзя»), не отказ; «он не хочет» — *uis merë*", "Eldamo vá: PE22/161 *váse*"),
    # 22.12.2026: «Фауст» 3173 *holyainë* — нашёл проверяющий; у глаголов на *-ya* страд. прич. *-ina* (*ferya- → ferina*)
    (r"\b\w+yain[aë]\b", "страд. прич. у глаголов на *-ya*: *-ya* заменяется (*ferya- → ferina*, *holya- → holina*); *-aina* — только у слабых на *-ta*", "kvenya-formy: стр. 43"),
    (r"\btullë\b", "прошедшее *tul-* — *túlë*; *tullë* — ранняя форма (курс 16317, 3096)", "курс 16317"),
    # (шаблон на *quanta* «whole» пробовал 10.12 — 9 из 9 законные «full»/«fill»; снят, досмотр — вручную)
    # 10.12.2026: «Трактат» 4.03, 4.0312 — *ná sa* «есть то, что»; у меня *ná i* в 28 строках
    # 22.12.2026: старшинство союза «что» — по следующему слову (свод стр. 34): за союзом глагол → *i*, имя / *ilya* / местоимение → *sa*
    (r"\bná sa (?:ná|nás|nár|nauva|mauya|ecë|polë|polis|polir|ui|uis|uir|ëa|ëar|ëas)\b", "проверить: «что» после связки, следом глагол — *i* (*Liquistëa ná i mauya*); *sa* — если следом имя/*ilya* (иначе *i* — артикль)", "свод стр. 34 (старшинство 22.12); курс 24188"),
    (r"(?:\bná|,) i (?:ilya|ilyë|illi)\b", "проверить: «что» перед *ilya/ilyë/illi* — *sa* (*i ilya* читается «the every…»), если это союз, а не артикль/относительное", "свод стр. 34 (старшинство 22.12)"),
    # 11.12.2026, пробуждение 21:08: *námina* стоит в kvenya-formy стр. 20 в столбце «моя ошибка», и я сослался на неё как на образец (5.553)
    # 11.12.2026, 22:19: правило *-yië* дополнено формами с *é* (*-yiéno*) — пропустило *nanyiéno* (6.123); *sanyië* (6.3) — не герундий, а абстрактное от прил. *sanya*, исключено
    # 11.12.2026, 22:09: выучив «к словарной форме» для *essë* (essellon), тут же перенёс его на *eques* (6.211)
    (r"\bequess(?:ellon|ennar|essen)\b", "мн. ч. направительные от *eques* — с соединительным *i*: *equessillon*, *equessinnar*, *equessissen* (*pilindillon*, курс 16986–16988); *-ell-/-enn-* — только у имён на *-ë* (*essellon*)", "курс 16986"),
    (r"\bnámin[aë]\b", "страдательное от *nam-* — *namina* без удлинения (как *carina*; *námina* — моя старая ошибка, kvenya-formy стр. 20)", "курс 13636"),
    (r"\b(?:ess|nelt|taur|sany)i(?:llon|nnar|ssen)\b", " направительные мн. ч. у имён на *-ë* — к словарной форме (*essellon*, *neltennar*, *tauressen*; kvenya-formy стр. 22) — 5.55, 5.5423", "курс 2034"),
    (r"\bcílina\b", "страдательное от *cil-* — *cilina* без удлинения (*rácina* — особый случай)", "курс §9.1.2.1, 9.1.2.4"),
    (r"\bpenta(?:-|[a-zë]*tyë|[a-z]*\b)", "нкв. *penta-* «lose» в Eldamo устарело → ᴹQ *rov-* (Фауст 903, 29.11)", "Eldamo: deprecated"),
    (r"\blim(?:e(?:ssë|ssen|nna|nnar|llo|llon|nen|inen|o|n|va)|ëo|ëva)\b", "у *limë* основа *limi-*: *limissë*, *liminna*, род. *limio*, дат. *limien*, притяж. *limiva* (курс 16700 сл., *lindë*); 4.123, 3.3442, 29.11; *limëo* — 11.12", "Eldamo stem"),
    (r"\b(?!sanyi)\w+yi(?:[eë](?:r|nen|ainen|o|n)?|éno|énen)\b", "герундий глаголов на *-ya* — без *y*: *tulië*, *hanië*, *calië* (Трактат 3.263, 4.024, 29.11)", "курс, стр. 12778"),
    (r"\bnetilinen\b", "твор. мн. после согласного — *-ínen*: *netilínen* (*tecilínen*; Фауст 912, 29.11)", "курс, стр. 4694"),
    (r"\bequessenen\b", "твор. от *eques* (основа *equess-*) — *equessanen* по *pilindanen* (Трактат 3.42, 29.11)", "курс, стр. 16993"),
    (r"\bíre\b", "ᴹQ *íre²* «when» в Eldamo устарело → Q *yá* (Трактат 3.331, 29.11)", "Eldamo: deprecated"),
    (r"\b\w+yaina\b", "страдательное у глаголов на *-ya* — с заменой *-ya*: *lerina*, *limina*, *ferina* (Трактат 3.333, 29.11)", "курс §9.1.2.1"),
    (r"\blimyaina\b", "страдательное у глаголов на *-ya* — с заменой *-ya*: *limina* (*ferya- → ferina*)", "курс §9.1.2.1"),
    (r"\bquettal[iíì]\w*", "у *quettalë* мн. ч. на *-ler*, род. мн. *quettaleron* (*tyellë → tyeller, tyelleron*, курс 6422, 16549); *quettali-* читается «какие-то слова» (Трактат 3.33, 3.318, 29.11)", "курс 6422, 16549"),
    (r"\bpole\b", "написание в моих строках — *polë* (по курсу, решение 29.11, README «Дальше»)", "решение о диерезах", "ТЛФ"),
    (r"\bsine\b", "мн. ч. от *sina* «этот» — *sinë*; *sine* — ᴹQ «this (by me)», устар. → *simo* (Трактат 3.317, 6.54, 29.11)", "Eldamo; курс 15182"),
    # 13.12.2026: правильная форма на занятом месте (rody-oshibok, седьмой род; omonim.py)
    (r"\byallë\b", "проверить: Q *yallë* — «as, like» (PE17/74); прошедшее от *yal-* так не выводить (Фауст 1049, Трактат 6.1271 — оба раза читалось «как»)", "omonim.py; 13.12"),
    (r"\bastar\b", "мн. ч. *astar* «части» = Q *astar* «faith, loyalty» (PE17/183) — *ilya asta*, *astaryar* и т. п. (Трактат 3.4, 4.025, 13.12)", "omonim.py; 13.12", "ТЛФ"),
    (r"\bsendass\w*", "«в скобке» — *mi senda*, *mi sendar*: нкв. *sendassë* — «inn, guest-house» (Трактат 4.442 и др., 13.12)", "omonim.py; 13.12", "ТЛФ"),
    (r"\bi arta\b|\bartan\b", "«das Höhere» — *arata*; *arta* в «Трактате» — «etc.» (Q *arta¹*, ~50 раз): «не могут сказать „и т. д.“» (6.42, 6.432)", "правило 3.325; 13.12", "ТЛФ"),
    (r"\b[Ll]á (?:ëa|ecë)\b", "простое отрицание глагола — *ui* (*ui ëa*, *ui ecë*); *lá* — для члена предложения (Трактат 6.36, 6.374 и др., 29.11)", "курс §5.5.4.3, стр. 8830", "ТЛФ"),  # только «Трактат»: в «Фаусте» системы смешаны сознательно (README, после 803)
    (r"\b(?!(?:[Cc]ala|[Hh]ala|[Rr]antala|[Tt]amala|[Aa]lcala)\b)\w{2,}(?<![iI])ala\b",  # 11.12.2026: обобщено (estala, hilyala в 4.1273; lantala в «Фаусте» 728); исключения — имена
 "действительное причастие — на *-ila* (*oryaila*), не *-la* (Markirya)", "курс §9.1.1; kvenya-formy, строка 19"),
    (r"\b[Ss][aá]v\w*(?:\s+\w+){0,2}\s+\w+nna\b", "Q *sav-* «believe» — с прямым дополнением (*savin Elessar*, VT49/27), не с направительным; при отглагольном *savië* — притяжательный (11.12.2026: 6.33, 5.1361, 5.1363)", "Eldamo; курс 11524"),
    (r"\bquétin(?:a|ë|ar)\b", "страд. прич. от *quet-* — *quetina* без удлинения (курс 13636 сл., `kvenya-formy.md`, стр. 40; 4.124 и 5.242 — 11.12.2026)", "курс 13636"),
    (r"\bui (?!ëa\b|ná\b)\w+(?:lvë|ntë|ttë)\b|\bui (?:polis|samis|quetis|tanas)\b", "при *ui* личный суффикс — на *ui*, время — на глаголе: *uis polë*, *uilvë quetë* (курс 8722 сл.: *uis mastëa*; 11.12.2026: 4.0412, 5.132, 5.4733, 5.476)", "курс 8722"),
    (r"\btancatain(?:a|ë|ar)\b", "страд. прич. от *tancata-* — *tancatina*: глагол полусильный (прош. *tancantë*, PE17/76), у полусильных *-a* заменяется: *nahta- → nahtina* (курс 13652). 11.12.2026 я «исправил» на *tancataina* по правилу слабых, не прочитав пометку 29.11 в 3.4", "курс 13652"),
    (r"\bequesseva\b", "притяж. от *eques* — *equessua* (*pilindua*, курс 16970 сл.; 11.12.2026: парадигма *equess-* целиком)", "курс 16970 сл."),
    (r"\bequessennar\b", "напр. мн. от *eques* — *equessinnar* (*pilindinnar*, курс 16986); ед. — *equessenna* (11.12.2026: парадигма целиком)", "курс 16986"),
    (r"\bequessellon\b", "отл. мн. от *eques* — *equessillon* (курс: *pilindillon*, 16988; 5.21, 11.12.2026)", "курс 16988"),
    (r"\bequessova\b", "притяж. от *eques* — *equessua* (*-wa* → *-ua* у основы со стечением, *pilindua*; kvenya-formy, стр. 41; 5.233, 11.12.2026)", "курс 16970 сл."),
    (r"\bequessessen\b", "мест. мн. от *eques* (основа *equess-*) — *equessissen* (курс: *pilindissen*, *caimasambissen*; 4.122, 11.12.2026)", "курс 16975 сл."),
    (r"\bRasse(?:lo|lessë|len)\b", "основа имени — *Rassell-*: *Rassello*, *Rassellessë* (5.4 у автора; 11.12.2026 дважды *Rasselo* — 5.02, 4.0031)", "решение по именам"),
    (r"\b[Uu]i (?!almë)\w+?(?:tyë|lyë|ldë|lmë|lvë|ntë|nquë|stë|ttë)\b", "суффикс лица — на *ui-*, глагол без суффикса: *uityë samë*, не *ui samityë* (курс 8954–8956: *uin(ye) mantë*)", "свод стр. 51; Фауст 3580, 3581, 3619, 2764, 2786 (23.12)"),
    (r"\btelcor\b", "мн. ч. *telco* — *telqui* (класс *ranco*, курс 6374, Ety/TÉLEK)", "Фауст 2426, 3601 (23.12)"),
    (r"\btann(?:ë|es|en|elvë)\b", "прош. от *tana-* «показывать» — *\\*tananë* (курс 8245–8249); *tannë* читается как *tanna* «туда» (11.12.2026, 4.0031)", "курс 8245"),
]


AVTOR = []


def stroki():
    out = []
    p = os.path.join(ROOT, "proekty", "tractatus-quenya", "stranica.md")
    for line in open(p, encoding="utf-8"):
        if not line.startswith("| "):
            continue
        c = line.split(" | ")
        if len(c) < 3:
            continue
        m = re.match(r"\*((?:\\\*|[^*])+)\*", c[2].strip())  # 29.11: и с экранированной \* внутри (6.3631, 6.372)
        if m:
            # 13.12.2026: строки автора («(автор)» после текста) не правлю — правило «фраз автора заново не переводить»
            if c[2].strip()[m.end():].lstrip().startswith("(автор)"):
                AVTOR.append(c[0].strip("| ").strip())
                continue
            out.append(("ТЛФ " + c[0].strip("| ").strip(), m.group(1)))
    p = os.path.join(ROOT, "proekty", "faust-kvenya", "README.md")
    for line in open(p, encoding="utf-8"):
        # 13.12.2026: было «> (?:[A-Z]+\. )?***…***  (N:» — пропускало «(558–559:», «(645–646:» и «FAUST (allein). ***» (849)
        m = re.match(r"> [^*]*?(?:\*\([^*]+\)\*[^*]*?)?\*\*\*(.+?)\*\*\*\s*\((\d+)(?:[–-]\d+)?:", line)  # 22.12: и с ремаркой *(…)* перед стихом (678, 728)
        if m:
            out.append(("Фауст " + m.group(2), m.group(1)))
    return out


def main():
    st = stroki()
    n = 0
    for pr in PRAVILA:
        rx, chto, gde = pr[:3]
        tolko_v = pr[3] if len(pr) > 3 else ""  # 4-й элемент: правило только для строк с этим началом
        for kde, txt in st:
            if not kde.startswith(tolko_v):
                continue
            if re.search(rx, txt):
                n += 1
                print("%-14s %-40s | %s  [%s]" % (kde, txt[:40], chto, gde))
    n += prichastiya(st)
    print("строк просмотрено: %d; находок: %d; строк автора пропущено: %d" % (len(st), n, len(AVTOR)))


def prichastiya(st):
    """23.12.2026, пробуждение 00:08: действительное причастие на *-ila* от глагола с основой на *-a* сохраняет *a*
    (*orya- → oryaila*, свод стр. 46; курс 13614–13622). Я написал *tanila* от *tana-* — через несколько минут после
    того, как прочёл свод целиком. Правило: слово X+ila(ë/r), если в Eldamo (q/mq/nq) есть глагол «X+a-», а глагола «X-» нет."""
    import xml.etree.ElementTree as ET
    xml = os.path.join(ROOT, "inbox", "eldamo", "src", "data", "eldamo-data.xml")
    if not os.path.exists(xml):
        print("(причастия не проверены: нет", xml, ")")
        return 0
    glag, slova = set(), set()
    for w in ET.parse(xml).getroot().iter("word"):
        if w.get("l") in ("q", "mq", "nq"):
            v = (w.get("v") or "").rstrip("¹²³⁴").rstrip("-").lower()
            slova.add(v)
            if (w.get("speech") or "").startswith("vb"):
                glag.add(v)
    n = 0
    for kde, txt in st:
        for m in re.finditer(r"\b(\w+?)il(a|ë|ar)\b", txt.lower()):
            x = m.group(1)
            lemma = m.group(0)[:-1] if m.group(2) == "ar" else m.group(0)
            if lemma in slova or lemma.replace("ë", "e") in slova:  # готовое имя (*tintila* «twinkler», нкв. *laitilë* «falsehood») — не причастие
                continue
            if x + "a" in glag and x not in glag:
                n += 1
                print("%-14s %-40s | *%s* — от *%sa-*? Основа на *-a* сохраняется: *%saila* (свод стр. 46)" % (kde, m.group(0), m.group(0), x, x))
            elif x + "a" in glag and x in glag and "--dvusm" in os.sys.argv:
                # оба глагола есть (*tan-* «make» и *tana-* «show»): форма верна для *x-*, но для *xa-* — нет; печатать по запросу
                print("%-14s %-40s | *%s* — от *%s-* или от *%sa-*? (для второго — *%saila*)" % (kde, m.group(0), m.group(0), x, x, x))
    return n


main()
