#!/usr/bin/env python3
"""Validate a weekly digest file and add it to digests/ (and digests/index.json).
Usage: python3 scripts/add_digest.py path/to/digest-YYYY-MM-DD.json [suffix]
(an optional suffix, e.g. "extra", gives a second digest on the same day: YYYY-MM-DD-extra.json)
Exits non-zero (and changes nothing) if the file is not a valid digest."""
import json, re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
TYPES = {"Guidance","Trial / evaluation","Survey / analysis","Systematic review","Report","Practice / blog","Other"}

def fail(msg):
    print("INVALID DIGEST:", msg); sys.exit(1)

if len(sys.argv) not in (2,3): fail("usage: add_digest.py <digest.json> [suffix]")
suffix = sys.argv[2] if len(sys.argv)==3 else ""
if suffix and not re.fullmatch(r"[A-Za-z0-9]+", suffix): fail("suffix must be letters/numbers only")
try: d = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
except Exception as e: fail(f"not valid JSON ({e})")
if not isinstance(d, dict) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d.get("digest",""))): fail("missing 'digest' date YYYY-MM-DD")
items = d.get("items")
if not isinstance(items, list) or len(items) > 12: fail("'items' must be a list of at most 12")
for n, it in enumerate(items, 1):
    if not isinstance(it, dict): fail(f"item {n} is not an object")
    for k in ("topic","title","url","summary"):
        if not isinstance(it.get(k), str) or not it[k].strip(): fail(f"item {n} missing '{k}'")
    if not re.match(r"https://", it["url"]): fail(f"item {n} url must start with https://")
    if it.get("type") and it["type"] not in TYPES: it["type"] = "Other"
    if not isinstance(it.get("findings", []), list): fail(f"item {n} 'findings' must be a list")
    if it.get("published") and not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", it["published"]): fail(f"item {n} bad 'published' date")

out = root / "digests" / (f"{d['digest']}-{suffix}.json" if suffix else f"{d['digest']}.json")
out.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
idx_path = root / "digests" / "index.json"
idx = json.loads(idx_path.read_text()) if idx_path.exists() else {"files": []}
files = sorted(set(idx.get("files", [])) | {out.name})
idx_path.write_text(json.dumps({"files": files}, indent=2), encoding="utf-8")
print(f"Added {out.name} with {len(items)} item(s). index now lists {len(files)} digest(s).")
