#!/usr/bin/env python3
"""
assign-ids.py — fill blank `id` values in crm.csv with stable, unique slugs.

Design:
- Idempotent: only fills BLANK ids; existing ids are never changed.
- Deterministic: slug from name ("alice-chen"); on collision, org is appended;
  on further collision, a numeric suffix.
- Atomic write (tmp + os.replace) with post-write row-count verification.

Usage: python3 automation/assign-ids.py [--csv path] [--dry-run]
Run before build-crm.py after adding new rows, or on demand.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import unicodedata
from pathlib import Path


def slugify(value: str) -> str:
    s = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default=str(Path(__file__).resolve().parents[1] / "crm.csv"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    if "id" not in fieldnames:
        print("ERROR: crm.csv has no 'id' column", file=sys.stderr)
        return 1

    taken = {r.get("id", "").strip() for r in rows if (r.get("id") or "").strip()}
    assigned = 0
    for r in rows:
        if (r.get("id") or "").strip():
            continue
        base = slugify(r.get("name", ""))
        if not base:
            base = "contact"
        candidate = base
        if candidate in taken:
            org = slugify(r.get("org", ""))
            if org:
                candidate = f"{base}-{org}"[:60]
        n = 2
        while candidate in taken:
            candidate = f"{base}-{n}"
            n += 1
        r["id"] = candidate
        taken.add(candidate)
        assigned += 1

    if assigned == 0:
        print("assign-ids: all rows already have ids; nothing to do")
        return 0

    if args.dry_run:
        print(f"assign-ids: would assign {assigned} ids (dry run)")
        return 0

    tmp = csv_path.with_suffix(".csv.ids-tmp")
    try:
        with tmp.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=fieldnames, lineterminator="\n", extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(rows)
        with tmp.open(encoding="utf-8-sig", newline="") as f:
            written = sum(1 for _ in csv.DictReader(f))
        if written != len(rows):
            print(
                f"ERROR: post-write row count mismatch ({written} != {len(rows)}); aborting",
                file=sys.stderr,
            )
            return 1
        os.replace(tmp, csv_path)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)

    print(f"assign-ids: assigned {assigned} ids to {csv_path} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
