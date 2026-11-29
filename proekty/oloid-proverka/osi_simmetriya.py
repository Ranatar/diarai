"""Почему у K3 шаг винта за обход нулевой: симметрия обращения маршрута.

Правильная проверка — режим --4d: g_i — движения R⁴ за ветви (5×5), M = g4g3g2g1. Ищется τ, сохраняющее H
(e0 ↦ +e0) и несобственное на H, с τ g_i τ⁻¹ = g_{perm(i)}⁻¹ для перестановок обращения i ↦ k − i (mod 4).
Тогда τMτ⁻¹ сопряжено с M⁻¹, и при угле обхода ∉ {0, π} шаг винта M|_H равен нулю (довод — README).

ВНИМАНИЕ (29.11, поправка после проверки субагентом): движение одной ветви НЕ сохраняет H (Rel e0 ≠ e0),
поэтому line_of() по блоку 3×3 даёт не оси поворотов, а артефакт («угол 103.545°», «оси Li»). Режимы без --4d
печатают эти «оси» — как историю ошибки и как способ подобрать кандидата τ, который потом проверяется в R⁴.
Первая гипотеза (Π ⊃ L1, Π ⊥ L3) к тому же ошибочна и алгебраически: при σu3 = −u3 σR3σ = R3, а не R3⁻¹.
Запуск: python3 -I osi_simmetriya.py [шагов_на_ветвь] [--vse | --4d]   (--4d при 2000 шагах ≈ 15 с)
"""
import sys
import os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]  # polnyj_obhod читает sys.argv при импорте
import polnyj_obhod as po  # noqa: E402

_num = [a for a in ARGS if not a.startswith("-")]
STEPS = int(_num[0]) if _num else 3000


def line_of(Rel, t):
    """Ось винта движения X -> Rel X + t в H (координаты 0..2): точка c, направление u, угол, шаг."""
    ang, u = po.rot_info(Rel)
    R3 = Rel[:3, :3]
    # знак: направление u так, чтобы поворот был против часовой (угол в (0, π))
    w = np.array([R3[2, 1] - R3[1, 2], R3[0, 2] - R3[2, 0], R3[1, 0] - R3[0, 1]])
    if w @ u < 0:
        u = -u
    pitch = t[:3] @ u
    c, *_ = np.linalg.lstsq(np.eye(3) - R3, t[:3] - pitch * u, rcond=None)
    c = c - u * (u @ c)
    return c, u, ang, pitch


def dist(c1, u1, c2, u2):
    n = np.cross(u1, u2)
    if np.linalg.norm(n) < 1e-12:
        return np.linalg.norm(np.cross(c2 - c1, u1))
    return abs((c2 - c1) @ n) / np.linalg.norm(n)


def refl(nrm, x0):
    """Отражение в плоскости с нормалью nrm через точку x0: X -> S X + s."""
    nrm = nrm / np.linalg.norm(nrm)
    S = np.eye(3) - 2 * np.outer(nrm, nrm)
    return S, x0 - S @ x0


def line_img(S, s, c, u):
    return S @ c + s, S @ u


def same_line(c1, u1, c2, u2):
    """Невязка совпадения прямых (без учёта направления) и знак направлений."""
    par = np.linalg.norm(np.cross(u1, u2))
    off = np.linalg.norm(np.cross(c2 - c1, u1))
    return max(par, off), np.sign(u1 @ u2)


def obrashchenie(L):
    """Вторая гипотеза: отражение σ с σL1 = L4, σL2 = L3 и σu1 = u4, σu2 = u3.
    Тогда σ Ri σ = R(5−i)⁻¹, σ M σ = R1⁻¹R2⁻¹R3⁻¹R4⁻¹ = M⁻¹. Для оси M (u, угол φ, шаг p):
    σMσ — поворот вокруг σu на −φ со сдвигом p·σu; M⁻¹ — вокруг u на −φ со сдвигом −p·u.
    При φ ∉ {0, π} отсюда σu = u и p = −p, то есть p = 0."""
    (c1, u1), (c2, u2), (c3, u3), (c4, u4) = [x[:2] for x in L]
    # точка пересечения L1 и L4 (ближайшие точки)
    A = np.array([u1, -u4]).T
    s_, *_ = np.linalg.lstsq(A, c4 - c1, rcond=None)
    P14 = c1 + s_[0] * u1
    S, s = refl(u1 - u4, P14)
    print("Гипотеза 2 (σ: L1↔L4, L2↔L3), плоскость через L1∩L4 с нормалью u1 − u4:")
    for (ca, ua), (cb, ub), nm in [((c1, u1), (c4, u4), "L1→L4"), ((c4, u4), (c1, u1), "L4→L1"),
                                   ((c2, u2), (c3, u3), "L2→L3"), ((c3, u3), (c2, u2), "L3→L2")]:
        ci, ui = line_img(S, s, ca, ua)
        r, _ = same_line(ci, ui, cb, ub)
        print(f"  {nm}: невязка прямой {r:.1e}, |σu − u'| = {np.linalg.norm(ui - ub):.1e}")
    return S, s


def obrashchenie_para(L, a, b, c, d):
    """σ через La∩Lb с нормалью ua − ub; проверка σLa = Lb, σLc = Ld (с направлениями).
    Для любой пары обращения цикла (i ↔ k − i mod 4) σMσ сопряжено с M⁻¹; довод о шаге тот же:
    несобственное сопряжение переводит винт (u, φ, p) в (τu, −φ, p), а M⁻¹ = (u, −φ, −p)."""
    (ca, ua), (cb, ub), (cc, uc), (cd, ud) = [L[i][:2] for i in (a, b, c, d)]
    A = np.array([ua, -ub]).T
    s_, *_ = np.linalg.lstsq(A, cb - ca, rcond=None)
    P = ca + s_[0] * ua
    S, s = refl(ua - ub, P)
    r1, _ = same_line(*line_img(S, s, ca, ua), cb, ub)
    r2, _ = same_line(*line_img(S, s, cc, uc), cd, ud)
    e1 = np.linalg.norm(S @ ua - ub); e2 = np.linalg.norm(S @ uc - ud)
    print(f"  σ: L{a+1}↔L{b+1}, L{c+1}↔L{d+1}: невязки прямых {r1:.1e}, {r2:.1e}; направлений {e1:.1e}, {e2:.1e}; d(L{a+1},L{b+1}) = {dist(ca, ua, cb, ub):.1e}")


def nesobstvennoe(L, perm):
    """Ищет несобственное движение τ: X -> S X + s, det S = −1, с S u_i = u_perm(i) и τ(L_i) = L_perm(i).
    S — задача Прокруста по направлениям (det S = −1 навязывается); s — наименьшие квадраты по условиям
    «образ точки c_i лежит на L_perm(i)». Возвращает невязки направлений и прямых."""
    U = np.array([x[1] for x in L]).T
    V = np.array([L[j][1] for j in perm]).T
    Uu, _, Wt = np.linalg.svd(V @ U.T)
    D = np.diag([1, 1, -np.linalg.det(Uu @ Wt)])  # det S = −1
    S = Uu @ D @ Wt
    if np.linalg.det(S) > 0:
        S = Uu @ np.diag([1, 1, -1]) @ Wt
    e_dir = np.abs(S @ U - V).max()
    rows, rhs = [], []
    for i, j in enumerate(perm):
        ci = L[i][0]; cj, uj = L[j][:2]
        P = np.eye(3) - np.outer(uj, uj)  # проекция поперёк L_j: P (S c_i + s − c_j) = 0
        rows.append(P); rhs.append(P @ (cj - S @ ci))
    s, *_ = np.linalg.lstsq(np.vstack(rows), np.concatenate(rhs), rcond=None)
    e_lin = max(np.linalg.norm(np.cross(S @ L[i][0] + s - L[j][0], L[j][1])) for i, j in enumerate(perm))
    nesobstvennoe.S, nesobstvennoe.s = S, s
    return e_dir, e_lin, np.linalg.det(S)


def osi(route, steps):
    """Оси ветвей для маршрута [((e, d), a0, a1), ...] с той же начальной позой, что в polnyj_obhod.py."""
    n0 = po.N(1e-9, 1, 1)
    w_ = n0 - po.e0
    Q = np.eye(4) - 2 * np.outer(w_, w_) / (w_ @ w_)
    R = np.eye(4); R[0, 0] = -1
    Q = R @ Q
    v = -po.e0 * (po.e0 @ (Q @ po.p_of(1e-9, 1, 1)))
    L = []
    for (e, d), a0, a1 in route:
        Qs, vs = Q.copy(), v.copy()
        Q, v = po.branch(Q, v, e, d, a0, a1, steps)
        Rel = Q @ Qs.T
        L.append(line_of(Rel, v - Rel @ vs))
    return L


if "--4d" in ARGS:
    # 29.11, после проверки субагентом: движение одной ветви НЕ сохраняет H (Rel e0 ≠ e0), блок 3×3 не
    # ортогонален, поэтому «оси Li» и «угол 103.545°» — артефакт проекции. Правильная проверка — в R⁴:
    # g_i — аффинные движения R⁴ (5×5), τ — найденное по проекциям S, s, поднятое с e0 ↦ ±e0.
    import itertools
    EPS = 1e-9
    def mot(R, t):
        A = np.eye(5); A[:4, :4] = R; A[:4, 4] = t; return A
    rest = [(-1, 1), (-1, -1), (1, -1)]
    for perm_ in itertools.permutations(rest):
        order = [(1, 1)] + list(perm_)
        route = [(br, EPS, np.pi - EPS) if k % 2 == 0 else (br, np.pi - EPS, EPS) for k, br in enumerate(order)]
        n0 = po.N(EPS, 1, 1); w_ = n0 - po.e0
        Q = np.eye(4) - 2 * np.outer(w_, w_) / (w_ @ w_); R = np.eye(4); R[0, 0] = -1; Q = R @ Q
        v = -po.e0 * (po.e0 @ (Q @ po.p_of(EPS, 1, 1)))
        G, L = [], []
        for (e, d), a0, a1 in route:
            Qs, vs = Q.copy(), v.copy()
            Q, v = po.branch(Q, v, e, d, a0, a1, STEPS)
            Rel = Q @ Qs.T; t = v - Rel @ vs
            G.append(mot(Rel, t)); L.append(line_of(Rel, t))
        M = G[3] @ G[2] @ G[1] @ G[0]
        ang4 = [round(float(np.degrees(np.abs(np.angle(np.linalg.eigvals(g[:4, :4]))).max())), 6) for g in G]
        print("порядок", order, "| He0 после обхода:", f"{np.abs(M[:4, :4] @ po.e0 - po.e0).max():.1e}",
              "| углы 4D-поворотов ветвей:", ang4)
        for k in range(4):
            perm = [(k - i) % 4 for i in range(4)]
            nesobstvennoe(L, perm)
            S, s3 = nesobstvennoe.S, nesobstvennoe.s
            best = None
            for sg in (1, -1):
                T = np.eye(5); T[:3, :3] = S; T[3, 3] = sg; T[:3, 4] = s3
                Ti = np.linalg.inv(T)
                r = max(np.abs(T @ G[i] @ Ti - np.linalg.inv(G[perm[i]])).max() for i in range(4))
                rM = np.abs(T @ M @ Ti - np.linalg.inv(M)).max()
                if best is None or r < best[1]:
                    best = (sg, r, rM)
            print(f"  τ по {[j + 1 for j in perm]}, e0 ↦ {best[0]:+d}e0: max|τg_iτ⁻¹ − g⁻¹| = {best[1]:.1e}; |τMτ⁻¹ − M⁻¹| = {best[2]:.1e}")
    sys.exit()

if "--vse" in ARGS:
    import itertools
    EPS = 1e-9
    rest = [(-1, 1), (-1, -1), (1, -1)]
    for perm in itertools.permutations(rest):
        order = [(1, 1)] + list(perm)
        route = [(br, EPS, np.pi - EPS) if k % 2 == 0 else (br, np.pi - EPS, EPS) for k, br in enumerate(order)]
        L = osi(route, STEPS)
        print("порядок", order, "углы", [round(x[2], 6) for x in L])
        for k in range(4):
            perm = [(k - i) % 4 for i in range(4)]
            e_dir, e_lin, det = nesobstvennoe(L, perm)
            print(f"  τ по перестановке {[j + 1 for j in perm]}: невязки направлений {e_dir:.1e}, прямых {e_lin:.1e}, det {det:+.0f}")
    sys.exit()

if __name__ == "__main__":
    EPS = 1e-9
    route = [((1, 1), EPS, np.pi - EPS), ((-1, 1), np.pi - EPS, EPS),
             ((-1, -1), EPS, np.pi - EPS), ((1, -1), np.pi - EPS, EPS)]
    n0 = po.N(EPS, 1, 1)
    w_ = n0 - po.e0
    Q = np.eye(4) - 2 * np.outer(w_, w_) / (w_ @ w_)
    R = np.eye(4); R[0, 0] = -1
    Q = R @ Q
    v = -po.e0 * (po.e0 @ (Q @ po.p_of(EPS, 1, 1)))
    L = []
    for (e, d), a0, a1 in route:
        Qs, vs = Q.copy(), v.copy()
        Q, v = po.branch(Q, v, e, d, a0, a1, STEPS)
        Rel = Q @ Qs.T
        t = v - Rel @ vs
        L.append(line_of(Rel, t))
    for i, (c, u, ang, p) in enumerate(L, 1):
        print(f"L{i}: угол {ang:.6f}°, шаг {p:+.1e}, точка {np.round(c, 6)}, направление {np.round(u, 6)}")
    for i in range(4):
        for j in range(i + 1, 4):
            ci, ui = L[i][:2]; cj, uj = L[j][:2]
            print(f"  d(L{i+1},L{j+1}) = {dist(ci, ui, cj, uj):.3e}, cos = {ui @ uj:+.6f}")
    # Кандидаты: (a) Π ⊃ L1, Π ⊥ L3; (b) Π ⊃ L3, Π ⊥ L1; (c), (d) — то же для пары L2, L4 (меняют L1 ↔ L3)
    cands = [("Π ⊃ L1, нормаль u3", 0, 2, (1, 3)), ("Π ⊃ L3, нормаль u1", 2, 0, (1, 3)),
             ("Π ⊃ L2, нормаль u4", 1, 3, (0, 2)), ("Π ⊃ L4, нормаль u2", 3, 1, (0, 2))]
    for name, a, b, (x, y) in cands:
        ca, ua = L[a][:2]; cb, ub = L[b][:2]
        S, s = refl(ub, ca)
        r_a, sg_a = same_line(*line_img(S, s, ca, ua), ca, ua)
        r_b, sg_b = same_line(*line_img(S, s, cb, ub), cb, ub)
        cx, ux = L[x][:2]; cy, uy = L[y][:2]
        r_xy, sg_xy = same_line(*line_img(S, s, cx, ux), cy, uy)
        print(f"{name}: L{a+1}→себя {r_a:.1e} (напр. {sg_a:+.0f}), L{b+1}→себя {r_b:.1e} (напр. {sg_b:+.0f}), "
              f"L{x+1}→L{y+1} {r_xy:.1e} (напр. {sg_xy:+.0f}); u{a+1}·u{b+1} = {ua @ ub:+.2e}")
    obrashchenie(L)
