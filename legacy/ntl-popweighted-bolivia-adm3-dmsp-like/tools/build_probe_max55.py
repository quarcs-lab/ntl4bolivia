"""Turns the print-only probe tools/ee_probe_dmsplike_max55.js into a table (AUDIT.md §1.8, deviation log).

Input: inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.txt, the probe's one printed string
"geo_id:max,…" copied from the Code Editor console on 2026-12-03. It was copied in chunks and checked
against a SHA-256 computed in the page, recorded below.
Output: inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.csv (geo_id, max_dn_2007_2012).
Usage: python tools/build_probe_max55.py   (from exports/ntl-popweighted-bolivia-adm3-dmsp-like/)
Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling.
"""
import csv
import hashlib
from pathlib import Path

RAW = Path('inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.txt')
OUT = RAW.with_suffix('.csv')
PAGE_SHA256 = '2a395f97505d73d81b7cf8778c2adbf166f3f01a4b15d583e11f800e401437a5'   # of the printed string

s = RAW.read_text(encoding='utf-8').strip()
assert hashlib.sha256(s.encode('utf-8')).hexdigest() == PAGE_SHA256, 'the stored string is not the printed one'
pairs = [p.split(':') for p in s.split(',')]
assert len(pairs) == 343 and len({k for k, _ in pairs}) == 343, 'MUST be 343 distinct units'
rows = sorted((k, int(v)) for k, v in pairs)
with OUT.open('w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['geo_id', 'max_dn_2007_2012'])
    w.writerows(rows)
n55 = sum(v >= 55 for _, v in rows)
assert n55 == 17, 'the probe printed 17 units with a pixel >= 55 DN'
print('wrote', OUT, len(rows), 'units;', n55, 'with a pixel >= 55 DN in some year 2007-2012')
