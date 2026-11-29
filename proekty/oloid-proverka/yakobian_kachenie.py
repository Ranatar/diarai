"""Проверка формул статьи «Два четырёхмерных аналога олоида» (inbox/oloid-4d-article.tex),
которые не формализованы в Lean: якобианы (eq:Jinf, eq:Jthree), объёмы и меры
границы через численный определитель Грама, кривизна в точке a=0, качение (eq:ode).

Всё численно, numpy; производные — центральными разностями, не по формулам статьи.
"""
import numpy as np

H = 1e-6


def nvec_inf(a, th, sb=1):
    B = np.sqrt(1 + 2 * a)
    rho = np.sqrt(1 - a * a)
    return np.array([a, sb * B, rho * np.cos(th), rho * np.sin(th)])


def F_inf(a, th, t, sb=1):
    n = nvec_inf(a, th, sb)
    p = np.array([-0.5 + a / (1 + a), n[1] / (1 + a), 0, 0])
    q = np.array([0.5 + a, 0, n[2], n[3]])
    return (1 - t) * p + t * q


def nvec_3(a, sb=1, e=1, d=1):
    B = np.sqrt(1 + 2 * a)
    rho = np.sqrt(1 - a * a)
    return np.array([a, sb * B, e * rho, d * rho])


def F_3(a, u, v, sb=1, e=1, d=1):
    n = nvec_3(a, sb, e, d)
    p = np.array([-0.5 + a / (1 + a), n[1] / (1 + a), 0, 0])
    qz = np.array([0.5 + a, 0, n[2], 0])
    qw = np.array([0.5 + a, 0, 0, n[3]])
    return (1 - u - v) * p + u * qz + v * qw


def jac(F, x):
    x = np.asarray(x, float)
    cols = []
    for i in range(len(x)):
        dx = np.zeros_like(x)
        dx[i] = H
        cols.append((F(*(x + dx)) - F(*(x - dx))) / (2 * H))
    return np.array(cols).T


def gram(D):
    return np.sqrt(abs(np.linalg.det(D.T @ D)))


def h_inf(n):
    a, b, c, d = n
    return max(-a / 2 + np.hypot(a, b), a / 2 + np.sqrt(a * a + c * c + d * d))


def h_3(n):
    a, b, c, d = n
    return max(-a / 2 + np.hypot(a, b), a / 2 + np.hypot(a, c), a / 2 + np.hypot(a, d))


def check_support():
    """Грани действительно опорные: <n,F> = h(n), и все три (две) образующие активны."""
    rng = np.random.default_rng(3)
    worst = 0
    for _ in range(2000):
        a = rng.uniform(-0.5, 1)
        th = rng.uniform(0, 2 * np.pi)
        t = rng.uniform()
        n = nvec_inf(a, th)
        worst = max(worst, abs(n @ F_inf(a, th, t) - h_inf(n)))
        u, v = rng.uniform(size=2)
        if u + v > 1:
            u, v = 1 - u, 1 - v
        n3 = nvec_3(a)
        worst = max(worst, abs(n3 @ F_3(a, u, v) - h_3(n3)))
    print(f"опорность граней: max|<n,F> - h(n)| = {worst:.2e}")


def check_jacobians():
    rng = np.random.default_rng(5)
    e1 = e3 = 0
    for _ in range(300):
        a = rng.uniform(-0.45, 0.95)
        th = rng.uniform(0, 2 * np.pi)
        t = rng.uniform(0.05, 0.95)
        B = np.sqrt(1 + 2 * a)
        rho = np.sqrt(1 - a * a)
        nn = np.sqrt(2 * (1 + a))
        J = nn / B * ((1 - t) * t * rho**2 / (1 + a) ** 2 + t**2 * B**2 / (1 + a))
        e1 = max(e1, abs(gram(jac(F_inf, [a, th, t])) / J - 1))
        u, v = rng.uniform(0.05, 0.45, size=2)
        nn3 = np.sqrt((3 - a) * (1 + a))
        J3 = nn3 / B * ((1 - u - v) * rho**2 / (1 + a) ** 2 + (u + v) * B**2 / (1 + a))
        e3 = max(e3, abs(gram(jac(F_3, [a, u, v])) / J3 - 1))
    print(f"якобианы: max относит. расхождение J_inf {e1:.2e}, J_3 {e3:.2e}")


def integrals():
    """A и V через численный Грам; a = (s^2-1)/2, s = B в (0, sqrt3) — Гаусс–Лежандр."""
    xs, ws = np.polynomial.legendre.leggauss(40)
    s = (xs + 1) / 2 * np.sqrt(3)
    ws_s = ws / 2 * np.sqrt(3)
    tx, tw = np.polynomial.legendre.leggauss(16)
    t = (tx + 1) / 2
    tw = tw / 2
    A = V = 0.0
    for si, wsi in zip(s, ws_s):
        a = (si**2 - 1) / 2
        nn = np.sqrt(2 * (1 + a))
        for ti, twi in zip(t, tw):
            # по theta — симметрия (поворот в zw), по знаку b — множитель 2
            g = gram(jac(lambda s_, th_, t_: F_inf((s_**2 - 1) / 2, th_, t_), [si, 0.3, ti]))
            Fp = F_inf(a, 0.3, ti)
            N = nvec_inf(a, 0.3) / nn
            w = wsi * twi * 2 * np.pi * 2  # параметр s, da уже в Граме
            A += w * g
            V += w * g * (Fp @ N) / 4
    print(f"K_inf: A = {A:.6f} (статья {np.pi * (2 * np.sqrt(3) + np.log(2 + np.sqrt(3))):.6f}),"
          f" V = {V:.6f} (статья {np.pi * np.sqrt(3) / 2:.6f})")
    A = V = 0.0
    # симплекс u,v: u = (1-r)*x, v = r*x ... берём коллапс Дуффи: u = x(1-y), v = x y, якобиан x
    for si, wsi in zip(s, ws_s):
        a = (si**2 - 1) / 2
        nn = np.sqrt((3 - a) * (1 + a))
        for xi, xwi in zip(t, tw):
            for yi, ywi in zip(t, tw):
                u, v = xi * (1 - yi), xi * yi
                g = gram(jac(lambda s_, u_, v_: F_3((s_**2 - 1) / 2, u_, v_), [si, u, v]))
                N = nvec_3(a) / nn
                w = wsi * xwi * ywi * xi * 8  # 8 комбинаций знаков
                A += w * g
                V += w * g * (F_3(a, u, v) @ N) / 4
    from math import sqrt
    # статья: A3 = 2 * int_0^sqrt3 sqrt((7-s^2)(1+s^2)) ds
    A3 = 2 * sum(wsi * sqrt((7 - si**2) * (1 + si**2)) for si, wsi in zip(s, ws_s))
    print(f"K3:    A = {A:.6f} (статья {A3:.6f}), V = {V:.6f} (статья {sqrt(3):.6f})")


def curvature():
    a, th, t = 0.0, 0.0, 0.5
    D = jac(F_inf, [a, th, t])
    Fa, Fth, Ft = D.T
    print("F_a, F_θ, F_t =", np.round(Fa, 6), np.round(Fth, 6), np.round(Ft, 6))

    def Nf(a_, th_, t_):
        n = nvec_inf(a_, th_)
        return n / np.linalg.norm(n)

    DN = jac(Nf, [a, th, t])
    # оператор формы в базисе F_a,F_θ,F_t: DN = D @ S
    S, *_ = np.linalg.lstsq(D, DN, rcond=None)
    print("остаток DN - D S:", f"{np.abs(D @ S - DN).max():.1e}")
    g = D.T @ D
    II = D.T @ DN
    ev = np.sort(np.linalg.eigvals(np.linalg.solve(g, II)).real)
    print("собств. значения дифференциала нормали:", np.round(ev, 6),
          " статья: 0,", round(np.sqrt(2), 6), ",", round(3 / (2 * np.sqrt(2)), 6))
    U = Fa - Ft / 3
    c = np.linalg.solve(D, U) if False else np.array([1, 0, -1 / 3])
    X = np.array([c, [0, 1, 0]]).T  # U и F_θ в координатах параметров
    gg = X.T @ g @ X
    ii = X.T @ II @ X
    print("U·F_θ =", round(U @ Fth, 9), " U·F_t =", round(U @ Ft, 9),
          " секц. кривизна span(U,F_θ) =", round(np.linalg.det(ii) / np.linalg.det(gg), 6),
          "(статья 1.5)")


def rolling(steps=4000):
    """Одна ветвь (eq:phi), ε=δ=+1, φ: 0 → π. Интегрируем Q' = QΩ, v' = -Q'p."""
    def nphi(ph):
        a = 1 - 1.5 * np.sin(ph) ** 2
        b = np.sqrt(3) * np.cos(ph)
        rho = np.sqrt(1.5 * (1 + a)) * np.sin(ph)
        return np.array([a, b, rho, rho]), a

    def N(ph):
        n, _ = nphi(ph)
        return n / np.linalg.norm(n)

    def verts(ph):
        n, a = nphi(ph)
        p = np.array([-0.5 + a / (1 + a), n[1] / (1 + a), 0, 0])
        return p, np.array([0.5 + a, 0, n[2], 0]), np.array([0.5 + a, 0, 0, n[3]])

    def dN(ph):
        return (N(ph + H) - N(ph - H)) / (2 * H)

    def Om(ph):
        n, d = N(ph), dN(ph)
        return np.outer(n, d) - np.outer(d, n)

    # ортогональность N' разностям вершин
    worst = 0
    for ph in np.linspace(0.01, np.pi - 0.01, 200):
        p, qz, qw = verts(ph)
        d = dN(ph)
        worst = max(worst, abs(d @ (qz - p)), abs(d @ (qw - p)))
    print(f"качение: max|<N',q-p>| = {worst:.1e}")

    e0 = np.array([0, 0, 0, 1.0])
    # Q(0): поворот, переводящий N(0) в e0 (отражение Хаусхолдера * отражение = поворот)
    n0 = N(1e-9)
    Q = np.eye(4)
    w_ = n0 - e0
    Q = Q - 2 * np.outer(w_, w_) / (w_ @ w_)
    # Q n0 = e0, det = -1 -> домножим отражением в e0^⊥
    R = np.eye(4)
    R[0, 0] = -1
    Q = R @ Q
    assert np.allclose(Q @ n0, e0) and np.linalg.det(Q) > 0
    p0, _, _ = verts(1e-9)
    v = -e0 * (e0 @ (Q @ p0))
    phs = np.linspace(1e-9, np.pi - 1e-9, steps + 1)
    traj = [(Q.copy(), v.copy())]
    for k in range(steps):
        a_, b_ = phs[k], phs[k + 1]
        hh = b_ - a_
        # RK4 для Q и v вместе: v' = -Q Ω p
        def f(ph, Q_):
            p, _, _ = verts(ph)
            dQ = Q_ @ Om(ph)
            return dQ, -dQ @ p
        k1 = f(a_, Q)
        k2 = f(a_ + hh / 2, Q + hh / 2 * k1[0])
        k3 = f(a_ + hh / 2, Q + hh / 2 * k2[0])
        k4 = f(b_, Q + hh * k3[0])
        Q = Q + hh / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        v = v + hh / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        traj.append((Q.copy(), v.copy()))
    errQN = errH = errOrth = slip = 0
    for k in range(1, steps):
        Qk, vk = traj[k]
        ph = phs[k]
        errOrth = max(errOrth, np.abs(Qk.T @ Qk - np.eye(4)).max())
        errQN = max(errQN, np.abs(Qk @ N(ph) - e0).max())
        p, qz, qw = verts(ph)
        # точка контакта на H и тело по одну сторону: h_K(N) + <e0,v> = 0
        errH = max(errH, abs(e0 @ (Qk @ p + vk)), abs(h_3(N(ph)) + e0 @ vk))
        # проскальзывание: скорость материальной точки в контакте, конечной разностью траектории
        (Qm, vm), (Qp, vp) = traj[k - 1], traj[k + 1]
        dt = phs[k + 1] - phs[k - 1]
        for u in (p, qz, qw, (p + qz + qw) / 3):
            vel = ((Qp - Qm) @ u + (vp - vm)) / dt
            slip = max(slip, np.abs(vel).max())
    print(f"  |QᵀQ-I| ≤ {errOrth:.1e}, |QN-e0| ≤ {errQN:.1e}, на H и опорно ≤ {errH:.1e}, "
          f"скорость точек контакта ≤ {slip:.1e}")
    Q1, v1 = traj[-1]
    print("  поза в конце ветви: det Q =", round(np.linalg.det(Q1), 6),
          " смещение v =", np.round(v1, 4))


if __name__ == "__main__":
    check_support()
    check_jacobians()
    integrals()
    curvature()
    rolling()
