"""Exact overstatement evasion and certified bounds for the canonical week."""
import numpy as np
from scipy.optimize import brentq, minimize
from scipy.stats import chi2, ncx2

from canonical import ALPHA, CAP, K, MU, N, Q, SEED, covariance, export, radius, week


def calculate_exact(seed=SEED):
    """Return monetary gains, feasible witnesses, and an analytic upper bound.

    The aligned problem is globally solved by separable KKT conditions.
    The ellipsoid problems use a convex hypograph relaxation. Restricting
    negative-gain coordinates gives feasible lower bounds on the original
    problem; dropping their losses gives an upper relaxation. The sum of
    all individually attainable positive gains is a rigorous upper bound.
    """
    t, q, _, s, m, c, _ = week(seed)
    cov = covariance(N)
    precision = np.linalg.solve(cov, np.eye(N))
    upper = CAP - q
    d = q + s
    base = export(q, q, s)
    active = c > 0
    a = np.maximum(m, 0) * K * s
    saturation = np.maximum(m, 0) * (q - base)
    # On the active support q < K in this benchmark. If q >= K, the
    # saturation limit is never reached at a finite report with s > 0.
    cap = np.zeros(N)
    cap[active] = upper[active]
    finite = active & (q < K)
    cap[finite] = np.minimum(cap[finite], q[finite] * s[finite] / (K - q[finite]) - q[finite])
    cap = np.maximum(cap, 0)

    def gain(u):
        return float(m @ (export(q + u, q, s) - base))

    def aligned(weights, sd):
        budget = MU * np.sqrt(weights @ covariance(N, sd) @ weights)
        paid = active & (weights > 0)

        def response(lam):
            u = cap.copy()
            u[paid] = np.clip(np.sqrt(a[paid] / (lam * weights[paid])) - d[paid], 0, cap[paid])
            return u

        if weights @ cap <= budget:
            u, lam = cap.copy(), 0.0
        else:
            lam = brentq(lambda z: weights @ response(z) - budget, 1e-15,
                         1 + max(c[paid] / weights[paid]), xtol=1e-14)
            u = response(lam)
        # Dual value from the separable maximizer of gain - lambda * score.
        dual = gain(u) + lam * (budget - weights @ u)
        u *= min(1.0, budget / (weights @ u)) if weights @ u > 0 else 1.0
        value = gain(u)
        assert value <= dual + 1e-8 and abs(dual - value) < 1e-6
        return dict(value=value, dual_upper=float(dual), score=float(weights @ u),
                    budget=float(budget), multiplier=float(lam), deviation=u.tolist())

    def ellipsoid(r, allow, relaxed):
        indices = np.flatnonzero(allow)
        n = len(indices)
        ai = np.flatnonzero(active)
        pos = np.searchsorted(indices, ai)
        k = len(ai)
        # Scale deviations by 5 MW and gains by 100 monetary units.
        p = 25 * precision[np.ix_(indices, indices)]
        ub = upper[indices] / 5
        da, aa = d[ai], a[ai]
        sa = saturation[ai] / 100

        def raw(x):
            z = 5 * x[pos]
            return aa * z / (da * (da + z)) / 100

        def constraints(x):
            return np.r_[r*r - x[:n] @ p @ x[:n], raw(x) - x[n:]]

        def jac(x):
            j = np.zeros((k+1, n+k))
            j[0, :n] = -2 * p @ x[:n]
            j[1 + np.arange(k), pos] = 5 * aa / (da + 5*x[pos])**2 / 100
            j[1:, n:] = -np.eye(k)
            return j

        x = np.zeros(n+k)
        x[:n] = np.minimum(0.5, ub)
        x[:n] *= min(1.0, 0.8*r / np.sqrt(x[:n] @ p @ x[:n]))
        x[n:] = 0.9 * np.minimum(raw(x), sa)
        result = minimize(lambda z: -sum(z[n:]), x,
                          jac=lambda z: np.r_[np.zeros(n), -np.ones(k)],
                          bounds=list(zip(np.zeros(n+k), np.r_[ub, sa])),
                          constraints=[dict(type='ineq', fun=constraints, jac=jac)],
                          method='SLSQP', options={'ftol': 1e-11, 'maxiter': 500})
        if not result.success:
            raise RuntimeError(result.message)
        u = np.zeros(N)
        u[indices] = 5 * np.clip(result.x[:n], 0, ub)
        # Round toward the feasible interior before evaluating the original payoff.
        u *= min(1.0, (1-1e-12)*r / np.sqrt(u @ precision @ u))
        norm = float(np.sqrt(u @ precision @ u))
        assert np.all(u >= 0) and np.all(u <= upper + 1e-10) and norm <= r
        value = gain(u)
        optimistic = float(np.maximum(m, 0) @ (export(q+u, q, s)-base))
        if not relaxed:
            assert abs(value - optimistic) < 1e-8
        return dict(actual_gain=value, relaxed_gain=optimistic, norm=norm, radius=float(r),
                    iterations=int(result.nit), deviation=u.tolist(),
                    omnibus_alarm=float(ncx2.sf(chi2.isf(ALPHA, N), N, norm**2)))

    # A zero-payoff hour may still help satisfy the correlated ellipsoid.
    # Remove only hours where overstatement can actually lose money.
    allow = ~((m < 0) & (q + s > K))
    common = ellipsoid(MU, allow, False)
    omnibus = ellipsoid(radius(N), allow, False)
    optimistic = ellipsoid(radius(N), np.ones(N, dtype=bool), True)
    # This upper bound needs no solver or dual certificate. When the relaxed
    # witness attains it, the relaxation is also globally solved.
    upper_bound = float(np.maximum(m, 0) @ (export(np.full(N, CAP), q, s)-base))
    assert optimistic['relaxed_gain'] <= upper_bound + 1e-8
    env = c * (1.15 + .45 * (1 + np.sin(2*np.pi*t/N))/2)
    missed = c.copy()
    missed[np.argmax(c*upper)] = 0
    screens = {str(sd): {name: aligned(w, sd) for name, w in
                         [('aligned', c), ('envelope', env), ('missed', missed)]}
               for sd in (5.0, .001)}
    nominal = screens['5.0']['aligned']
    return dict(seed=seed, alpha=ALPHA, tolerated_detection_probability=Q,
                aligned=nominal, common_blind_lower=common, omnibus_lower=omnibus,
                omnibus_relaxation=optimistic, omnibus_upper=upper_bound,
                ratio_lower=omnibus['actual_gain']/nominal['dual_upper'],
                ratio_upper=upper_bound/nominal['value'], screens=screens)
