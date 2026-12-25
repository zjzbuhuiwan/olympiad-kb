"""Exact-arithmetic checks for identities used by the v2.12 method dossiers."""
import unittest
from fractions import Fraction as F


class V212MathTests(unittest.TestCase):
    def test_tangent_remainders(self):
        for t in (F(1, 3), F(1, 2), F(2, 3), F(9, 10), F(1, 10)):
            lhs = (3 * t - 1) / (1 - t * t) - F(27, 8) * (t - F(1, 3))
            rhs = (3 * t - 1) ** 2 * (3 * t + 1) / (8 * (1 - t * t))
            self.assertEqual(lhs, rhs)
        for m, t in ((F(1, 3), F(1, 2)), (F(1, 5), F(1, 2)), (F(1, 4), F(3, 5)), (F(1, 3), F(2, 5))):
            lhs = t / (2 - t) - m / (2 - m) - 2 * (t - m) / (2 - m) ** 2
            rhs = 2 * (t - m) ** 2 / ((2 - t) * (2 - m) ** 2)
            self.assertEqual(lhs, rhs)

    def test_weighted_cauchy_identity(self):
        for w, x in (([2, 3, 5], [1, 4, -2]), ([1, 1, 1], [1, 2, 3]), ([3, 7, 11], [-5, 2, 8])):
            lhs = sum(w) * sum(F(xi * xi, wi) for xi, wi in zip(x, w)) - sum(x) ** 2
            rhs = sum(F((x[i] * w[j] - x[j] * w[i]) ** 2, w[i] * w[j])
                      for i in range(3) for j in range(i + 1, 3))
            self.assertEqual(lhs, rhs)

    def test_schur_identity_and_sign(self):
        for a, b, c in ((3, 2, 1), (5, 1, 0), (4, 4, 2), (4, 3, 0), (2, 1, -1)):
            lhs = a * (a - b) * (a - c) + b * (b - c) * (b - a) + c * (c - a) * (c - b)
            rhs = (a - b) ** 2 * (a + b - c) + c * (a - c) * (b - c)
            self.assertEqual(lhs, rhs)
        # a nonnegative-domain proof fails for signed variables.
        a, b, c = 2, 1, -1
        self.assertLess(a * (a - b) * (a - c) + b * (b - c) * (b - a) + c * (c - a) * (c - b), 0)

    def test_cyclic_critical_dimension(self):
        for n, x in ((2, (1, 2)), (3, (2, 1, 3)), (4, (1, 2, 3, 4))):
            lhs = sum(x) ** 2 - n * sum(x[i] * x[(i + 1) % n] for i in range(n))
            if n == 2:
                rhs = (x[0] - x[1]) ** 2
            elif n == 3:
                rhs = F(1, 2) * sum((x[i] - x[(i + 1) % n]) ** 2 for i in range(n))
            else:
                rhs = (x[0] + x[2] - x[1] - x[3]) ** 2
            self.assertEqual(lhs, rhs)
        # n>4: x1=x2=1, rest eps: LHS->4, n*sum x_i x_{i+1}->n>4.
        for n in (5, 6, 9):
            x = [F(1), F(1)] + [F(1, 1000)] * (n - 2)
            lhs = sum(x) ** 2 - n * sum(x[i] * x[(i + 1) % n] for i in range(n))
            self.assertLess(lhs, 0)

    def test_bounded_cycle_max_cut(self):
        for n in (3, 4, 5, 6, 7):
            for x in ([0, 1] * n, list(range(n)), [0, 2, 1, 2, 0, 1, 2][:n]):
                x = x[:n]
                lhs = sum(v * v for v in x) - sum(x[i] * x[(i + 1) % n] for i in range(n))
                rhs = F(1, 2) * sum((x[i] - x[(i + 1) % n]) ** 2 for i in range(n))
                self.assertEqual(lhs, rhs)
                self.assertLessEqual(lhs, (n // 2) * (max(x) - min(x)) ** 2)

    def test_best_constant_extremal_sequence(self):
        for t in (F(1, 10), F(1, 100), F(1, 1000)):
            s = (1 + t) / (1 + 2 * t) + (1 + t) / (1 + 2 * t) + (1 + t * t) / (2 + t * t)
            self.assertLess(s, F(5, 2))
        for t in (F(1, 100), F(1, 1000)):
            s = (1 + t) / (1 + 2 * t) + (1 + t) / (1 + 2 * t) + (1 + t * t) / (2 + t * t)
            self.assertLess(F(5, 2) - s, F(1, 10))
        self.assertEqual(F(5, 2), sum((1, 1, F(1, 2))))


if __name__ == "__main__":
    unittest.main()
