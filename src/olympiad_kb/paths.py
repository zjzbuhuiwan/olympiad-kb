"""Canonical repository paths for Olympiad-KB 2.x.

All paths are derived from this file's location; nothing here depends on the
current working directory.  The only writable location is ``build/`` (derived
artefacts, intentionally ignored by Git).
"""
from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

SOURCES = REPO_ROOT / "sources"
KNOWLEDGE = REPO_ROOT / "knowledge"
PEDAGOGY = REPO_ROOT / "pedagogy"
RESEARCH = REPO_ROOT / "research"
INEQUALITIES = RESEARCH / "algebra" / "inequalities"
SKILLS = REPO_ROOT / "skills"
SCHEMAS = REPO_ROOT / "schemas"
DOCS = REPO_ROOT / "docs"
TESTS = REPO_ROOT / "tests"
TOOLS = REPO_ROOT / "tools"

# Derived artefacts.  Override the output location with OLYMPIAD_KB_BUILD.
BUILD = Path(os.environ.get("OLYMPIAD_KB_BUILD", str(REPO_ROOT / "build"))).resolve()
DEFAULT_DB = BUILD / "problems.sqlite"
RATINGS_JSONL = BUILD / "ratings.jsonl"

# Data files (single source of truth).
SOURCES_MANIFEST = SOURCES / "manifest.json"
SOURCE_CATALOG = SOURCES / "catalog" / "source_catalog.json"
KNOWLEDGE_NODES = KNOWLEDGE / "nodes.json"
PEDAGOGY_PROBLEMS = PEDAGOGY / "problems.json"
PEDAGOGY_SOLUTIONS = PEDAGOGY / "solutions.json"
PEDAGOGY_OPERATIONS = PEDAGOGY / "operations.json"
EVIDENCE = PEDAGOGY / "evidence.json"

SECTIONS = INEQUALITIES / "catalog" / "sections.json"
CASES_DIR = INEQUALITIES / "cases"
CASE_INDEX = CASES_DIR / "index.json"
PROFILES = INEQUALITIES / "profiles.json"
SUPPLEMENTS = INEQUALITIES / "supplements.json"

IDENTITY_INDEX = REPO_ROOT / "identity" / "problems.json"

MANIFEST = REPO_ROOT / "manifest.json"
