#!/usr/bin/env python3
"""Offline compatibility entry point; build derived bank on first query."""
import sys,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from olympiad_kb import paths
args=sys.argv[1:]
if args==['verify']:args=['validate','--release']
if args==['review']:args=['research','audit']
if args and args[0] in ('lookup','search','problems','ratings','teaching','inequality') and not paths.DEFAULT_DB.exists():
    import contextlib
    sys.path.insert(0,str(ROOT/'tools'))
    from build_database import build
    with contextlib.redirect_stdout(sys.stderr):
        build(paths.SOURCES/'databases/aops.db',paths.SOURCES/'databases/shuzhimi.db',paths.DEFAULT_DB)
sys.argv=[str(ROOT/'kb.py'),*args]
runpy.run_path(str(ROOT/'kb.py'),run_name='__main__')
