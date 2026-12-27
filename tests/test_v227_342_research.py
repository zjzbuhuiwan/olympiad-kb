import itertools
import json
import math
import pathlib
import random
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

def loadj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))

def dcoef(n, k):
    from math import comb
    left = comb(n, k) if 0 <= k <= n else 0
    right = comb(n, k - 1) if 0 <= k - 1 <= n else 0
    return left - right

def gf_rank(matrix, p):
    a = [[x % p for x in row] for row in matrix]
    m = len(a)
    n = len(a[0]) if m else 0
    rank = 0
    for col in range(n):
        pivot = next((i for i in range(rank, m) if a[i][col] % p), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        inv = pow(a[rank][col], -1, p)
        a[rank] = [(x * inv) % p for x in a[rank]]
        for i in range(m):
            if i != rank and a[i][col]:
                q = a[i][col]
                a[i] = [(a[i][j] - q * a[rank][j]) % p for j in range(n)]
        rank += 1
    return rank

def ord2(p):
    x = 1
    for d in range(1, p):
        x = (2 * x) % p
        if x == 1:
            return d
    raise AssertionError("2 must be a unit for odd p")

def weighted_cycle_formula(n, alpha, beta):
    a = alpha / 2 + beta
    c = beta - alpha / 2
    if c <= 0:
        return alpha * n if n % 2 == 0 else alpha * (n - 1) + 2 * beta
    if n % 4 == 0:
        mu = 0
    elif n % 4 == 1:
        mu = min(a, 3 * c)
    elif n % 4 == 2:
        mu = 2 * min(a, c)
    else:
        mu = min(3 * a, c)
    return n * a - mu

class V227ResearchTests(unittest.TestCase):
    def test_discovery_corpus_is_consistent(self):
        result = subprocess.run(
            [sys.executable, "tools/research_lecture.py", "verify"],
            cwd=ROOT, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["counts"]["research_records"], 203)
        self.assertEqual(data["counts"]["operations"], 501)
        self.assertEqual(data["counts"]["tags"], 502)

    def test_v226_lecture25_proof_refs_are_resolvable(self):
        result = subprocess.run(
            [sys.executable, "tools/research_lecture.py", "verify"],
            cwd=ROOT, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        records = loadj("research/lecture-imports/discovery/cases.json")
        refs = {r["proof_ref"] for r in records}
        for cid in ["basic-ineq.209", "basic-ineq.210", "yipai-algebra.100"]:
            self.assertIn(cid, refs)
            self.assertNotIn(cid + ".proof.01", refs)

    def test_four_new_occurrences_have_ai_proofs_and_discoveries(self):
        cases = loadj("research/lecture-imports/lecture25/data/cases.json")
        cmap = {c["id"]: c for c in cases}
        discoveries = loadj("research/lecture-imports/discovery/cases.json")
        dmap = {d["occurrence_id"]: d for d in discoveries}
        for cid in [
            "algebra-four-202611.001",
            "algebra-four-202611.002",
            "algebra-four-202611.003",
            "algebra-four-202611.004",
        ]:
            self.assertEqual(cmap[cid]["status"], "reviewed_ai")
            self.assertTrue(cmap[cid]["proof"])
            self.assertIn(cid, dmap)
            self.assertFalse(dmap[cid]["independent_expert_review"])
            self.assertEqual(dmap[cid]["proof_ref"], cid)

    def test_finite_difference_extremum_and_constructive_attainment(self):
        for n in range(2, 31):
            ds = [dcoef(n, k) for k in range(n + 2)]
            D = max(abs(x) for x in ds)
            J = {k for k, x in enumerate(ds) if abs(x) == D}
            r = (n - math.sqrt(n + 2)) / 2
            k0 = math.floor(r) + 1
            self.assertEqual(ds[k0], D)
            if abs(r - round(r)) < 1e-10:
                rr = round(r)
                J_formula = {rr, rr + 1, n - rr, n + 1 - rr}
            else:
                J_formula = {k0, n + 1 - k0}
            self.assertEqual(J, J_formula)
            p = next(k for k, v in enumerate(ds) if v == D)
            q = n + 1 - p
            roots = [j for j in range(n + 2) if j not in (p, q)]
            values = []
            for k in range(n + 2):
                value = 1
                for root in roots:
                    value *= k - root
                values.append(value)
            self.assertEqual(sum(abs(v) for v in values) * D, 2 * math.factorial(n))

    def test_weighted_cycle_formula_by_exhaustive_binary_search(self):
        weights = [(1, 1), (1, 2), (2, 1), (3, 1), (1, 3), (2, 3), (3, 2), (4, 1)]
        for n in range(5, 10):
            all_bits = list(itertools.product((0, 1), repeat=n))
            for alpha, beta in weights:
                actual = max(
                    alpha * sum(bits[i] != bits[(i + 1) % n] for i in range(n))
                    + beta * sum(bits[i] != bits[(i + 2) % n] for i in range(n))
                    for bits in all_bits
                )
                self.assertAlmostEqual(actual, weighted_cycle_formula(n, alpha, beta))

    def test_finite_field_nullity_for_original_and_nonzero_shifts(self):
        for p in [3, 5, 7, 11, 13, 17]:
            d = ord2(p)
            for h in range(1, p):
                matrix = []
                for x in range(p):
                    row = [0] * p
                    row[(2 * x) % p] += 1
                    row[x] -= 1
                    row[(x + h) % p] -= 1
                    matrix.append(row)
                nullity = p - gf_rank(matrix, p)
                self.assertEqual(nullity, (p - 1) // d)

    def test_two_moment_extremal_configuration_satisfies_constraints(self):
        for n in range(4, 13):
            A = math.sqrt((n - 1) / n)
            B = -1 / math.sqrt(n * (n - 1))
            self.assertAlmostEqual(A + (n - 1) * B, 0.0, places=12)
            self.assertAlmostEqual(A * A + (n - 1) * B * B, 1.0, places=12)
            optimum = (1 + A) * (1 + B) ** (n - 1)
            rng = random.Random(2700 + n)
            for _ in range(300):
                xs = [rng.gauss(0, 1) for _ in range(n)]
                mean = sum(xs) / n
                xs = [x - mean for x in xs]
                norm = math.sqrt(sum(x * x for x in xs))
                xs = [x / norm for x in xs]
                product = math.prod(1 + x for x in xs)
                self.assertLessEqual(product, optimum + 1e-10)

if __name__ == "__main__":
    unittest.main()
