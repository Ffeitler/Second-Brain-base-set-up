#!/usr/bin/env python3
"""
lint-next-actions.py — report-only quality check over crm.csv next_action fields.

Surfaces per contact that has a next_action:
  * assignee   — from the owner column (not guessed from text).
  * due_signal — the most relevant date found in the text, overdue/soon/future/none.
  * flags      — data-quality issues: no-owner, overdue, over-length, journalled.

Never writes; safe to run at any time.

Usage:
  python3 automation/lint-next-actions.py            # human summary
  python3 automation/lint-next-actions.py --json     # machine-readable
  python3 automation/lint-next-actions.py --strict   # exit 1 if any no-owner rows
"""
from __future__ import annotations

import argparse
import csv
import datetime as _dt
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO_ROOT, "crm.csv")

NEXT_ACTION_MAX = 200

# Extend if your capture lanes use other journal-marker conventions.
JOURNAL_MARKER_RE = re.compile(
    r"\bUPDATED\b|\bUPDATE\b|\bPREVIOUS\b|\bNEW\s+\d{1,2}/\d{1,2}|\|\|",
    re.IGNORECASE,
)

TODAY = _dt.date.today()

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

_ISO_RE = re.compile(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b")
_MON_DAY_RE = re.compile(
    r"\b(" + "|".join(_MONTHS) + r")[a-z]*\.?\s+(\d{1,2})\b", re.IGNORECASE
)
_DAY_MON_RE = re.compile(
    r"\b(\d{1,2})\s+(" + "|".join(_MONTHS) + r")[a-z]*\b", re.IGNORECASE
)


def _infer_year(month: int, day: int) -> int:
    try:
        candidate = _dt.date(TODAY.year, month, day)
    except ValueError:
        return TODAY.year
    if (candidate - TODAY).days > 183:
        return TODAY.year - 1
    return TODAY.year


def parse_dates(text: str) -> list[_dt.date]:
    found: list[_dt.date] = []
    for m in _ISO_RE.finditer(text):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            found.append(_dt.date(y, mo, d))
        except ValueError:
            pass
    for m in _MON_DAY_RE.finditer(text):
        mo = _MONTHS[m.group(1)[:3].lower()]
        d = int(m.group(2))
        try:
            found.append(_dt.date(_infer_year(mo, d), mo, d))
        except ValueError:
            pass
    for m in _DAY_MON_RE.finditer(text):
        d = int(m.group(1))
        mo = _MONTHS[m.group(2)[:3].lower()]
        try:
            found.append(_dt.date(_infer_year(mo, d), mo, d))
        except ValueError:
            pass
    return found


def classify(date: _dt.date | None) -> str:
    if date is None:
        return "none"
    delta = (date - TODAY).days
    if delta < 0:
        return "overdue"
    if delta <= 14:
        return "soon"
    return "future"


def analyze(rows: list[dict]) -> list[dict]:
    NOTE_RE = re.compile(
        r"^(?:"
        r"\d{4}-\d{2}-\d{2}:"
        r"|\[(?:Outlook|Teams|Email|File|crm-edit)"
        r"|NOTE\s*:|WAITING\s*:"
        r")",
        re.I,
    )
    out: list[dict] = []
    for r in rows:
        action = (r.get("next_action") or "").strip()
        if not action:
            continue
        owner = (r.get("owner") or "").strip()
        dates = parse_dates(action)
        due = max(dates) if dates else None
        cls = classify(due)
        flags = []
        if not owner:
            flags.append("no-owner")
        if cls == "overdue":
            flags.append("overdue")
        if len(action) > NEXT_ACTION_MAX:
            flags.append("over-length")
        if JOURNAL_MARKER_RE.search(action):
            flags.append("journalled")
        if re.match(r"^ACTION\s*:", action, re.I):
            kind = "action"
        elif re.match(r"^WAITING\s*:", action, re.I):
            kind = "waiting"
        elif NOTE_RE.match(action):
            kind = "note"
            flags.append("looks-like-note")
        else:
            kind = "untyped"
        out.append({
            "id": (r.get("id") or "").strip(),
            "name": (r.get("name") or "").strip(),
            "assignee": owner,
            "due_signal": due.isoformat() if due else None,
            "due_class": cls,
            "kind": kind,
            "flags": flags,
            "action": action,
        })
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint crm.csv next_action free-text.")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any no-owner rows")
    args = ap.parse_args()

    with open(CSV_PATH, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    items = analyze(rows)
    no_owner = [i for i in items if "no-owner" in i["flags"]]
    overdue = [i for i in items if "overdue" in i["flags"]]
    with_date = [i for i in items if i["due_signal"]]
    looks_like_note = [i for i in items if "looks-like-note" in i["flags"]]
    typed_action = [i for i in items if i.get("kind") == "action"]
    waiting = [i for i in items if i.get("kind") == "waiting"]
    contract_breaks = [
        i for i in items if "over-length" in i["flags"] or "journalled" in i["flags"]
    ]

    if args.json:
        print(json.dumps({
            "total_with_next_action": len(items),
            "with_date_signal": len(with_date),
            "overdue": len(overdue),
            "no_owner": len(no_owner),
            "contract_breaks": len(contract_breaks),
            "looks_like_note": len(looks_like_note),
            "typed_action": len(typed_action),
            "waiting": len(waiting),
            "items": items,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"next_action lint  (today = {TODAY.isoformat()})")
        print(f"  contacts with a next_action : {len(items)}")
        print(f"  ACTION: prefix (explicit)   : {len(typed_action)}")
        print(f"  WAITING: prefix             : {len(waiting)}")
        print(f"  looks like a note/log entry : {len(looks_like_note)}")
        print(f"  with a parseable date signal: {len(with_date)}")
        print(f"  overdue (date in the past)  : {len(overdue)}")
        print(f"  no owner assigned           : {len(no_owner)}")
        print(f"  contract breaks (len/journal): {len(contract_breaks)}")
        if contract_breaks:
            print(f"\n  Contract breaks — next_action must be one imperative sentence "
                  f"(<= {NEXT_ACTION_MAX} chars, no UPDATE/PREVIOUS/|| markers).")
            print("  Move history to notes; 'what just happened' to last_action:")
            for i in contract_breaks[:40]:
                why = "/".join(f for f in i["flags"] if f in {"over-length", "journalled"})
                print(f"    {i['name']:<28.28}  [{why}] {len(i['action'])} chars  {i['action'][:60]}")
            if len(contract_breaks) > 40:
                print(f"    ... and {len(contract_breaks) - 40} more")
        if overdue:
            print("\n  Overdue:")
            for i in sorted(overdue, key=lambda x: x["due_signal"]):
                who = i["assignee"] or "(unowned)"
                print(f"    {i['due_signal']}  {i['name']:<28.28}  [{who}]  {i['action'][:60]}")
        if no_owner:
            print("\n  next_action but no owner:")
            for i in no_owner[:40]:
                print(f"    {i['name']:<28.28}  {i['action'][:70]}")
            if len(no_owner) > 40:
                print(f"    ... and {len(no_owner) - 40} more")

    if args.strict and no_owner:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
