"""Объём двух 4D-аналогов олоида методом Монте-Карло, без выпуклых оболочек.

Признак принадлежности. Выпуклая оболочка объединения выпуклых множеств —
это смеси их точек. Образующие заменяем их выпуклыми оболочками:
окружность C_y -> диск D_y, сфера S -> шар B, C_z, C_w -> диски D_z, D_w.

K_inf: X = (1-l) P + l Q, P в D_y (плоскость xy, центр -1/2), Q в B (xzw, центр +1/2).
  y = (1-l) P_y, (z,w) = l (Q_z,Q_w); остаётся x — проверка интервала.
K3:   X = al P + be Qz + ga Qw, al+be+ga = 1.
  y = al P_y, z = be Qz_z, w = ga Qw_w; x — сумма трёх интервалов.
Для заданных весов условие — проверка интервала; по весам — перебор сетки
с уточнением около лучшего (запас «slack» вогнут по весам).

Запуск: python3 obem_mk.py [N] [seed]
"""
import sys
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1)

LO = np.array([-1.5, -1.0, -1.0, -1.0])
HI = np.array([1.5, 1.0, 1.0, 1.0])
BOX = np.prod(HI - LO)


def disk_x(c, wt, t):
    """Смесь wt*P, P в диске радиуса 1 с центром c по x, другая координата
    wt*P_t = t. Возвращает (min, max) вклада в x и признак допустимости."""
    with np.errstate(divide="ignore", invalid="ignore"):
        r2 = wt**2 - t**2
    ok = r2 >= 0
    r = np.sqrt(np.where(ok, r2, 0.0))
    return wt * c - r, wt * c + r, ok


def slack_inf(X, l):
    x, y, z, w = X
    lo1, hi1, ok1 = disk_x(-0.5, 1 - l, y)
    # шар: l*Q, (z,w) заданы, радиус по x: sqrt(l^2 - z^2 - w^2)
    r2 = l**2 - z**2 - w**2
    ok2 = r2 >= 0
    r = np.sqrt(np.where(ok2, r2, 0.0))
    lo, hi = lo1 + 0.5 * l - r, hi1 + 0.5 * l + r
    s = np.minimum(x - lo, hi - x)
    return np.where(ok1 & ok2, s, -np.inf)


def in_inf(X):
    # X: (4, n). Перебор l по сетке, затем уточнение.
    n = X.shape[1]
    best = np.full(n, -np.inf)
    bl = np.zeros(n)
    for l in np.linspace(0, 1, 201):
        s = slack_inf(X, l)
        m = s > best
        best[m], bl[m] = s[m], l
    h = 1 / 200
    for _ in range(12):
        for d in (-h, h):
            l = np.clip(bl + d, 0, 1)
            s = slack_inf(X, l)
            m = s > best
            best[m], bl[m] = s[m], l[m]
        h /= 2
    return best >= 0


def slack_3(X, be, ga):
    x, y, z, w = X
    al = 1 - be - ga
    lo1, hi1, ok1 = disk_x(-0.5, al, y)
    lo2, hi2, ok2 = disk_x(0.5, be, z)
    lo3, hi3, ok3 = disk_x(0.5, ga, w)
    ok = ok1 & ok2 & ok3 & (al >= 0)
    s = np.minimum(x - (lo1 + lo2 + lo3), (hi1 + hi2 + hi3) - x)
    return np.where(ok, s, -np.inf)


def in_3(X):
    n = X.shape[1]
    best = np.full(n, -np.inf)
    bb = np.zeros(n)
    bg = np.zeros(n)
    g = np.linspace(0, 1, 61)
    for be in g:
        for ga in g:
            if be + ga > 1:
                continue
            s = slack_3(X, be, ga)
            m = s > best
            best[m], bb[m], bg[m] = s[m], be, ga
    h = 1 / 60
    for _ in range(14):
        for db, dg in ((-h, 0), (h, 0), (0, -h), (0, h), (h, -h), (-h, h)):
            be = np.clip(bb + db, 0, 1)
            ga = np.clip(bg + dg, 0, 1)
            s = slack_3(X, be, ga)
            m = s > best
            best[m], bb[m], bg[m] = s[m], be[m], ga[m]
        h /= 2
    return best >= 0


def mk(test, N, chunk=20000):
    hits = 0
    for i in range(0, N, chunk):
        k = min(chunk, N - i)
        X = (LO[:, None] + (HI - LO)[:, None] * rng.random((4, k)))
        hits += int(test(X).sum())
    p = hits / N
    return BOX * p, BOX * np.sqrt(p * (1 - p) / N), hits


if __name__ == "__main__":
    # проверка признака на точках образующих и вне
    t = np.linspace(0, 2 * np.pi, 7)
    Cy = np.array([-0.5 + np.cos(t), np.sin(t), 0 * t, 0 * t])
    Cz = np.array([0.5 + np.cos(t), 0 * t, np.sin(t), 0 * t])
    far = np.array([[1.6], [0], [0], [0]])
    print("C_y в K_inf:", in_inf(Cy * 0.999).all(), " C_y,C_z в K3:",
          in_3(Cy * 0.999).all(), in_3(Cz * 0.999).all(),
          " (1.6,0,0,0) вне:", (~in_inf(far)).all(), (~in_3(far)).all())
    for name, test, exact in (("K_inf", in_inf, np.pi * np.sqrt(3) / 2),
                              ("K3", in_3, np.sqrt(3))):
        v, e, h = mk(test, N)
        print(f"{name}: N={N} попаданий={h}  V≈{v:.4f} ± {e:.4f} (1σ); "
              f"по статье {exact:.6f}; отклонение {(v - exact) / e:+.2f}σ")
