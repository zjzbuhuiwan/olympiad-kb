#!/usr/bin/env python3
"""Regenerate manifest.json (counts + sha256 fingerprints of every tracked file).

Run from the repository root:
    python3 tools/update_manifest.py

The manifest excludes itself (it cannot contain its own hash) and excludes
build artefacts, caches and .git.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import paths, version, validate  # noqa: E402
from olympiad_kb.store import read_json  # noqa: E402

SKIP_DIRS = {".git", "build", "dist", "__pycache__", ".pytest_cache", "node_modules"}
SKIP_NAMES = {"manifest.json"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def list_files():
    out = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p == ROOT / "manifest.json" or p.name in (".DS_Store",) or p.suffix in (".pyc", ".pyo"):
            continue
        out.append(rel.as_posix())
    return out


def main():
    old_path = ROOT / "manifest.json"
    old = read_json(old_path) if old_path.exists() else {}
    counts = validate.collect_counts()
    files = {rel: sha256(ROOT / rel) for rel in list_files()}
    manifest = {
        "name": "olympiad-kb",
        "version": version.__version__,
        "released": old.get("released", "2026-12-24"),
        "schema": "olympiad-kb/manifest@2.0",
        "repository": "https://github.com/zjzbuhuiwan/olympiad-kb",
        "python": ">=3.10 (standard library only)",
        "description": "中学奥林匹克数学知识库：原始资料、数学知识、专题研究、教学研究与查询程序。",
        "counts": counts,
        "sources_manifest": "sources/manifest.json",
        "derived": [
            {"path": "build/problems.sqlite", "builder": "tools/build_database.py",
             "inputs": ["sources/databases/aops.db", "sources/databases/shuzhimi.db"],
             "records": 22798, "committed": False},
            {"path": "build/ratings.jsonl", "builder": "tools/build_ratings.py",
             "inputs": ["sources/databases/shuzhimi.db"], "records": 3321, "committed": False},
        ],
        "entry_points": {"cli": "python3 kb.py --help", "skill": "skills/olympiad-kb/SKILL.md"},
        "files": files,
    }
    old_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {old_path} with {len(files)} file fingerprints; counts={counts}")


if __name__ == "__main__":
    main()
