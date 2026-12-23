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
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel in files:
            z.write(ROOT / rel, f"{prefix}/{rel.as_posix()}")
        # convenience entry point at the archive root (content is the normal Skill)
        skill = (ROOT / "skills" / "olympiad-kb" / "SKILL.md").read_text(encoding="utf-8")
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
    ):
        con.execute(f"create table if not exists {table}(id text primary key, data text not null)")
        con.executemany(f"insert or replace into {table}(id,data) values(?,?)",
                        [(str(r["id"]), json.dumps(r, ensure_ascii=False)) for r in rows])
    con.execute("create table if not exists identity(id text primary key, data text not null)")
    ident = store.read_json(paths.IDENTITY_INDEX)["identities"]
    con.executemany("insert or replace into identity(id,data) values(?,?)",
                    [(x["id"], json.dumps(x, ensure_ascii=False)) for x in ident])
    meta = {"version": version.__version__, "generated": "2026-12-24",
            "source": "https://github.com/zjzbuhuiwan/olympiad-kb",
            "counts": json.dumps(store.load_manifest().get("counts", {}), ensure_ascii=False),
            "notes": "problems table = merged bank; other tables store JSON records in data column. PDFs and scripts are not included."}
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
