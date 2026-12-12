"""faust_stroki.py N [M] — строки N..M `ext/faust/faust.txt` с номерами; пустые строки видны как «(пусто)».

12.12.2026: дважды за вечер (хор ангелов, хор жён) номера строк съехали на единицу,
потому что я считал их по выводу `sed -n N,Mp`, где первая строка была пустой и не видна.
Этот скрипт печатает номер у каждой строки — считать не нужно. Перед записью раздела
«Фауста» брать номера отсюда (или из `grep -n`), не из `sed`.
"""
import os
import sys

PUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ext', 'faust', 'faust.txt')


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    n = int(sys.argv[1])
    m = int(sys.argv[2]) if len(sys.argv) > 2 else n
    with open(PUT, encoding='utf-8') as f:
        stroki = f.read().split('\n')
    for i in range(n, m + 1):
        if i < 1 or i > len(stroki):
            continue
        t = stroki[i - 1].rstrip('\r')
        print('%5d: %s' % (i, t if t.strip() else '(пусто)'))


if __name__ == '__main__':
    main()
