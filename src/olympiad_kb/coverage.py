"""Read-only access to the generated coverage statistics (coverage.json)."""
from __future__ import annotations

from . import paths, store


def load():
    return store.read_json(paths.INEQUALITIES / "coverage.json")


def report(section=None, chapter=None):
    data = load()
    if section is not None:
        rows = [r for r in data["sections"] if r["id"] == section]
        if not rows:
            raise ValueError("unknown section id: " + section)
        return {"section": rows[0], "generated": data.get("generated")}
    if chapter is not None:
        rows = [r for r in data["sections"] if r.get("chapter_id") == chapter]
        return {"chapter": chapter, "totals": data["totals"],
                "chapters": [c for c in data["chapters"] if c["chapter_id"] == chapter],
                "sections": rows, "generated": data.get("generated")}
    return data
