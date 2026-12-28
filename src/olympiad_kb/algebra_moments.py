"""Compare two moment bounds with exact real and integer extrema.

The data are n, S = sum(x), Q = sum(x**2) and t = shift.  The targets
are sum(1/(t+x)) and the number of zeros.  Exact values use rational strings
and, for real extrema, at most one square root. Integer witnesses map
values to multiplicities, so large runs of zeros take constant space.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import isqrt


MAX_DP_TOTAL = 80


def _min_squares(n, s):
    """Balancing two entries differing by at least two reduces Q."""
    k, r = divmod(s, n)
    return (n - r)*k*k + r*(k+1)**2


def _bound(n, t, counts):
    """A formal histogram can have fractional counts, even on the integer grid."""
    positive = {x: m for x, m in counts.items() if m}
    zeros = n - sum(positive.values())
    value = Fraction(zeros, t) + sum(m / (t+x) for x, m in positive.items())
    candidate = {0: zeros, **positive} if zeros else positive
    return {
        "reciprocal_upper": str(value),
        "zeros_upper": str(zeros),
        "attainable": all(m.denominator == 1 for m in candidate.values()),
        "candidate_counts": {str(x): str(m) for x, m in candidate.items()},
    }


def _histogram(n, parts):
    hist = Counter(parts)
    if len(parts) < n:
        hist[0] = n-len(parts)
    return {str(x): m for x, m in sorted(hist.items())}


def _solve(n, total, squares, shift):
    """Enumerate positive parts in descending order, allowing unused slots.

    Minimize sum(x/(t+x)) and the number of positive parts independently.
    A partition with the least penalty need not have the fewest parts.
    """
    penalty = [Fraction(j, shift+j) for j in range(isqrt(squares)+1)]

    @lru_cache(maxsize=None)
    def solve(slots, s, q, cap):
        if not s:
            return (Fraction(0), (), ()) if q == 0 else None
        if not slots or q > cap*s or q < _min_squares(slots, s):
            return None
        if q == s:  # x**2 == x at every integer entry
            ones = (1,)*s
            return penalty[1]*s, ones, ones
        # The largest part j satisfies q <= j*s and j*(j-1) <= q-s.
        lo = (q+s-1)//s
        hi = min(cap, s, (1+isqrt(1+4*(q-s)))//2)
        best, optimal, shortest = None, (), ()
        for j in range(lo, hi+1):
            tail = solve(min(slots-1, s-j), s-j, q-j*j, j)
            if tail is None:
                continue
            cost, opt, few = tail
            cost += penalty[j]
            if best is None or cost < best:
                best, optimal = cost, (j,)+opt
            if not shortest or len(few)+1 < len(shortest):
                shortest = (j,)+few
        return None if best is None else (best, optimal, shortest)

    answer = solve(min(n, total), total, squares, isqrt(squares))
    solve.cache_clear()
    if answer is None:
        return {"status": "infeasible", "reason": "逐一检查所有可能的整数拆分后无解。"}
    cost, optimal, shortest = answer
    return {
        "status": "optimal", "method": "partition_dp",
        "reciprocal_max": str((n-cost)/shift),
        "reciprocal_witness": _histogram(n, optimal),
        "zeros_max": n-len(shortest),
        "zeros_witness": _histogram(n, shortest),
    }


def _real_exact(n, s, q, t):
    """Use the three-coordinate perturbation in §3.1 of the derivation guide."""
    if not s:
        return dict(status="optimal", reciprocal_max=str(Fraction(n,t)), zeros_max=n,
                    witness={"0": n})
    m = (s*s+q-1)//q
    if m == 1:
        return dict(status="optimal", reciprocal_max=str(Fraction(n-1,t)+Fraction(1,t+s)),
                    zeros_max=n-1, witness=_histogram(n, [s]))

    # d = sqrt(D). The two positive entries are (s+d)/m and (s-(m-1)d)/m.
    D = Fraction(m*q-s*s,m-1)
    v = m*t+s
    # m² (v-(m-2)d) / (v²-(m-1)D-(m-2)vd).  Rationalize the denominator.
    a, b = v*v-(m-1)*D, (m-2)*v
    den = a*a-b*b*D
    c = Fraction(n-m,t) + m*m*(v*a-(m-2)*b*D)/den
    h = m*m*(v*b-(m-2)*a)/den
    root = Fraction(isqrt(D.numerator),isqrt(D.denominator))
    if root*root == D:
        c, h = c+h*root, Fraction(0)
    d = str(root) if root*root == D else f"sqrt({D})"
    maximum = str(c) if not h else f"{c} + ({h})*{d}"
    return dict(status="optimal", zeros_max=n-m, reciprocal_max=maximum,
                witness={"zero_count": n-m, "positive_count": m, "d": d,
                         "large": f"({s}+d)/{m}", "large_count": m-1,
                         "small": f"({s}-{m-1}*d)/{m}", "small_count": 1},
                form={"constant": str(c), "coefficient": str(h), "radicand": str(D)})


def moments(n: int, total: int, squares: int, shift: int = 1) -> dict:
    """Return relaxed bounds, their equality tests, and exact extrema.

    For S > 0, assign probability x/S to each positive x.  Its mean is
    Q/S.  For f(x)=1/(t+x) and f(x)=1/x, convexity bounds E[f] below
    by f(Q/S) on the positive reals, or by the chord between adjacent
    positive integers on the integer grid.  Both f are strictly convex,
    so equality fixes every multiplicity.  A fractional equality pattern
    does not decide feasibility or the exact optimum at a fixed n.
    """
    if any(type(v) is not int for v in (n, total, squares, shift)):
        raise ValueError("n、总和、平方和与平移量都须为整数。")
    if n < 1 or total < 0 or squares < 0 or shift < 1:
        raise ValueError("n、平移量须为正，总和与平方和须非负。")

    result = {
        "n": n, "total": total, "squares": squares, "shift": shift,
        "dp_total_limit": MAX_DP_TOTAL,
        "notice": ("两个 bound 字段列出上界及达到上界所需的重数。实数极值见 real_exact。attainable 仅判断这些重数能否实际取到。"
                   "整数域的最大值和见证见 integer_exact。见证按取值与出现次数列出。"),
    }
    if n*squares < total**2 or squares > total**2:
        reason = "非负实数须满足 S²≤nQ 且 Q≤S²。"
        result["real_exact"] = {"status": "infeasible", "reason": reason}
        result["real_bound"] = {"status": "infeasible", "reason": reason}
        result["integer_bound"] = {"status": "infeasible", "reason": reason}
        result["integer_exact"] = {"status": "infeasible", "reason": reason}
        return result

    result["real_exact"] = _real_exact(n, total, squares, shift)
    if total == 0:
        # The real feasibility test has already forced Q=0.
        result["real_bound"] = {"status": "all_zero", **_bound(n, shift, {})}
        grid = {"status": "all_zero", **_bound(n, shift, {})}
    else:
        r = Fraction(squares, total)
        result["real_bound"] = {
            "status": "bound", "mean": str(r),
            **_bound(n, shift, {r: total/r}),
        }
        q_min = _min_squares(n, total)
        if squares < q_min:
            reason = f"整数均分总和后平方和最小为 {q_min}，超过给定平方和。"
            result["integer_bound"] = {"status": "infeasible", "reason": reason}
            result["integer_exact"] = {"status": "infeasible", "reason": reason}
            return result
        k = squares//total  # at least 1 since q_min >= total
        theta = r-k
        grid = {
            "status": "bound", "mean": str(r), "k": k, "theta": str(theta),
            **_bound(n, shift, {k: total*(1-theta)/k, k+1: total*theta/(k+1)}),
        }
    result["integer_bound"] = grid
    if grid["attainable"]:
        hist = {x: int(m) for x, m in grid["candidate_counts"].items()}
        exact = {
            "status": "optimal", "method": "equality",
            "reciprocal_max": grid["reciprocal_upper"],
            "reciprocal_witness": hist, "zeros_max": hist.get("0", 0),
            "zeros_witness": hist.copy(),
        }
    elif (total-squares) % 2:
        exact = {"status": "infeasible", "reason": "整数 x² 与 x 同奇偶，故 S 与 Q 必须同奇偶。"}
    elif total > MAX_DP_TOTAL:
        exact = {"status": "not_computed",
                 "reason": f"S 超过精确拆分上限 {MAX_DP_TOTAL}，未判定整数可行性或极值。"}
    else:
        exact = _solve(n, total, squares, shift)
    result["integer_exact"] = exact
    return result
