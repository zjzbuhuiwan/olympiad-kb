import cmath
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

def recurrence_congruence(p, initial):
    mod = p * p
    u0, u1 = initial
    seq = [u0 % mod, u1 % mod]
    for _ in range(1, p):
        seq.append((seq[-1] + seq[-2]) % mod)
    total = 0
    for k in range(p):
        inv = pow(pow(16, k, mod), -1, mod)
        term = (math.comb(2*k, k)**2 * seq[k] * inv) % mod
        total = (total + term) % mod
    return total

def reduce_word(word):
    stack = []
    for ch in word:
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            stack.append(ch)
    return tuple(stack)

def constant_coefficient(word):
    total = 0
    for bits in itertools.product((0, 1), repeat=len(word)):
        selected = "".join(ch for ch, bit in zip(word, bits) if bit)
        if not reduce_word(selected):
            total += 1
    return total

def nearest_cube_root(z):
    roots = (1+0j, complex(-0.5, math.sqrt(3)/2), complex(-0.5, -math.sqrt(3)/2))
    return min(roots, key=lambda r: abs(z-r))

def root_hull_bound(lam, zeta):
    v = 1/(1-lam)
    c = 1/(1-zeta)
    ov = [c + zeta**j * (v-c) for j in range(0, 20)]
    o1 = [c + zeta**j * (1-c) for j in range(0, 20)]
    q = round(2*math.pi / cmath.phase(zeta)) if abs(cmath.phase(zeta)) > 1e-12 else 1
    # The caller supplies a primitive qth root with positive principal argument.
    ov = ov[:q]
    o1 = o1[:q]
    return max(abs(w) for w in ov+o1)

class V228ResearchTests(unittest.TestCase):
    def test_discovery_and_taxonomy_consistency(self):
        r = subprocess.run([sys.executable, "tools/research_lecture.py", "verify"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        data = json.loads(r.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["counts"]["research_records"], 203)
        self.assertEqual(data["counts"]["operations"], 501)
        self.assertEqual(data["counts"]["tags"], 502)

    def test_four_new_proofs_are_bound_to_sources_and_occurrences(self):
        cases = loadj("research/lecture-imports/lecture25/data/cases.json")
        cmap = {c["id"]: c for c in cases}
        discoveries = loadj("research/lecture-imports/discovery/cases.json")
        dmap = {d["occurrence_id"]: d for d in discoveries}
        for cid in ["algebra100.043", "algebra100.044",
                    "complex-poly-l6.010", "complex-poly-l6.011"]:
            self.assertEqual(cmap[cid]["status"], "reviewed_ai")
            self.assertTrue(cmap[cid]["proof"])
            self.assertIn(cid, dmap)
            self.assertEqual(dmap[cid]["proof_ref"], cid)
            self.assertFalse(dmap[cid]["independent_expert_review"])
            self.assertTrue(cmap[cid]["source_pages_reviewed"])

    def test_fibonacci_lucas_congruences_for_small_primes(self):
        primes = [3, 5, 7, 13, 17, 19, 29, 31, 37, 41, 43, 53, 61, 73, 97]
        for p in primes:
            initial = (0, 1) if p % 4 == 1 else (2, 1)
            self.assertEqual(recurrence_congruence(p, initial), 0, f"p={p}")

    def test_noncommutative_constant_term_and_run_compression(self):
        for n in range(1, 7):
            self.assertEqual(constant_coefficient("xy" * n), math.comb(2*n-1, n))
        for length in range(1, 8):
            for word_tuple in itertools.product("xy", repeat=length):
                word = "".join(word_tuple)
                runs = 1 + sum(word[i] != word[i-1] for i in range(1, length))
                expected = 2**(length-runs) * math.comb(runs-1, (runs-1)//2)
                self.assertEqual(constant_coefficient(word), expected, word)

    def test_cube_root_rounding_and_zero_sum_lower_bound(self):
        rng = random.Random(22810)
        roots = (1+0j, complex(-0.5, math.sqrt(3)/2), complex(-0.5, -math.sqrt(3)/2))
        for _ in range(1000):
            z = complex(rng.uniform(-3, 3), rng.uniform(-3, 3))
            root = nearest_cube_root(z)
            self.assertGreaterEqual(abs(z**3 - 1) + 1e-12, abs(z-root))
        for n in [4, 7, 10]:
            for _ in range(100):
                zs = [complex(rng.uniform(-2,2), rng.uniform(-2,2)) for _ in range(n-1)]
                zs.append(-sum(zs))
                value = sum(abs(z**3-1) for z in zs)
                self.assertGreaterEqual(value + 1e-10, 1.0)
            q=(n-1)//3
            construction=[1+0j]*q+[roots[1]]*q+[roots[2]]*q+[0j]
            self.assertAlmostEqual(abs(sum(construction)),0.0,places=10)
            self.assertAlmostEqual(sum(abs(z**3-1) for z in construction),1.0,places=10)

    def test_affine_square_bound_for_original_problem(self):
        rng = random.Random(22811)
        for lam in [0.05,0.2,0.5,0.8,0.95]:
            C=math.sqrt(1+1/(1-lam)**2)
            for _ in range(300):
                n=rng.randint(1,35)
                z=1+0j
                s=z
                for _k in range(1,n):
                    q=1j if rng.random()<0.5 else lam
                    z*=q
                    s+=z
                self.assertLess(abs(s),C+1e-10)
            # The extremal pattern approaches the claimed constant.
            s=1+1j*sum(lam**k for k in range(0,300))
            self.assertLessEqual(abs(s),C+1e-8)
            self.assertGreater(abs(s),C-1e-5)

    def test_general_finite_rotation_hull_bound(self):
        rng = random.Random(22812)
        for q in [2,3,4,5,6]:
            zeta=cmath.exp(2j*math.pi/q)
            for lam in [0.15,0.45,0.85]:
                M=root_hull_bound(lam,zeta)
                for _ in range(100):
                    n=rng.randint(1,25)
                    z=1+0j
                    s=z
                    for _k in range(1,n):
                        factor=zeta if rng.random()<0.5 else lam
                        z*=factor
                        s+=z
                    self.assertLessEqual(abs(s),M+1e-9)

if __name__ == "__main__":
    unittest.main()
