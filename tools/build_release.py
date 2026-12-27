#!/usr/bin/env python3
"""Build release artefacts for GitHub Releases.

Outputs (in --out, default dist/):
  Olympiad-KB-v<version>-offline.zip   complete offline Skill (repo files + root SKILL.md)
  Olympiad-KB-v<version>.sqlite        standalone structured snapshot (no PDFs/scripts)
  SHA256SUMS.txt                       sha256 of the two files above

Requirements: run after `python3 tools/build_database.py`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import paths, store, version  # noqa: E402

EXCLUDE_DIRS = {".git", "build", "dist", "__pycache__", ".pytest_cache", ".idea", ".vscode"}
EXCLUDE_SUFFIX = {".pyc", ".pyo"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def repo_files():
    out = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if p.suffix in EXCLUDE_SUFFIX or p.name in EXCLUDE_NAMES:
            continue
        out.append(rel)
    return out


def build_offline_zip(path: Path):
    prefix = f"Olympiad-KB-v{version.__version__}"
    files = repo_files()
    # convenience entry point at the archive root: always use the canonical Skill (v2.17)
    skill = (ROOT / "skills" / "olympiad-kb" / "SKILL.md").read_bytes()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel in files:
            if rel == Path("SKILL.md"):
                z.writestr(f"{prefix}/SKILL.md", skill)
            else:
                z.write(ROOT / rel, f"{prefix}/{rel.as_posix()}")
        if Path("SKILL.md") not in files:
            z.writestr(f"{prefix}/SKILL.md", skill)
    return len(files)


def build_snapshot(path: Path):
    src = paths.DEFAULT_DB
    if not src.exists():
        raise SystemExit("build/problems.sqlite missing; run python3 tools/build_database.py first")
    shutil.copyfile(src, path)
    con = sqlite3.connect(path)
    con.execute("create table if not exists meta(key text primary key, value text not null)")
    for table, rows in (
        ("knowledge", store.load_knowledge_nodes()),
        ("teaching_problems", store.load_teaching_problems()),
        ("teaching_solutions", store.load_solutions()),
        ("teaching_operations", store.load_operations()),
        ("inequality_sections", store.load_sections()),
        ("inequality_cases", store.load_cases()),
        ("inequality_profiles", store.load_profiles()),
        ("inequality_supplements", store.load_supplements()),
        ("inequality_tools", store.read_json(paths.INEQUALITIES / "tools.json")),
        ("inequality_methods", store.read_json(paths.INEQUALITIES / "method-research.json")),
    ):
        con.execute(f"create table if not exists {table}(id text primary key, data text not null)")
        con.executemany(f"insert or replace into {table}(id,data) values(?,?)",
                        [(str(r["id"]), json.dumps(r, ensure_ascii=False)) for r in rows])
    con.execute("create table if not exists identity(id text primary key, data text not null)")
    ident = store.read_json(paths.IDENTITY_INDEX)["identities"]
    con.executemany("insert or replace into identity(id,data) values(?,?)",
                    [(x["id"], json.dumps(x, ensure_ascii=False)) for x in ident])
    con.execute("create view if not exists problems as select * from p")
    con.execute("create table if not exists inequality_method_relations(section text, case_id text, relationship text, solution_id text, data text)")
    rels = store.read_json(paths.INEQUALITIES / "method-relations.json")
    con.executemany("insert into inequality_method_relations values(?,?,?,?,?)",
                    [(r["section"],r["case_id"],r["relationship"],r.get("solution_id"),json.dumps(r,ensure_ascii=False)) for r in rels])
    con.execute("create table if not exists body_headings(row_number integer primary key, section text, pdf_page integer, label text, status text, data text)")
    headings = store.read_json(paths.INEQUALITIES / "audit/body-headings-v23.json")
    con.executemany("insert into body_headings values(?,?,?,?,?,?)",
                    [(i,h["section"],h["pdf_page"],h["label"],h["status"],json.dumps(h,ensure_ascii=False)) for i,h in enumerate(headings,1)])
    con.execute("create table if not exists inequality_crosswalk(label text primary key, data text not null)")
    con.executemany("insert into inequality_crosswalk values(?,?)", [(r["label"],json.dumps(r,ensure_ascii=False)) for r in store.read_json(paths.INEQUALITIES / "crosswalk/source-labels.json")])
    con.execute("create table if not exists inequality_audit(id text primary key, data text not null)")
    con.execute("insert into inequality_audit values(?,?)", ("v2.3",json.dumps(store.read_json(paths.INEQUALITIES / "audit/audit-v23.json"),ensure_ascii=False)))
    # ---- lecture-import candidate tables (v2.4 + v2.5, default-gating preserved in JSON)
    from olympiad_kb import lecture as _lecture
    _lect = _lecture.load_all()
    con.execute("create table if not exists lecture_cases(batch text not null, id text not null, series text, data text not null, primary key(batch,id))")
    con.execute("create table if not exists lecture_sources(batch text not null, id text not null, sha256 text, data text not null, primary key(batch,id))")
    con.execute("create table if not exists lecture_issues(batch text not null, row_number integer not null, data text not null, primary key(batch,row_number))")
    con.execute("create table if not exists lecture_variants(id text primary key, data text not null)")
    for _bid, _b in _lect.items():
        con.executemany("insert or replace into lecture_cases(batch,id,series,data) values(?,?,?,?)",
                        [(_bid, c["id"], c.get("series"), json.dumps(c, ensure_ascii=False)) for c in _b["cases"]])
        con.executemany("insert or replace into lecture_sources(batch,id,sha256,data) values(?,?,?,?)",
                        [(_bid, s["id"], s.get("sha256"), json.dumps(s, ensure_ascii=False)) for s in _b["sources"]])
        con.executemany("insert or replace into lecture_issues(batch,row_number,data) values(?,?,?)",
                        [(_bid, i, json.dumps(x, ensure_ascii=False)) for i, x in enumerate(_b["issues"], 1)])
    con.executemany("insert or replace into lecture_variants(id,data) values(?,?)",
                    [(v["id"], json.dumps(v, ensure_ascii=False)) for v in _lect["lecture25"]["variants"]])
    _reg = _lecture.load_identity()
    for _table, _key, _rows in (
        ("lecture_collection_memberships", "occurrence_id", _reg["memberships"]),
        ("lecture_bank_matches", "occurrence_id", _reg["bank_matches"]),
        ("lecture_external_source_evidence", "occurrence_id", _reg.get("external_source_evidence", [])),
        ("lecture_related_bank_origins", "occurrence_id", _reg.get("related_bank_origins", [])),
        ("lecture_corroborating_bank_records", "occurrence_id", _reg.get("corroborating_bank_records", [])),
        ("lecture_problem_identities", "id", _reg["canonical_problems"]),
        ("lecture_problem_relations", "from_id", _reg["relations"]),
    ):
        con.execute(f"create table if not exists {_table}(id text primary key, data text not null)")
        con.executemany(f"insert into {_table} values(?,?)", [(r[_key],json.dumps(r,ensure_ascii=False)) for r in _rows])
    con.execute("""create view if not exists lecture_trusted_cases as
        select * from lecture_cases where
        (batch='lecture24' and json_array_length(json_extract(data,'$.approved_proofs'))>0)
        or (batch='lecture25' and json_extract(data,'$.status')='reviewed_ai')""")
    con.execute("""create view if not exists lecture_bank_collections as
        select distinct json_extract(b.data,'$.bank') as bank,
               json_extract(b.data,'$.source_id') as source_id,
               json_extract(b.data,'$.canonical_id') as canonical_id,
               json_extract(b.data,'$.match_scope') as match_scope,
               json_extract(m.data,'$.collection') as collection,
               json_extract(m.data,'$.number') as collection_number,
               m.id as occurrence_id
        from lecture_bank_matches b join lecture_collection_memberships m
        on json_extract(b.data,'$.canonical_id')=json_extract(m.data,'$.canonical_id')""")
    # v2.11: version-scoped mathematical discovery data, independent of proof gate.
    _discovery_root = ROOT / "research" / "lecture-imports" / "discovery"
    for _table, _name in (("lecture_discovery_cases", "cases.json"),
                          ("lecture_discovery_methods", "methods.json"),
                          ("lecture_statement_versions", "statement-versions.json")):
        _rows = json.loads((_discovery_root / _name).read_text(encoding="utf-8"))
        con.execute(f"create table if not exists {_table}(id text primary key, data text not null)")
        con.executemany(f"insert or replace into {_table}(id,data) values(?,?)",
                        [(r["id"], json.dumps(r,ensure_ascii=False)) for r in _rows])
    # v2.26 review: include the staged wang400 collection in the published snapshot.
    # Research-only scope is retained: these are *not* added to lecture_trusted_cases.
    from olympiad_kb import collection_stage as _collection_stage
    _w400 = _collection_stage.load("manifest.json")
    _w400_cases = _collection_stage.load("cases.json")
    _w400_research = _collection_stage.load("research.json")
    _w400_links = _collection_stage.load("links.json")
    _w400_issues = _collection_stage.load("issues.json")
    con.execute("create table if not exists wang400_collection(key text primary key, value text not null)")
    con.executemany("insert or replace into wang400_collection(key,value) values(?,?)",
                    [("manifest", json.dumps(_w400, ensure_ascii=False)),
                     ("scope", "research_only; staged collection; not default trusted proof")])
    con.execute("create table if not exists wang400_cases(id text primary key, volume text, number integer, title text, review_status text, retrieval_scope text, data text not null)")
    con.executemany("insert or replace into wang400_cases(id,volume,number,title,review_status,retrieval_scope,data) values(?,?,?,?,?,?,?)",
                    [(c["id"], c.get("volume"), c.get("number"), c.get("title"), c.get("review_status"),
                      c.get("retrieval_scope"), json.dumps(c, ensure_ascii=False)) for c in _w400_cases])
    con.execute("create table if not exists wang400_research(id text primary key, occurrence_id text, data text not null)")
    con.executemany("insert or replace into wang400_research(id,occurrence_id,data) values(?,?,?)",
                    [(r["id"], r["occurrence_id"], json.dumps(r, ensure_ascii=False)) for r in _w400_research])
    con.execute("create table if not exists wang400_links(id text primary key, data text not null)")
    con.executemany("insert or replace into wang400_links(id,data) values(?,?)",
                    [(r["id"], json.dumps(r, ensure_ascii=False)) for r in _w400_links])
    con.execute("create table if not exists wang400_issues(id text primary key, data text not null)")
    con.executemany("insert or replace into wang400_issues(id,data) values(?,?)",
                    [(r["id"], json.dumps(r, ensure_ascii=False)) for r in _w400_issues])
    from olympiad_kb import study
    con.execute("create table wang400_classification(occurrence_id text primary key, data text not null)")
    con.executemany("insert into wang400_classification values(?,?)",
                    ((k,json.dumps(v,ensure_ascii=False)) for k,v in study.classification().items()))
    con.execute("create table study_profiles(id text primary key, occurrence_id text, scope text, prerequisite_status text, data text not null)")
    con.executemany("insert into study_profiles values(?,?,?,?,?)",
                    ((item["id"],item["occurrence_id"],item["scope"],item["prerequisite_status"],
                      json.dumps(item,ensure_ascii=False)) for item,_ in study.profiles()))
    con.execute("create index study_occurrence on study_profiles(occurrence_id)")
    _snapshot_tables = ("wang400_classification", "study_profiles", "lecture_discovery_methods", "p", "teaching_problems", "teaching_solutions", "teaching_operations",
                        "inequality_cases", "identity",
                        "lecture_cases", "lecture_sources", "lecture_issues", "lecture_variants",
                        "lecture_trusted_cases", "lecture_discovery_cases", "lecture_statement_versions",
                        "wang400_cases", "wang400_research", "wang400_links", "wang400_issues")
    _snapshot_counts = {t: con.execute(f"select count(*) from {t}").fetchone()[0] for t in _snapshot_tables}
    meta = {"version": version.__version__, "generated": __import__("datetime").date.today().isoformat(),
            "source": "https://github.com/zjzbuhuiwan/olympiad-kb",
            "counts": json.dumps(store.load_manifest().get("counts", {}), ensure_ascii=False),
            "project_counts": json.dumps(store.load_manifest().get("counts", {}), ensure_ascii=False),
            "snapshot_table_counts": json.dumps(_snapshot_counts, ensure_ascii=False),
            "snapshot_scope": "SQLite snapshot includes bank, teaching/inequality research, lecture-imports, and a research_only wang400 staged collection; PDFs and scripts excluded. wang400 is not part of lecture_trusted_cases.",
            "notes": "p = merged bank; problems is a compatibility view; research tables store JSON in data column. PDFs and scripts are not included. wang400_cases/research are research_only and not trusted main proofs."}
    con.executemany("insert or replace into meta(key,value) values(?,?)", list(meta.items()))
    con.commit()
    con.execute("pragma optimize")
    con.commit()
    con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "dist"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    v = version.__version__
    offline = out / f"Olympiad-KB-v{v}-offline.zip"
    snap = out / f"Olympiad-KB-v{v}.sqlite"
    n = build_offline_zip(offline)
    build_snapshot(snap)
    sums = out / "SHA256SUMS.txt"
    sums.write_text(f"{sha256(offline)}  {offline.name}\n{sha256(snap)}  {snap.name}\n", encoding="utf-8")
    print(f"wrote {offline} ({offline.stat().st_size/1e6:.1f} MB, {n} repo files)")
    print(f"wrote {snap} ({snap.stat().st_size/1e6:.1f} MB)")
    print(f"wrote {sums}")


if __name__ == "__main__":
    main()
