"""Шаг винта за замкнутый обход при качении без закрутки (eq:ode статьи) для эллипсоида общего вида в R^4
и случайных замкнутых петель нормалей. Вопрос: нулевой ли шаг всегда, или это свойство K3/маршрута.
Опорная точка эллипсоида {x: xᵀA⁻¹x ≤ 1} по нормали N: p = A N / sqrt(Nᵀ A N).
Запуск: python3 -I shag_ellipsoid.py [петель] [шагов]
"""
import sys
import numpy as np

LOOPS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
STEPS = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
rng = np.random.default_rng(42)
e0 = np.array([0, 0, 0, 1.0])
Bm = rng.normal(size=(4, 4))
A = Bm @ Bm.T + 0.5 * np.eye(4)          # эллипсоид общего вида
C = rng.normal(size=(LOOPS, 5, 4))        # коэффициенты петель


def Nf(s, c):
    n = c[0] + c[1] * np.cos(s) + c[2] * np.sin(s) + c[3] * np.cos(2 * s) + c[4] * np.sin(3 * s)
    return n / np.linalg.norm(n)


def dN(s, c, h=1e-6):
    return (Nf(s + h, c) - Nf(s - h, c)) / (2 * h)


def p_of(N):
    return A @ N / np.sqrt(N @ A @ N)


def roll(c):
    n0 = Nf(0, c)
    w = n0 - e0
    Q = np.eye(4) - 2 * np.outer(w, w) / (w @ w)
    R = np.eye(4); R[0, 0] = -1
    Q = R @ Q
    v = -e0 * (e0 @ (Q @ p_of(n0)))
    Q0, v0 = Q.copy(), v.copy()
    ss = np.linspace(0, 2 * np.pi, STEPS + 1)

    def f(s, Q_):
        n, d = Nf(s, c), dN(s, c)
        dQ = Q_ @ (np.outer(n, d) - np.outer(d, n))
        return dQ, -dQ @ p_of(n)
    slip = 0
    for k in range(STEPS):
        a, b = ss[k], ss[k + 1]; h = b - a
        k1 = f(a, Q); k2 = f(a + h / 2, Q + h / 2 * k1[0]); k3 = f(a + h / 2, Q + h / 2 * k2[0]); k4 = f(b, Q + h * k3[0])
        Q = Q + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        v = v + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    Rel = Q @ Q0.T
    t = v - Rel @ v0
    R3 = Rel[:3, :3]
    ang = np.degrees(np.arccos(np.clip((np.trace(R3) - 1) / 2, -1, 1)))
    wv, V = np.linalg.eig(R3)
    ax = np.real(V[:, np.argmin(np.abs(wv - 1))]); ax /= np.linalg.norm(ax)
    K = (R3 - R3.T) / 2
    if np.array([K[2, 1], K[0, 2], K[1, 0]]) @ ax < 0:
        ax = -ax
    return ang, t[:3] @ ax, np.abs(Rel @ e0 - e0).max(), t @ e0


for i in range(LOOPS):
    ang, pitch, err, te = roll(C[i])
    print(f"петля {i}: угол {ang:10.5f}°, шаг (правый винт) {pitch:+.6f}, |Rel e0−e0| {err:.1e}, t·e0 {te:+.1e}")
