"""Результирующее перемещение K3 за полный обход четырёх ветвей (рис. fig:route статьи).

Статья (§4, после рисунка): «результирующее перемещение за полный обход остаются отдельными задачами».
Уравнение Q' = QΩ, Ω = N N'ᵀ − N' Nᵀ, линейно по N', поэтому не зависит от параметризации пути
нормалей: каждую ветвь интегрирую прямо по φ (0→π или π→0). v' = −Q'p.
Порядок: ветвь 1 (ε,δ)=(+,+), φ 0→π (R+→L++→R−); 2: (−,+), π→0 (R−→L−+→R+);
3: (−,−), 0→π (R+→L−−→R−); 4: (+,−), π→0 (R−→L+−→R+).
Печатает: поворот Q(конец)·Q(начало)ᵀ (в гиперплоскости H, т.е. в e0^⊥) и смещение v.
Запуск: python3 -I polnyj_obhod.py [шагов_на_ветвь] [обходов]
"""
import sys
import numpy as np

STEPS = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
LOOPS = int(sys.argv[2]) if len(sys.argv) > 2 else 1
H = 1e-6
e0 = np.array([0, 0, 0, 1.0])


def nphi(ph, e, d):
    a = 1 - 1.5 * np.sin(ph) ** 2
    b = np.sqrt(3) * np.cos(ph)
    rho = np.sqrt(1.5 * (1 + a)) * np.sin(ph)
    return np.array([a, b, e * rho, d * rho]), a


def N(ph, e, d):
    n, _ = nphi(ph, e, d)
    return n / np.linalg.norm(n)


def p_of(ph, e, d):
    n, a = nphi(ph, e, d)
    return np.array([-0.5 + a / (1 + a), n[1] / (1 + a), 0, 0])


def Om(ph, e, d):
    n = N(ph, e, d)
    dn = (N(ph + H, e, d) - N(ph - H, e, d)) / (2 * H)
    return np.outer(n, dn) - np.outer(dn, n)


def branch(Q, v, e, d, a0, a1, steps):
    phs = np.linspace(a0, a1, steps + 1)
    for k in range(steps):
        s, t = phs[k], phs[k + 1]
        h = t - s

        def f(ph, Q_):
            dQ = Q_ @ Om(ph, e, d)
            return dQ, -dQ @ p_of(ph, e, d)
        k1 = f(s, Q)
        k2 = f(s + h / 2, Q + h / 2 * k1[0])
        k3 = f(s + h / 2, Q + h / 2 * k2[0])
        k4 = f(t, Q + h * k3[0])
        Q = Q + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        v = v + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    return Q, v


def rot_info(R):
    """R — поворот в R^4, оставляющий e0; его ограничение на e0^⊥ (координаты x,y,z) — поворот в R^3."""
    R3 = R[:3, :3]
    ang = np.degrees(np.arccos(np.clip((np.trace(R3) - 1) / 2, -1, 1)))
    w, V = np.linalg.eig(R3)
    axis = np.real(V[:, np.argmin(np.abs(w - 1))])
    return ang, axis / np.linalg.norm(axis)


if __name__ == "__main__":
    EPS = 1e-9
    route = [((1, 1), EPS, np.pi - EPS), ((-1, 1), np.pi - EPS, EPS),
             ((-1, -1), EPS, np.pi - EPS), ((1, -1), np.pi - EPS, EPS)]
    # начальная поза: Q N(0) = e0
    n0 = N(EPS, 1, 1)
    w_ = n0 - e0
    Q = np.eye(4) - 2 * np.outer(w_, w_) / (w_ @ w_)
    R = np.eye(4); R[0, 0] = -1
    Q = R @ Q
    assert np.allclose(Q @ n0, e0) and np.linalg.det(Q) > 0
    v = -e0 * (e0 @ (Q @ p_of(EPS, 1, 1)))
    Q0, v0 = Q.copy(), v.copy()
    for loop in range(LOOPS):
        for (e, d), a0, a1 in route:
            Q, v = branch(Q, v, e, d, a0, a1, STEPS)
            # контроль: нормаль в конце ветви снова переходит в e0, точка контакта на H
            assert np.allclose(Q @ N(a1, e, d), e0, atol=1e-7)
        # перемещение мира: X -> Rel X + t (Rel = Q Q0ᵀ, t = v − Rel v0); от выбора начальной позы
        # не зависят угол, шаг винта t·ось и расстояние центра тела (начало координат тела, в мире v0) от оси
        Rel = Q @ Q0.T
        t = v - Rel @ v0
        ang, axis = rot_info(Rel)
        pitch = t[:3] @ axis
        c, *_ = np.linalg.lstsq(np.eye(3) - Rel[:3, :3], t[:3] - pitch * axis, rcond=None)
        dv = v0[:3] - c
        dv -= axis * (axis @ dv)
        print(f"обход {loop + 1}: |Rel e0 − e0| = {np.abs(Rel @ e0 - e0).max():.1e}, t·e0 = {t @ e0:+.1e}; "
              f"поворот в H на {ang:.6f}°; шаг винта {pitch:+.1e}; центр тела от оси {np.linalg.norm(dv):.6f}")
