#!/usr/bin/env python3
"""Read-only access to the lecture-import candidate batches (v2.4 + v2.5).

These are *import candidates*, not canonical algebra-inequality cases:
- IDs are import identities; no cross-repository deduplication has been done.
- lecture24 default view: only records with non-empty ``approved_proofs``.
- lecture25 default view: only ``status == "reviewed_ai"``.
- ``--research`` shows pending / false-original / missing-statement records too;
  this never implies the proof is valid.

All queries are read-only and use only the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from . import paths

ROOT = paths.RESEARCH / "lecture-imports"
BATCHES = ("lecture24", "lecture25")


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_manifest():
    return _read(ROOT / "manifest.json")


def load_batch(batch):
    root = ROOT / batch
    out = {"id": batch, "root": root,
           "manifest": _read(root / "manifest.json"),
           "cases": _read(root / "data" / "cases.json"),
           "sources": _read(root / "data" / "sources.json"),
           "issues": _read(root / "data" / "issues.json")}
    vp = root / "data" / "variants.json"
    out["variants"] = _read(vp) if vp.exists() else []
    return out


def load_all():
    return {b: load_batch(b) for b in BATCHES}


def visible(case, batch):
    """The original package's default eligibility gate."""
    if batch == "lecture24":
        return bool(case.get("approved_proofs"))
    return case.get("status") == "reviewed_ai"


def _status(case, batch):
    return case.get("review_status") if batch == "lecture24" else case.get("status")


def summary(case, batch):
    s = {"batch": batch, "id": case["id"], "series": case.get("series"), "number": case.get("number"),
         "title": case.get("title"), "status": _status(case, batch),
         "default_proof_visible": visible(case, batch)}
    if batch == "lecture24":
        s["approved_proof_count"] = len(case.get("approved_proofs", []))
        s["source_ids"] = sorted({x["source_id"] for x in case.get("source_records", [])})
    else:
        s["source_id"] = case.get("source_id")
        s["page_start"] = case.get("page_start")
        s["page_end"] = case.get("page_end")
    return s


def list_cases(batch=None, series=None, research=False, limit=None):
    batches = load_all()
    out = []
    for bid in ([batch] if batch else BATCHES):
        for c in batches[bid]["cases"]:
            if series and c.get("series") != series:
                continue
            if not research and not visible(c, bid):
                continue
            out.append(summary(c, bid))
    if limit is not None:
        out = out[:max(0, int(limit))]
    return out


def search_cases(query, batch=None, series=None, research=False, limit=None):
    q = (query or "").casefold()
    batches = load_all()
    out = []
    for bid in ([batch] if batch else BATCHES):
        for c in batches[bid]["cases"]:
            if series and c.get("series") != series:
                continue
            if not research and not visible(c, bid):
                continue
            hay = json.dumps(c, ensure_ascii=False).casefold()
            if q in hay:
                out.append(summary(c, bid))
    if limit is not None:
        out = out[:max(0, int(limit))]
    return out


def get_case(case_id, research=False):
    for bid, b in load_all().items():
        for c in b["cases"]:
            if c["id"] == case_id:
                if not research and not visible(c, bid):
                    raise ValueError(f"{case_id} is not in the default view ({_status(c, bid)}); use --research")
                return {"batch": bid, "case": c}
    raise ValueError("unknown lecture import case: " + str(case_id))


def review(batch=None):
    out = []
    for bid in ([batch] if batch else BATCHES):
        for issue in load_batch(bid)["issues"]:
            out.append(dict(issue, batch=bid))
    return out


def variants():
    return load_batch("lecture25")["variants"]


def verify():
    """Verify file hashes, ids, source references and (v2.5) text fingerprints."""
    errors = []
    stats = {}
    for bid, b in load_all().items():
        root = b["root"]
        sources = {s["id"]: s for s in b["sources"]}
        # source bytes
        for s in b["sources"]:
            fn = s.get("path") or ("sources/" + s["filename"])
            f = root / fn
            if not f.is_file():
                errors.append(f"{bid}: missing source {fn}")
            elif hashlib.sha256(f.read_bytes()).hexdigest() != s["sha256"]:
                errors.append(f"{bid}: sha256 mismatch {fn}")
        # case ids
        ids = [c["id"] for c in b["cases"]]
        if len(ids) != len(set(ids)):
            errors.append(f"{bid}: duplicate case ids")
        for c in b["cases"]:
            if bid == "lecture24":
                for r in c.get("source_records", []):
                    if r.get("source_id") not in sources:
                        errors.append(f"{bid}: {c['id']} unknown source_id {r.get('source_id')}")
            else:
                s = sources.get(c.get("source_id"))
                if not s:
                    errors.append(f"{bid}: {c['id']} unknown source_id {c.get('source_id')}")
                    continue
                if not (1 <= c["page_start"] <= c["page_end"] <= s["pages"]):
                    errors.append(f"{bid}: {c['id']} page range invalid")
                    continue
                tp = root / "text" / (s["id"] + ".json")
                if not tp.is_file():
                    errors.append(f"{bid}: missing text {tp.name}")
                    continue
                pages = _read(tp)["pages"]
                lines = []
                for p in range(c["page_start"], c["page_end"] + 1):
                    ls = pages[p - 1].splitlines()
                    a = c["line_start"] - 1 if p == c["page_start"] else 0
                    end_line = c["line_end"] if p == c["page_end"] else len(ls)
                    lines.extend(ls[a:end_line])
                if hashlib.sha256("\n".join(lines).encode()).hexdigest() != c["source_text_sha256"]:
                    errors.append(f"{bid}: {c['id']} source_text_sha256 mismatch")
        stats[bid] = {"cases": len(b["cases"]), "sources": len(b["sources"]),
                      "issues": len(b["issues"]), "variants": len(b["variants"])}
    return {"ok": not errors, "errors": errors, "batches": stats}


def combined_stats():
    m = load_manifest()
    allb = load_all()
    return {"schema": m.get("schema"), "version": m.get("version"),
            "totals": m.get("totals"), "batches": m.get("batches"),
            "verified_counts": {bid: {"cases": len(b["cases"]), "sources": len(b["sources"]),
                                       "issues": len(b["issues"]), "variants": len(b["variants"])}
                                for bid, b in allb.items()}}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kb.py lecture", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stats")
    sub.add_parser("verify")
    p = sub.add_parser("list"); p.add_argument("--batch", choices=BATCHES); p.add_argument("--series"); p.add_argument("--research", action="store_true"); p.add_argument("--limit", type=int)
    p = sub.add_parser("search"); p.add_argument("query"); p.add_argument("--batch", choices=BATCHES); p.add_argument("--series"); p.add_argument("--research", action="store_true"); p.add_argument("--limit", type=int)
    p = sub.add_parser("case"); p.add_argument("id"); p.add_argument("--research", action="store_true")
    p = sub.add_parser("review"); p.add_argument("--batch", choices=BATCHES)
    sub.add_parser("variants")
    a = parser.parse_args(argv if argv is not None else sys.argv[1:])
    try:
        if a.cmd == "stats":
            out = combined_stats()
        elif a.cmd == "verify":
            out = verify(); print(json.dumps(out, ensure_ascii=False, indent=2)); return 0 if out["ok"] else 1
        elif a.cmd == "list":
            out = list_cases(a.batch, a.series, a.research, a.limit)
        elif a.cmd == "search":
            out = search_cases(a.query, a.batch, a.series, a.research, a.limit)
        elif a.cmd == "case":
            out = get_case(a.id, a.research)["case"]
        elif a.cmd == "review":
            out = review(a.batch)
        elif a.cmd == "variants":
            out = variants()
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
