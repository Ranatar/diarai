"""Объём двух 4D-аналогов олоида Монте-Карло — точный признак принадлежности.

Тело — смесь точек «дисков» i с центрами c_i по оси x (радиус 1):
  K_inf: диск D_y (c=-1/2, поперечная координата |y|) и шар B (c=+1/2, поперечная |(z,w)|);
  K3:    D_y (c=-1/2, |y|), D_z (c=+1/2, |z|), D_w (c=+1/2, |w|).
При весах wt_i (Σ wt = 1, wt_i ≥ t_i) координата x пробегает [L, U]:
  L = Σ c_i wt_i - sqrt(wt_i² - t_i²)  (выпукла),  U = Σ c_i wt_i + sqrt(wt_i² - t_i²) (вогнута).
Так как L ≤ U всюду, точка в теле ⇔ Σ t_i ≤ 1 и min L ≤ x ≤ max U
(на отрезке от argmin L к argmax U есть вес, где обе нужные границы выполнены).
max U по Лагранжу: c_i + wt_i/sqrt(wt_i²-t_i²) = μ ⇒ wt_i = t_i r_i / sqrt(r_i²-1), r_i = μ - c_i;
Σ wt_i(μ) = 1 — бисекция по μ. Для min L так же, r_i = c_i - μ.

Запуск: python3 obem_mk2.py [N] [seed]
"""
import sys
import numpy as np

np.seterr(divide="ignore", invalid="ignore")

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000000
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 11)


def extremum(c, T, sign):
    """sign=+1: max U, sign=-1: min L. c: (k,), T: (k, n)."""
    c = np.asarray(c, float)[:, None]
    # r_i = sign*(μ - c_i) ≥ 1; параметр: m = sign*μ, r_i = m - sign*c_i
    sc = sign * c
    base = sc.max(axis=0) + 1  # m > base
    lo = np.log(np.full(T.shape[1], 1e-18))
    hi = np.log(np.full(T.shape[1], 1e9))

    def wts(lg):
        m = base + np.exp(lg)
        r = m - sc
        return T * r / np.sqrt(r * r - 1)

    for _ in range(90):
        mid = (lo + hi) / 2
        s = wts(mid).sum(axis=0)
        big = s > 1  # слишком большие веса -> увеличить m
        lo = np.where(big, mid, lo)
        hi = np.where(big, hi, mid)
    W = wts((lo + hi) / 2)
    W = W / W.sum(axis=0)  # подправить сумму до 1 (ошибка бисекции)
    W = np.maximum(W, T)
    return (c * W + sign * np.sqrt(np.maximum(W * W - T * T, 0))).sum(axis=0)


def member(X, body):
    x, y, z, w = X
    if body == "inf":
        c = [-0.5, 0.5]
        T = np.array([np.abs(y), np.hypot(z, w)])
    else:
        c = [-0.5, 0.5, 0.5]
        T = np.array([np.abs(y), np.abs(z), np.abs(w)])
    T = np.maximum(T, 1e-300)
    ok = T.sum(axis=0) <= 1
    res = np.zeros(X.shape[1], bool)
    if ok.any():
        Ts = T[:, ok]
        U = extremum(c, Ts, +1)
        L = extremum(c, Ts, -1)
        res[ok] = (L <= x[ok]) & (x[ok] <= U)
    return res


LO = np.array([-1.5, -1.0, -1.0, -1.0])
HI = np.array([1.5, 1.0, 1.0, 1.0])
BOX = np.prod(HI - LO)

if __name__ == "__main__":
    # точки образующих (чуть внутрь к началу координат) — внутри; за ними — вне
    t = np.linspace(0.1, 2 * np.pi, 9)
    Cy = np.array([-0.5 + np.cos(t), np.sin(t), 0 * t, 0 * t])
    Cw = np.array([0.5 + np.cos(t), 0 * t, 0 * t, np.sin(t)])
    Sx = np.array([0.5 + np.cos(t) * 0.6, 0 * t, np.sin(t) * 0.6, np.full_like(t, 0.8)])
    for nm, G in (("C_y", Cy), ("C_w", Cw), ("S", Sx)):
        print(nm, "inf: внутри", member(G * 0.999, "inf").all(), "снаружи", (~member(G * 1.01, "inf")).all(),
              "| K3: внутри", member(G * 0.999, "3").all(), "снаружи", (~member(G * 1.01, "3")).all())
    exact = {"inf": np.pi * np.sqrt(3) / 2, "3": np.sqrt(3)}
    hits = {"inf": 0, "3": 0}
    chunk = 200000
    for i in range(0, N, chunk):
        k = min(chunk, N - i)
        X = LO[:, None] + (HI - LO)[:, None] * rng.random((4, k))
        for b in hits:
            hits[b] += int(member(X, b).sum())
    for b, h in hits.items():
        p = h / N
        v, e = BOX * p, BOX * np.sqrt(p * (1 - p) / N)
        print(f"K_{b}: N={N} попаданий={h} V≈{v:.5f} ± {e:.5f} (1σ); статья {exact[b]:.6f}; "
              f"отклонение {(v - exact[b]) / e:+.2f}σ")
