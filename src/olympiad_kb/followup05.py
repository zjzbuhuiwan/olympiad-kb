"""Computable invariants in docs/deep-research-followup-05.md (prime input assumed)."""
from math import gcd


def cyclic_dimension(n, m, h, b, c, ell):
    """Dimension over any field of characteristic ell. O(n) field operations."""
    if n < 2 or m < 1 or gcd(m, n) != 1 or gcd(h, n) != 1 or ell < 2:
        raise ValueError("invalid length, step, multiplier or characteristic")
    index = [-1] * n
    lengths = []
    for start in range(n):
        if index[start] >= 0:
            continue
        x = start
        lengths.append(0)
        while index[x] < 0:
            index[x] = len(lengths) - 1
            lengths[-1] += 1
            x = (m*x + b) % n
    d, e = divmod(m, n)
    extra = {(j*h) % n for j in range(e)}
    eta = [0] * len(lengths)
    suffix = 0
    for j in reversed(range(n)):
        x = j*m*h % n
        i = index[x]
        eta[i] = (eta[i] + suffix) % ell
        suffix = (suffix + (x == b % n) - d - c - (x in extra)) % ell
    first = [k % ell for k in lengths] + [0]
    second = eta + [(1 - m - c*n) % ell]
    pivot = next((i for i, v in enumerate(first) if v), None)
    if pivot is None:
        rank = int(any(second))
    else:
        rank = 1 + any((first[pivot]*v - second[pivot]*u) % ell
                       for u, v in zip(first, second))
    return len(first) - rank


def legendre_invariants(r, parity, p, power):
    """Return all central valuations, rank mod p and log_p(kernel size mod p^power)."""
    if r < 1 or parity not in (0, 1) or p < 3 or p % 2 == 0 or power < 1:
        raise ValueError("expected r>=1, parity 0/1, odd prime and positive power")
    vals = []
    for k in range(parity, 2*r, 2):
        d, v = p, 0
        while d <= 2*k:
            v += (2*k)//d - 2*(k//d)
            d *= p
        vals.append(v)
    return vals, vals.count(0), sum(min(v, power) for v in vals)
