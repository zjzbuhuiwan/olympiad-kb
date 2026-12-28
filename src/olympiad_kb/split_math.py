"""Exact replay of specified numerical routes. Counts are descriptive, not scores."""
from collections import Counter
from fractions import Fraction
from math import isqrt


class Trace:
    def __init__(self):
        self.ops = Counter()
        self.width = 0

    def run(self, op, a, b):
        self.ops[op] += 1
        if op == '+':
            y = a + b
        elif op == '-':
            y = a - b
        elif op == '*':
            y = a * b
        elif op == '/':
            y = Fraction(a, b)
        elif op == '//':
            y = a // b
        elif op == '%':
            y = a % b
        elif op == 'sqrt':
            y = isqrt(a)
            if y*y != a:
                raise ValueError('非完全平方')
        else:
            raise ValueError(op)
        self.width = max(self.width, len(str(abs(y.numerator))), len(str(y.denominator)))
        return y

    def finish(self, v):
        return dict(answer=str(v), steps=sum(self.ops.values()), ops=dict(self.ops), digits=self.width)


def evaluate(number, alternate=False):
    t = Trace()
    add = lambda x, y: t.run('+', x, y)
    sub = lambda x, y: t.run('-', x, y)
    mul = lambda x, y: t.run('*', x, y)
    div = lambda x, y: t.run('/', x, y)
    floor = lambda x, y: t.run('//', x, y)
    mod = lambda x, y: t.run('%', x, y)

    def product(xs):
        a, *tail = xs
        for b in tail:
            a = mul(a, b)
        return a

    def total(xs):
        a, *tail = xs
        for b in tail:
            a = add(a, b)
        return a

    def power(x, k):
        if k == 0:
            return 1
        if k == 1:
            return x
        y = power(x, k//2)
        y = mul(y, y)
        return mul(y, x) if k % 2 else y

    def choose(n, k):
        k = min(k, n-k)
        if not k:
            return 1
        return div(product(range(n-k+1, n+1)), product(range(1, k+1)))

    if number == 1:
        if alternate:
            a = product(range(7, 12))
        else:
            a = div(product(sub(36, mul(i, i)) for i in range(1, 6)), product(range(1, 6)))
        v = div(add(1, div(a, product(range(37, 42)))), 36)
    elif number == 2:
        h, w = mul(26, 26), mul(18, 19)
        v = sub(add(mul(h, choose(38, 3)), mul(w, choose(53, 3))), mul(h, w))
    elif number == 3:
        v = product([div(2016, 72), add(6, 1), add(4, 1)])
    elif number == 4:
        area = t.run('sqrt', product([27, 14, 7, 6]), None)
        v = div(product([2, power(div(area, 27), 2), 27, area]), product([13, 20, 21]))
    elif number == 5:
        s = [3, 3, 17]
        for _ in range(3, 11):
            s.append(sub(add(mul(3, s[-1]), mul(4, s[-2])), mul(7, s[-3])))
        v = s[-1]
    elif number == 6:
        v = div(add(power(2, 23), power(2, 12)), 2)
    elif number == 7:
        x, ds = 2026, []
        while x:
            ds.append(add(mod(x, 3), 1))
            x = floor(x, 3)
        v = product(ds)
    elif number == 8:
        p = mul(17, 25)
        u = div(mul(power(26, 2), p), power(42, 2))
        v = div(mul(u, u), sub(p, u))
    elif number == 9:
        z = power(3, 3)
        f = sub(add(sub(power(3, 5), mul(5, z)), mul(4, 3)), 1)
        g = add(sub(mul(5, power(3, 4)), mul(15, power(3, 2))), 4)
        h = sub(mul(20, z), mul(30, 3))
        v = sub(power(div(g, f), 2), div(h, f))
    elif number == 10:
        v = sub(sub(power(3, 9), 3), mul(4, sub(power(2, 9), 2)))
    elif number == 11:
        v = add(div(42, 2), mul(div(div(40, 2), 2), 42))
    elif number == 12:
        if alternate:
            # Routh's formula with integer sides of the ratios.
            pairs = [(2, 3), (3, 5), (4, 7)]
            num = sub(product([2, 3, 4]), product([3, 5, 7]))
            den = product(total([mul(a, c), mul(a, d), mul(b, d)])
                          for (a, b), (c, d) in zip(pairs, pairs[1:]+pairs[:1]))
            v = div(mul(840, mul(num, num)), den)
        else:
            def det(a, b, c, d):
                return sub(mul(a, d), mul(b, c))

            def cross(l, m):
                a, b, c = l
                d, e, f = m
                z = det(a, b, d, e)
                return div(det(c, b, f, e), z), div(det(a, c, d, f), z)

            l, m, n = (-2, 3, 0), (5, 8, 5), (11, 4, 4)
            x, y = cross(l, m)
            a, b = cross(l, n)
            c, d = cross(m, n)
            v = mul(840, abs(det(sub(a, x), sub(b, y), sub(c, x), sub(d, y))))
    elif number == 13:
        if alternate:
            terms = [mul(choose(9, i), power(i+2, 11)) for i in range(10)]
            v = sub(total(terms[1::2]), total(terms[::2]))
        else:
            v = mul(product(range(1, 10)), total([choose(11, 3), mul(3, choose(11, 4)),
                    product([2, choose(11, 2), choose(10, 9)]), mul(2, choose(11, 9))]))
    elif number == 14:
        a = mul(11, 45)
        v = div(mul(a, a), add(a, product([11, 10, 9])))
    elif number == 15:
        def val(p, n):
            terms = []
            while n >= p:
                n = floor(n, p)
                terms.append(n)
            return total(terms)
        a, b = [sub(val(p, 2026), total(val(p, x) for x in (714, 628, 684))) for p in (2, 3)]
        v = min(floor(a, 2), b)
    elif number == 16:
        v = sub(1, div(mul(2, 4), div(65, 8)))
    else:
        raise ValueError(number)
    return t.finish(v)


def traces():
    out = {}
    for i in range(1, 17):
        item = dict(reference=evaluate(i))
        if i in (1, 12, 13):
            item['alternative'] = evaluate(i, True)
        out[f'F{i:02}'] = item
    return out
