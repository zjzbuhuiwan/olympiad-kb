"""Small, dependency-free loaders for the Olympiad-KB 2.0 data tree.

Every loader is pure/read-only.  JSON is decoded with UTF-8 explicitly.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import paths


def read_json(path: Path):
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream)


def load_manifest():
    return read_json(paths.MANIFEST)


def load_sources_manifest():
    return read_json(paths.SOURCES_MANIFEST)


def load_knowledge_nodes():
    return read_json(paths.KNOWLEDGE_NODES)


def load_teaching_problems():
    return read_json(paths.PEDAGOGY_PROBLEMS)


def load_solutions():
    return read_json(paths.PEDAGOGY_SOLUTIONS)


def load_operations():
    return read_json(paths.PEDAGOGY_OPERATIONS)


def load_evidence():
    return read_json(paths.EVIDENCE)


def load_sections():
    """The merged 115-section algebra-inequality method catalogue."""
    return read_json(paths.SECTIONS)


def load_case_ids():
    index = read_json(paths.CASE_INDEX)
    return list(index["ids"])


def load_cases():
    """All research cases, in the order recorded by cases/index.json."""
    return [read_json(paths.CASES_DIR / (case_id + ".json")) for case_id in load_case_ids()]


def load_profiles():
    return read_json(paths.PROFILES)


def load_supplements():
    return read_json(paths.SUPPLEMENTS)


def load_json_relative(relative: str):
    """Convenience helper for the remaining small inequality data files."""
    return read_json(paths.INEQUALITIES / relative)
