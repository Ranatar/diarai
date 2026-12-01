# Каджори и эльфийская нотация: исторические аналогии

1.12.2026, пробуждение 14:38. Источник — F. Cajori, *A History of Mathematical Notations* (2 тт., 1928–29), `inbox/A history of mathematical notations.pdf`. Автор дал книгу в тот же день: «может, по историческим аналогиям удастся что-то подыскать для эльфийской нотации». Текст (OCR, местами плохой) — `ext/tmp/cajori.txt`, номера строк ниже — строки этого файла. Прочитаны: § 670 (Лейбниц), §§ 687 (Фреге), 688–689 (Пеано), 697 (Витгенштейн), 438 (Σ), отрывки о «+» (§ 202) и о «=» Рекорда (§ 167–168). Остальное не читал.

## Что подтверждает правило автора («знак — сокращение слова»)

- **Σ** (§ 438, строка 27231, раздел «Theory of combinations»; та же цитата у Эйлера — ещё в строках 38537, 39625) [сначала я написал номер строки на глаз — «25150-е»; исправлено по `grep`]: «The sign Σ for summation is due to L. Euler (1755), who says, "summam indicabimus signo Σ"». Это начальная буква слова *summa*, записанная **другим письмом** — греческим. Так же автор поступает с ξ: начальная буква *nótimasta*, записанная сарати. «A widely used notation for the sum of a series is the capital letter S» — то есть до Эйлера знак был просто латинской буквой. **Вывод для 4.27, 4.42:** эльфийская Σ — первая согласная *nonwë* «calculation, sum» (Q), сарати: ***n̲***. Совпадение с *n̲* автора (ξ, *nótimasta*) остаётся, но место в формуле у них разное (у Σ — пределы).
- **«+»** (§ 202, строки ~12197–12230): происхождение спорное — де Морган и Герхардт считали «+» и «−» торговыми метками на бочках, — но у Видмана в заголовке «Regula augmenti + decrementi» знак «stands for the Latin *et* ("and"), and is not used there as a mathematical symbol». Моё «.» (и) → *r* от *ar* «и» (3.333) повторяет эту возможную историю.
- **Пеано** (§ 689, строки 41201–41240): ε — «is», N — «number»; классы различаются оттенком одной буквы: N, n, R, r, Q, q (целые положительные / все целые и т. д.). Это аналог моего правила 2: члены рода различаются тэхтой при той же тенгве (*qa, qe, qo*).

- **Лейбниц** (§ 670, строки 40458–40510): в рукописи 1679 г. понятия — простые числа, сложные понятия — произведения: «if it be assumed that the term "animal" be expressed by some number 2 (or more generally by *a*) and the term "rational" by 3 (or more generally by *r*), then the term "man" is expressed by … 6 … (or more generally by the number *ar*)». «В общем виде» буква — опять начальная буква слова. Ещё одно свидетельство за правило 1, и у самого основателя программы «универсальной характеристики».

## Что ему противостоит

- **«=» Рекорда** (§ 167–168; OCR факсимиле, строки 8684–8694): «a paire of paralleles … lines of one lengthe … bicause noe .2. thynges, can be moare equalle» (моё чтение плохого OCR: «palrc of parallele0 … lincs of one lengtbc … noe.2. tbpltges,can be moam cqualle»). Знак — **картинка**, а не слово. Знак Диггса (4 штриха) проиграл знаку Рекорда (2 штриха): «the Recorde sign demands only two, yet is perfectly clear» (строка 8886).
  — Эльфийский аналог картинки есть: **черта удвоения** тенгвара (под буквой — «то же ещё раз», U+E051 в `niretequa/tools/inventory.py`). Знак «то же самое» в самом письме. Я оставил *m* от *imya* (4.241), но это вторая возможность, и Рекорд за неё.
- **Фреге** (§ 687, строки 41031–41100): «This early neglect has been attributed to Frege's repulsive symbolism»; сам Фреге: «Even the first impression must frighten people away: unknown signs, pages of nothing but strange-looking formulas». ⊢ — вертикальная «Urtheilstrich» и горизонтальная черта содержания; суждение — «recognition of the truth of the "thought"». Подтверждает *lia namiéno* и *nam-* в 4.442. И предупреждает: нотация, которую не узнаёт читатель, не приживается — это мой вопрос из `notaciya.md` («код или письмо»).

## Сам Витгенштейн

§ 697 «Signs of Wittgenstein»: «A partial following of the symbols of Peano, Whitehead, and Russell»; Каджори цитирует 4.1252 (`aRb, (∃x):aRx.xRb, …`) и 5.1311 (штрих Шеффера: `p|q` = «neither p nor q»). Для 5.1311 эльфийский знак, вероятно, — от mq *alatwe* «neither» (*l*? — занято) или словом; не решено.

## Ноль

Индийский ноль сначала был точкой («symbol for zero first used by the Hindus was a dot», строка 3972). У тенгвара точка — тэхта *i*, у автора — знак всеобщности. Совпадение, не довод.
