"""v2.27 review-fix regression tests (local v2.26.0 revision)."""
from __future__ import annotations

import copy
import datetime
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from olympiad_kb import collection_stage, identity, lecture, paths, store, version  # noqa: E402
import build_release  # noqa: E402

W = ROOT / "research" / "collections" / "wang-inequalities-400"


class ReviewMathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((W / "research.json").read_text(encoding="utf-8"))
        cls.by = {r["occurrence_id"]: r for r in cls.rows}

    def test_017_degenerate_equality_and_005_008_011_021_boundaries(self):
        r17 = self.by["wang400.v1.017"]["transfer"]
        self.assertIn("u=1−((1·w)/(w·w))w", r17)
        self.assertIn("u≠0", r17)
        self.assertIn("等号当且仅当 a=t u", r17)
        self.assertIn("u=0", r17)
        self.assertIn("w=(1,1), a=(1,−1)", r17)
        self.assertIn("可行空间只有零向量", r17)

        r5 = self.by["wang400.v1.005"]
        for s in ("I⊂(0,∞)", "t_i,τ∈I", "c>0", "I∩[τ,∞)", "原题 n≥3"):
            self.assertIn(s, r5["transfer"] + r5["boundary"])
        r8 = self.by["wang400.v1.008"]
        self.assertIn("各权重 w_k>0", r8["transfer"])
        self.assertIn("不能把原书显式下界误称为固定 n 的最佳常数", r8["boundary"])
        self.assertEqual(len(r8["review_additions"]), 2)
        add = "\n".join(x["content"] for x in r8["review_additions"])
        self.assertIn("加权 AM–GM", add)
        self.assertIn("M_n/L_n→1", add)
        r11 = self.by["wang400.v1.011"]["transfer"]
        self.assertIn("0≤c_ij≤1", r11)
        self.assertIn("至少一个对角元 c_kk=1", r11)
        self.assertIn("充分特例", r11)
        r21 = self.by["wang400.v1.021"]
        for s in ("C_0=0", "p^{−(α+1)}C_{m−1}", "C_m=(1−4^{−m})/3", "严格不可达"):
            self.assertIn(s, r21["transfer"] + r21["boundary"] + r21["review_additions"][0]["content"])

    def test_statement_fingerprints_bound_to_all_staged_proofs(self):
        cases = json.loads((W / "cases.json").read_text(encoding="utf-8"))
        proofs = {p["id"]: p for c in cases for p in c["approved_proofs"]}
        self.assertEqual(len(self.rows), 397)
        for r in self.rows:
            p = proofs[r["proof_ref"]]
            import hashlib
            self.assertEqual(hashlib.sha256(p["proof"].encode()).hexdigest(), r["proof_sha256"])
            self.assertEqual(hashlib.sha256(p["statement"].encode()).hexdigest(), r["statement_sha256"])

    def test_statement_mutation_is_detected_even_if_proof_is_unchanged(self):
        original = collection_stage.load

        def fake(name, root=paths.REPO_ROOT):
            data = original(name, root)
            if name == "cases.json" and root == paths.REPO_ROOT:
                data = copy.deepcopy(data)
                for c in data:
                    if c["id"] == "wang400.v1.008":
                        p = c["approved_proofs"][0]
                        p["statement"] = p["statement"].replace(">", "≥")
                        break
            return data

        with mock.patch.object(collection_stage, "load", side_effect=fake):
            res = collection_stage.verify(paths.REPO_ROOT)
        self.assertFalse(res["ok"])
        self.assertTrue(any("statement fingerprint mismatch" in e for e in res["errors"]))

    def test_learning_layers_separate_minimal_prerequisites_from_optional_theory(self):
        layers = [r["learning_layers"] for r in self.rows if "learning_layers" in r]
        self.assertEqual(len(layers), 397)
        r8 = self.by["wang400.v1.008"]["learning_layers"]
        self.assertIn("均值不等式", "".join(r8["minimal_prerequisites"]))
        self.assertNotIn("拉格朗日乘子", "".join(r8["minimal_prerequisites"]))
        self.assertIn("拉格朗日乘子", "".join(r8["optional_theory"]))
        self.assertIn("加权 AM–GM", json.dumps(r8["target_operations"], ensure_ascii=False))
        r17 = self.by["wang400.v1.017"]["learning_layers"]
        self.assertNotIn("正交投影", "".join(r17["minimal_prerequisites"]))
        self.assertIn("正交投影", "".join(r17["optional_theory"]))
        # The old unknown values remain in a historical field, alongside new AI proposals.
        disc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        dl = [d["learning_layers"] for d in disc if "learning_layers" in d]
        self.assertEqual(len(dl), 271)
        old_wang_numbers = {1,2,3,4,5,6,7,8,9,10,11,12,14,15,16,17,18,21}
        old_wang = {f"wang400.v1.{n:03}" for n in old_wang_numbers}
        other = [r["learning_layers"] for r in self.rows
                 if r["occurrence_id"] not in ("wang400.v1.008", "wang400.v1.017") and r["occurrence_id"] in old_wang]
        self.assertEqual(len(other), 16)
        old_refs = {
            'lecture24.functional.009.proof.01',
            'lecture24.functional.010.proof.01',
            'lecture24.functional.014.proof.01',
            'lecture24.functional.017.proof.01',
            'lecture24.functional.027.proof.01',
            'lecture24.functional.028.proof.01',
            'lecture24.functional.034.proof.01',
            'lecture24.polynomial.043.proof.01',
            'lecture24.polynomial.045.proof.01',
            'lecture24.polynomial.047.proof.01',
            'lecture24.polynomial.055.proof.01',
            'lecture24.polynomial.057.proof.01',
            'lecture24.functional.029.proof.01',
            'lecture24.functional.030.proof.01',
            'lecture24.functional.033.proof.01',
            'lecture24.polynomial.044.proof.01',
            'lecture24.polynomial.049.proof.01',
            'lecture24.polynomial.050.proof.01',
            'lecture24.polynomial.058.proof.01',
            'lecture24.polynomial.059.proof.01',
            'lecture24.functional.008.proof.01',
            'lecture24.polynomial.056.proof.01',
        }
        prior = [d["learning_layers"] for d in disc if d["proof_ref"] in old_refs]
        self.assertEqual(len(prior), 22)
        self.assertEqual(sum(bool(x["minimal_prerequisites"]) for x in dl), 271)
        self.assertTrue(all(x["previous_v234"]["minimal_prerequisites"] is None for x in other + prior))
        self.assertTrue(all(x["minimal_prerequisites"] and x["classroom_prompt"] and x["teacher_check"]
                            and not set(x["minimal_prerequisites"]) & set(x["optional_theory"]) for x in other + prior))
        self.assertTrue(all("NOT human-verified" in x["review_status"] for x in other + prior))


class ReviewProofVersionTests(unittest.TestCase):
    def test_cluster_alias_sees_same_corrected_version(self):
        for a, b, scope in (("algebra100.042", "lecture24.algebra100.042", "corrected_theorem"),
                            ("algebra100.037", "lecture24.algebra100.037", "corrected_non_strict")):
            va, vb = lecture.proof_versions(a), lecture.proof_versions(b)
            self.assertEqual(set(va["cluster_occurrence_ids"]), set(vb["cluster_occurrence_ids"]))
            self.assertEqual({x["proof_id"] for x in va["attached_proofs"]}, {x["proof_id"] for x in vb["attached_proofs"]})
            self.assertEqual({x["id"] for x in va["statement_versions"]}, {x["id"] for x in vb["statement_versions"]})
            self.assertTrue(any(x.get("version_scope") == scope for x in va["statement_versions"]))
            self.assertTrue(any(x.get("variant") == scope for x in va["attached_proofs"]))
            self.assertTrue(any(x.get("occurrence_id") == a for x in va["occurrences"]))
            self.assertTrue(any(x.get("occurrence_id") == b for x in va["occurrences"]))

    def test_functional_026_all_version_proofs_are_attached_with_scope(self):
        v = lecture.proof_versions("lecture24.functional.026")
        vids = {x["id"] for x in v["statement_versions"]}
        self.assertIn("lecture24.functional.026.uploaded-exp2", vids)
        pids = {x["proof_id"] for x in v["attached_proofs"]}
        self.assertIn("lecture24.functional.026.proof.01", pids)
        self.assertIn("lecture24.functional.026.uploaded-exp2", pids)
        self.assertTrue(any(x.get("source_kind") == "statement_version" for x in v["attached_proofs"]))
        self.assertTrue(any(x.get("source_kind") == "direct" for x in v["attached_proofs"]))
        self.assertTrue(all(x.get("proof_sha256") for x in v["attached_proofs"]))

    def test_all_17_primary_reference_positions_now_return_proofs_or_explicit_reference(self):
        via = [x for x in lecture.list_cases(research=True)
               if x["proof_available"] and not x["default_proof_visible"]]
        self.assertEqual(len(via), 17)
        for item in via:
            v = lecture.proof_versions(item["id"])
            self.assertTrue(v["attached_proofs"] or v["referenced_proofs"], item["id"])
            if item.get("primary_reference"):
                self.assertTrue(v["references"], item["id"])
        core = lecture.proof_versions("lecture24.inequality_training.134")
        self.assertTrue(core["referenced_proofs"])
        self.assertEqual(core["references"][0]["target_kind"], "core_research_case")
        self.assertIn("target_discovery", core["references"][0])
        cluster = lecture.proof_versions("lingyu-ineq.082")
        self.assertIn("basic-ineq.222", cluster["cluster_occurrence_ids"])
        self.assertTrue(cluster["attached_proofs"])


class ReviewLookupTests(unittest.TestCase):
    def test_all_cross_layer_links_are_visible_from_both_ends_and_are_read_only(self):
        links = json.loads((ROOT / "research/algebra/inequalities/cross-layer-links.json").read_text(encoding="utf-8"))["links"]
        self.assertEqual(len(links), 9)
        for lk in links:
            for q in (lk["lecture_id"], lk["core_case_id"]):
                r = identity.lookup(q)
                hit = [x for x in r.get("cross_layer_links", [])
                       if x["lecture_id"] == lk["lecture_id"] and x["core_case_id"] == lk["core_case_id"]]
                self.assertTrue(hit, q)
                self.assertTrue(hit[0]["read_only"])
                self.assertFalse(hit[0]["identity_merged"])
                self.assertIn("evidence", hit[0])
                self.assertIn("review", hit[0])

    def test_wang400_exact_lookup_returns_redirect_hint_not_identity_merge(self):
        r = identity.lookup("wang400.v1.021")
        self.assertEqual(r["total_matches"], 0)
        self.assertEqual(r["hint"]["kind"], "staged_collection_research_only")
        self.assertIn("collection case wang400.v1.021", r["hint"]["redirect_command"])
        self.assertEqual(r["hint"]["title"], "按下标奇偶递归分组")


class ReviewSnapshotTests(unittest.TestCase):
    def test_snapshot_includes_wang400_tables_and_actual_counts(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "snapshot.sqlite"
            build_release.build_snapshot(f)
            db = sqlite3.connect(f)
            try:
                self.assertEqual(db.execute("select count(*) from wang400_cases").fetchone()[0], 400)
                self.assertEqual(db.execute("select count(*) from wang400_research").fetchone()[0], 397)
                self.assertEqual(db.execute("select count(*) from wang400_links").fetchone()[0], 6)
                self.assertEqual(db.execute("select count(*) from wang400_issues").fetchone()[0], 47)
                self.assertEqual(db.execute("select count(*) from lecture_trusted_cases").fetchone()[0], 264)
                self.assertEqual(db.execute("select count(*) from wang400_classification").fetchone()[0], 400)
                self.assertEqual(db.execute("select count(*) from study_profiles").fetchone()[0], 668)
                row = db.execute("select title, review_status, data from wang400_cases where id='wang400.v1.021'").fetchone()
                self.assertEqual(row[0], "按下标奇偶递归分组")
                self.assertIn("wang400.v1.021", row[2])
                self.assertIsNotNone(db.execute("select 1 from wang400_cases where id='wang400.v1.036'").fetchone())
                meta = dict(db.execute("select key,value from meta").fetchall())
                self.assertEqual(meta["generated"], datetime.date.today().isoformat())
                counts = json.loads(meta["snapshot_table_counts"])
                for table, n in counts.items():
                    self.assertEqual(db.execute(f"select count(*) from {table}").fetchone()[0], n, table)
                self.assertEqual(counts["wang400_cases"], 400)
                self.assertEqual(meta["project_counts"], meta["counts"])
                self.assertIn("research_only", meta["snapshot_scope"])
                self.assertEqual(db.execute("pragma integrity_check").fetchone()[0], "ok")
            finally:
                db.close()


class ReviewDocsTests(unittest.TestCase):
    def test_skill_readme_version_and_key_stats_match_manifest(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], version.__version__)
        ver = version.__version__
        short = ".".join(ver.split(".")[:2])
        for rel in ("SKILL.md", "skills/olympiad-kb/SKILL.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(f"# Olympiad-KB v{short}", text)
            self.assertIn(f"当前 {ver}", text)
            self.assertNotIn("v2.19 · 轻量 Skill 入口", text)
            self.assertNotIn("应为 2.19.0", text)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith(f"# Olympiad-KB v{short}"))
        self.assertIn(f"当前主线版本：**{ver}**", readme)
        self.assertIn("## v2.43.0 数据规模", readme)
        self.assertIn("264（lecture24 155 + lecture25 109）", readme)
        self.assertIn("**281**（lecture24 163 + lecture25 118）", readme)
        self.assertIn("**271** 份 / **715** 条四维操作 / **502** 标签 / **31** 份跨题方法", readme)

    def test_skill_matches_manifest_counts_in_its_current_stats_line(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        c = manifest["counts"]
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for s in (f"直接证明 {c['lecture_import_trusted_proofs']}", "引用主解 17",
                  f"默认可见 {c['lecture_import_trusted_proofs'] + 17}",
                  f"发现档案 {c['lecture_discovery_records']}", f"四维操作 {c['lecture_discovery_operations']}",
                  f"标签 {c['lecture_discovery_tags']}", f"跨题方法 {c['lecture_discovery_methods']}",
                  f"王永喜暂存 {c['staged_collection_occurrences']}"):
            self.assertIn(s, text)


class SourceProvenanceV03Tests(unittest.TestCase):
    def test_top5_source_provenance_counts_and_groups(self):
        sp = json.loads((ROOT / "wang400-classification/source_provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(sp["version"], "0.3.1")
        self.assertEqual(sp["counts"]["candidate_same_statement"], 54)
        self.assertEqual(sp["counts"]["candidate_statement_difference"], 21)
        self.assertEqual(sp["counts"]["related_pending"], 120)
        self.assertEqual(sp["counts"]["unconfirmed"], 205)
        self.assertEqual(sp["counts"]["candidate_pairs_reviewed"], 2000)
        self.assertEqual(sum(sp["counts"]["candidate_level_verdicts"].values()), 2000)
        self.assertEqual(len(sp["items"]), 400)
        self.assertTrue(all(len(x["reviewed_candidates"]) == 5 for x in sp["items"]))
        by = {x["occurrence_id"]: x for x in sp["items"]}
        self.assertEqual(by["wang400.v1.098"]["status"], "candidate_same_statement")
        self.assertEqual(by["wang400.v3.002"]["status"], "candidate_same_statement")
        self.assertEqual(by["wang400.v2.018"]["status"], "candidate_statement_difference")
        grp = json.loads((ROOT / "wang400-classification/source_candidate_groups.json").read_text(encoding="utf-8"))
        self.assertEqual(grp["counts"], {"same_statement": 77, "same_core_different_statement": 24, "related": 165})
        for name in ("same_statement_groups", "statement_difference_groups", "related_pending_groups"):
            self.assertTrue(all(g["members"] for g in grp[name]))


class ReviewV2281Fixes(unittest.TestCase):
    def test_037_source_candidate_downgraded_with_counterexample(self):
        sp = json.loads((ROOT / "wang400-classification/source_provenance.json").read_text(encoding="utf-8"))
        item = next(x for x in sp["items"] if x["occurrence_id"] == "wang400.v3.037")
        self.assertEqual(item["status"], "candidate_statement_difference")
        self.assertEqual(item["same_statement_candidates"], [])
        cand = item["statement_difference_candidates"][0]
        self.assertEqual(cand["source_id"], "加试:1326")
        self.assertEqual(cand["verdict"], "same_core_different_statement")
        self.assertIn("三层", cand["reason"])
        self.assertIn("两层", cand["reason"])
        self.assertIn("5>n²=4", cand["reason"])
        self.assertEqual(item["reviewed_candidates"][0]["verdict"], "same_core_different_statement")
        grp = json.loads((ROOT / "wang400-classification/source_candidate_groups.json").read_text(encoding="utf-8"))
        self.assertFalse(any(m["occurrence_id"] == "wang400.v3.037" for g in grp["same_statement_groups"] for m in g["members"]))
        self.assertTrue(any(m["occurrence_id"] == "wang400.v3.037" for g in grp["statement_difference_groups"] for m in g["members"]))

    def test_functional_011_proof_chain_and_fingerprint_synced(self):
        import hashlib
        cs = json.loads((ROOT / "research/lecture-imports/lecture24/data/cases.json").read_text(encoding="utf-8"))
        c = next(x for x in cs if x["id"] == "lecture24.functional.011")
        proof = c["approved_proofs"][0]["proof"]
        old_bad = "f(x)≡f(y) (mod p)\n⇔ p|f(x)+f(T)"
        self.assertNotIn(old_bad, proof)
        self.assertIn("故 f(T)≡−f(x) (mod p)", proof)
        self.assertIn("⇔ p|f(y)+f(T)", proof)
        self.assertIn("⇔ d|(y+T)", proof)
        newsha = hashlib.sha256(proof.encode()).hexdigest()
        dc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        d = next(x for x in dc if x["occurrence_id"] == "lecture24.functional.011")
        self.assertEqual(d["proof_sha256"], newsha)
        b01 = json.loads((ROOT / "research/lecture-imports/342-research-batch-01.json").read_text(encoding="utf-8"))
        r = next(x for x in b01["records"] if x["case_id"] == "lecture24.functional.011")
        self.assertEqual(r["proof"], proof)
        self.assertTrue(any(x.get("proof_sha256") == newsha for x in b01.get("discovery_records", [])))

    def test_008_teaching_operation_formula_correct_and_not_cross_multiplied(self):
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        r = next(x for x in rs if x["occurrence_id"] == "wang400.v1.008")
        op = r["learning_layers"]["target_operations"][0]["operation"]
        self.assertIn("k^k a_k²/[4(k−2)^{k−2}]", op)
        self.assertNotIn("k^k(k−2)^{k−2} a_k²/4", op)

    def test_review_math_supplements_are_recorded_without_replacing_old_proofs(self):
        dc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        by = {x["occurrence_id"]: x for x in dc}
        a = by["algebra-four-202611.003"]
        self.assertTrue(a["proof_ref"])
        add = [x for x in a.get("review_additions", []) if "first-difference" in x["id"]]
        self.assertEqual(len(add), 1)
        self.assertIn("g(2x)=g(x)", add[0]["content"])
        self.assertIn("p^{(p−1)/ord_p(m)}", add[0]["content"])
        b = by["algebra100.043"]
        add = [x for x in b.get("review_additions", []) if "general-b" in x["id"]]
        self.assertEqual(len(add), 1)
        self.assertIn("U_{k+2}=U_{k+1}+bU_k", add[0]["content"])
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        w = next(x for x in rs if x["occurrence_id"] == "wang400.v1.021")
        add = [x for x in w.get("review_additions", []) if "arbitrary-length" in x["id"]]
        self.assertEqual(len(add), 1)
        self.assertIn("C(n)=1/2(1−1/H)", add[0]["content"])
        self.assertIn("(2,3,2)/7", w["boundary"])


    def test_classification_validator_runs_as_regular_unit_test(self):
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT / "wang400-classification/validate_classification.py")],
                           capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr[:500])
        self.assertIn('"ok": true', r.stdout)


class DeepResearchFollowupTests(unittest.TestCase):
    def test_memo_archived_and_three_records_have_followups(self):
        doc = (ROOT / "docs/deep-research-followup.md").read_text(encoding="utf-8")
        self.assertIn("有限域函数方程：仿射不变量与解空间分类", doc)
        self.assertIn("p-adic 质量树", doc)
        self.assertIn("反射不变的高阶递推", doc)
        dc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        by = {x["occurrence_id"]: x for x in dc}
        for oid, token in (("algebra-four-202611.003", "affine-invariants"),
                           ("algebra100.043", "reflection-invariant-recurrence")):
            f = by[oid]["deep_research_followups"][0]
            self.assertIn(token, f["id"])
            self.assertIn("AI follow-up research", f["status"])
            self.assertEqual(f["source_document"][:len("docs/deep-research-followup.md")], "docs/deep-research-followup.md")
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        w = next(x for x in rs if x["occurrence_id"] == "wang400.v1.021")
        f = w["deep_research_followups"][0]
        self.assertIn("padic-mass-tree", f["id"])
        self.assertIn("C_5=13/41", f["example"])
        self.assertIn("(6,10,9,10,6)/41", f["example"])
        # previous review additions and original proof are retained
        self.assertTrue(w["review_additions"])
        self.assertTrue(w["proof_ref"] and w["proof_sha256"])

    def test_padic_recursion_reproduces_review_example(self):
        from fractions import Fraction
        def C(n, p=2, alpha=1):
            rho = Fraction(1, p ** alpha)
            cs = [Fraction(0)] * (n + 1)
            for k in range(2, n + 1):
                if k < p:
                    cs[k] = Fraction(k - 1, 2 * k)
                else:
                    a, b = divmod(k, p)
                    lens = [a + 1] * b + [a] * (p - b)
                    ds = [1 - 2 * rho * cs[l] for l in lens]
                    H = sum(Fraction(1, d) for d in ds)
                    cs[k] = Fraction(1, 2) * (1 - 1 / H)
            return cs[n]
        self.assertEqual(C(2), Fraction(1, 4))
        self.assertEqual(C(3), Fraction(2, 7))
        self.assertEqual(C(5), Fraction(13, 41))
        self.assertEqual(C(8), Fraction(21, 64))


class DeepResearchFollowup02Tests(unittest.TestCase):
    def test_memo_02_archived_and_appended_to_three_records(self):
        doc = (ROOT / "docs/deep-research-followup-02.md").read_text(encoding="utf-8")
        for phrase in ("p-adic 尺度轮廓", "差分兼容右端的完整算子族", "必要充分初值条件"):
            self.assertIn(phrase, doc)
        dc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        by = {x["occurrence_id"]: x for x in dc}
        a = by["algebra-four-202611.003"]["deep_research_followups"]
        b = by["algebra100.043"]["deep_research_followups"]
        self.assertGreaterEqual(len(a), 3); self.assertGreaterEqual(len(b), 3)
        self.assertIn("followup-02.difference-compatible-operator-family", a[1]["id"])
        self.assertIn("followup-02.legendre-parity-iff", b[1]["id"])
        self.assertIn("p^{(p−1)/d}", a[1]["statement"])
        self.assertIn("L(J_{2k})", b[1]["statement"])
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        w = next(x for x in rs if x["occurrence_id"] == "wang400.v1.021")
        self.assertGreaterEqual(len(w["deep_research_followups"]), 3)
        f = w["deep_research_followups"][1]
        self.assertIn("followup-02.padic-scale-profile", f["id"])
        self.assertIn("Theta", f["title"])
        self.assertIn("50/123", f["examples"]["p=2,α=1"])
        self.assertIn("3/7", f["examples"]["p=2,α=1"])
        self.assertIn("196/471", f["examples"]["p=2,α=1"])
        self.assertIn("Θ", f["proof_outline"])
        self.assertIn("没有单一极限", f["normalization_nonlimit"])


class DeepResearchFollowup03Tests(unittest.TestCase):
    def test_memo_03_archived_and_third_followups_attached(self):
        doc = (ROOT / "docs/deep-research-followup-03.md").read_text(encoding="utf-8")
        for phrase in ("对数周期轮廓", "任意有限循环群", r"模 \(p^2\) 使用时的严谨边界"):
            self.assertIn(phrase, doc)
        dc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        by = {x["occurrence_id"]: x for x in dc}
        a = by["algebra-four-202611.003"]["deep_research_followups"]
        b = by["algebra100.043"]["deep_research_followups"]
        self.assertGreaterEqual(len(a), 3); self.assertGreaterEqual(len(b), 3)
        self.assertIn("followup-03.cyclic-group-equation", a[2]["id"])
        self.assertIn("r(φ)−1", a[2]["statement"])
        self.assertIn("q^{r(φ)−1}", a[2]["statement"])
        self.assertIn("followup-03.legendre-modp2-boundary", b[2]["id"])
        self.assertIn("p>4r−2", b[2]["mod_p2_boundary"])
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        w = next(x for x in rs if x["occurrence_id"] == "wang400.v1.021")
        self.assertGreaterEqual(len(w["deep_research_followups"]), 3)
        f = w["deep_research_followups"][2]
        self.assertIn("followup-03.log-periodic-profile", f["id"])
        self.assertIn("对数周期", f["title"])
        self.assertIn("F(3/2)=3/7", f["examples"]["p=2,α=1"])
        self.assertIn("F(a/p^r)=a^βΔ_a", f["dense_exact_values"])
        self.assertIn("Ψ({log_p n})", f["statement"])


class DeepResearchFollowup04Tests(unittest.TestCase):
    def test_followup_03_erratum_is_recorded_and_wrong_scaling_corrected(self):
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        w = next(x for x in rs if x["occurrence_id"] == "wang400.v1.021")
        f3 = next(x for x in w["deep_research_followups"] if x["id"] == "wang400.v1.021.followup-03.log-periodic-profile")
        self.assertIn("p^{βJ}", f3["erratum"]["correct_formula"])
        self.assertIn("p^{βJ}", f3["proof_outline"])
        self.assertIn("旧有限层归一化作废", f3["erratum"]["status"])
        d3 = (ROOT / "docs/deep-research-followup-03.md").read_text(encoding="utf-8")
        self.assertIn("后继勘误（v2.33.0", d3)

    def test_followup_04_archived_and_three_records_have_new_results(self):
        doc = (ROOT / "docs/deep-research-followup-04.md").read_text(encoding="utf-8")
        for phrase in ("Lipschitz", "循环群代数中的全部兼容右端", "精确行列式"):
            self.assertIn(phrase, doc)
        dc = json.loads((ROOT / "research/lecture-imports/discovery/cases.json").read_text(encoding="utf-8"))
        by = {x["occurrence_id"]: x for x in dc}
        a = by["algebra-four-202611.003"]["deep_research_followups"]
        b = by["algebra100.043"]["deep_research_followups"]
        self.assertGreaterEqual(len(a), 4); self.assertGreaterEqual(len(b), 4)
        self.assertIn("followup-04.cyclic-group-operator-classification", a[3]["id"])
        self.assertIn("λ=1−m−cN", a[3]["statement"])
        self.assertIn("r(φ)−1", a[3]["statement"])
        self.assertIn("r(φ)", a[3]["statement"])
        self.assertIn("followup-04.legendre-exact-determinants", b[3]["id"])
        self.assertIn("det A_even", b[3]["statement"])
        self.assertIn("det A_odd", b[3]["statement"])
        rs = json.loads((ROOT / "research/collections/wang-inequalities-400/research.json").read_text(encoding="utf-8"))
        w = next(x for x in rs if x["occurrence_id"] == "wang400.v1.021")
        self.assertGreaterEqual(len(w["deep_research_followups"]), 4)
        f4 = w["deep_research_followups"][3]
        self.assertIn("followup-04.lipschitz-profile", f4["id"])
        self.assertIn("Lipschitz", f4["statement"])
        self.assertIn("γ_b(a)", f4["proof_outline"])
        self.assertIn("1≤n≤999", f4["verification"])


if __name__ == "__main__":
    unittest.main()
