#!/usr/bin/env python3
"""
build-crm.py — regenerate CRM.md and CRM.html from crm.csv.

Edit crm.csv, then run:
    python3 build-crm.py

Produces CRM.md (Markdown table) and CRM.html (interactive dashboard).
Never hand-edit either output; both are overwritten on every run.
CRM.html is generated from pipeline-ui.html — edit that template to change the UI.
"""
from __future__ import annotations

import csv
import datetime
import json
import os
import re
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "crm.csv"
OUT_MD = ROOT / "CRM.md"
OUT_HTML = ROOT / "CRM.html"
TEMPLATE = ROOT / "pipeline-ui.html"
TODAY = datetime.date.today()

NEXT_ACTION_LIMIT = 200
LAST_ACTION_LIMIT = 240
CONTEXT_NOTES_MIN = 100

HEALTH_NORMALIZE = {"??": "—", "": "—"}
_HEALTH_DECAY_RULES = [
    (90, {"🟢", "🟡", "⚠️"}, "❄️"),
    (60, {"🟢", "🟡"}, "⚠️"),
    (30, {"🟢"}, "🟡"),
]

_ACTION_META = r"""(?:\s*(?:\([^)]{0,60}\)
                      |\[[^\]]{0,240}\]
                      |\d{1,2}/\d{1,2}(?:/\d{2,4})?
                      |~?\d{1,2}:\d{2}(?:\s*[-–]\s*~?\d{1,2}:\d{2})?
                      |ET|UTC|GMT))*"""

_ACTION_LOG_MARKER = re.compile(
    r"""(?:^|(?<=\s)|\|\|\s*)
        (?:
            (?P<label>UPDATED|UPDATE|PREVIOUS|CURRENT)\b
            (?P<meta>""" + _ACTION_META + r""")
          |
            (?P<label2>NEW)\b\s*
            (?P<date2>\d{1,2}/\d{1,2}(?:/\d{2,4})?)
            (?P<meta2>""" + _ACTION_META + r""")
          |
            (?P<label3>)(?P<date3>\d{4}-\d{2}-\d{2})
            (?P<meta3>""" + _ACTION_META + r""")
        )
        \s*:
    """,
    re.VERBOSE,
)
_ACTION_DATE = re.compile(r"\d{1,2}/\d{1,2}(?:/\d{2,4})?")
_ACTION_PROVENANCE = re.compile(
    r"^\s*(?:\d{1,2}/\d{1,2}(?:/\d{2,4})?\s*)?"
    r"(?:\d{1,2}:\d{2}(?:-\d{1,2}:\d{2})?\s*(?:ET|UTC)?\s*)?"
    r"(?:\[[^\]]{0,160}\]\s*)?"
    r":?\s*"
)
_DUE_DATE_RE = re.compile(
    r"(?:by|before|deadline[:\s]|due[:\s]|until)\s*(20\d{2}-\d{2}-\d{2})",
    re.I,
)


def txt(v):
    return (v or "").strip()


def days_since(s):
    try:
        d = datetime.date.fromisoformat(txt(s)[:10])
        return (TODAY - d).days
    except Exception:
        return None


def normalize_health(raw):
    v = txt(raw)
    return HEALTH_NORMALIZE.get(v, v) if v in HEALTH_NORMALIZE or not v else v


def effective_health(raw, dsince):
    """Health with time-based auto-decay for display (never mutates the CSV).

    30 days no signal: 🟢→🟡  ·  60 days: +🟡→⚠️  ·  90 days: +⚠️→❄️
    """
    h = normalize_health(raw)
    if dsince is None:
        return h
    for threshold, candidates, result in _HEALTH_DECAY_RULES:
        if dsince >= threshold and h in candidates:
            return result
    return h


def extract_due_date(text):
    m = _DUE_DATE_RE.search(txt(text))
    return m.group(1) if m else ""


def context_state(row):
    """Data-completeness score: full / partial / thin."""
    has_owner = bool(txt(row.get("owner")))
    has_contact = bool(txt(row.get("email")) or txt(row.get("phone")))
    has_affiliation = bool(txt(row.get("org")))
    identity = int(has_owner) + int(has_contact) + int(has_affiliation)
    has_narrative = len(txt(row.get("notes"))) >= CONTEXT_NOTES_MIN
    if identity == 3 and has_narrative:
        state = "full"
    elif identity <= 1 and not has_narrative:
        state = "thin"
    else:
        state = "partial"
    missing = []
    if not has_owner:
        missing.append("owner")
    if not has_contact:
        missing.append("email/phone")
    if not has_affiliation:
        missing.append("org")
    if not has_narrative:
        missing.append("notes")
    return {"state": state, "identity": identity, "narrative": has_narrative, "missing": missing}


def split_action_log(raw):
    """Split a journalled action field into dated segments, newest first."""
    raw = txt(raw)
    if not raw:
        return []
    marks = list(_ACTION_LOG_MARKER.finditer(raw))
    if not marks:
        return [{"label": "", "date": "", "text": raw.strip()}]
    segments = []
    head = raw[:marks[0].start()].strip(" |\t\n")
    if head:
        segments.append({"label": "", "date": "", "text": head})
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(raw)
        body = raw[m.end():end].strip(" |\t\n")
        if body:
            label = (m.group("label") or m.group("label2") or "").upper() or "DATED"
            found = _ACTION_DATE.search(m.group("meta") or "") if m.group("label") else None
            segments.append({
                "label": label,
                "date": (found.group(0) if found else (m.group("date2") or m.group("date3") or "")),
                "text": body,
            })
    fresh = [s for s in segments if s["label"] in {"UPDATED", "UPDATE", "CURRENT"}]
    if fresh:
        segments = fresh[:1] + [s for s in segments if s is not fresh[0]]
    else:
        segments = list(reversed(segments))
    return segments


def clean_action_line(text, limit=200):
    """Reduce one action segment to a single clean display line."""
    s = txt(text)
    if not s:
        return ""
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"^\s*[-*•]\s+", "", s)
    s = _ACTION_LOG_MARKER.sub(" ", s)
    keep = ""
    lead = re.match(r"\s*(\[[^\]]{0,160}\])\s*", s)
    if lead and not re.match(r"\s*\[\s*(?:Outlook|Teams|Email|Mail|WhatsApp)", s, re.I):
        keep, s = lead.group(1) + " ", s[lead.end():]
    s = _ACTION_PROVENANCE.sub("", s)
    s = keep + s
    s = re.sub(r"\s*\|\|\s*", " · ", s)
    s = re.sub(r"\s+", " ", s).strip(" ·-–—:;")
    if len(s) <= limit:
        return s
    window = s[:limit]
    cut = max(window.rfind(". "), window.rfind("; "))
    if cut >= int(limit * 0.5):
        return window[:cut + 1].strip()
    cut = window.rfind(" ")
    return (window[:cut] if cut > 0 else window[:limit - 1]).rstrip(" ,;:·") + "…"


def _same_action(a, b):
    sa = re.sub(r"\W+", "", txt(a)).lower()
    sb = re.sub(r"\W+", "", txt(b)).lower()
    if not sa or not sb:
        return False
    short, long_ = (sa, sb) if len(sa) <= len(sb) else (sb, sa)
    return short[:60] in long_


def action_slots(row):
    """Display-ready next/last action for one row."""
    raw_next = txt(row.get("next_action"))
    raw_last = txt(row.get("last_action"))
    next_segments = split_action_log(raw_next)
    if not raw_last and len(next_segments) > 1:
        raw_last = next_segments[0]["text"]
    next_display = clean_action_line(
        next_segments[0]["text"] if next_segments else "", NEXT_ACTION_LIMIT
    )
    last_display = clean_action_line(raw_last, LAST_ACTION_LIMIT)
    if next_display and last_display and _same_action(next_display, last_display):
        last_display = ""
    return {
        "next_action_display": next_display,
        "next_action_full": raw_next,
        "next_action_overflow": bool(raw_next and raw_next.strip() != next_display),
        "last_action_display": last_display,
        "last_action_full": raw_last,
        "last_action_overflow": bool(raw_last and raw_last.strip() != last_display),
    }


def build_teaser(row):
    """One-line context blurb: notes_digest first, then first line of notes."""
    digest = txt(row.get("notes_digest"))
    if digest:
        line = digest.strip().splitlines()[0].strip()
    else:
        src = txt(row.get("notes"))
        line = src.strip().splitlines()[0].strip() if src.strip() else ""
        line = re.sub(r"^[-*]\s+", "", line)
    if len(line) > 160:
        line = line[:157].rstrip() + "…"
    return line


def atomic_write_text(path, content, encoding="utf-8"):
    directory = os.path.dirname(os.path.abspath(path)) or "."
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp-", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding=encoding) as f:
            f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise


def load_crm():
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_markdown(rows):
    L = []
    L.append(f"# CRM — {TODAY.isoformat()}\n")

    tiers = Counter(txt(r.get("tier")) or "?" for r in rows)
    health_counts = Counter(
        effective_health(r.get("health"), days_since(r.get("last_signal")))
        for r in rows
    )
    L.append(
        f"**{len(rows)} contacts** · "
        f"tier 1: {tiers.get('1', 0)} · "
        f"tier 2+: {sum(v for k, v in tiers.items() if k != '1')}\n"
    )
    health_summary = " · ".join(
        f"{k} {v}" for k, v in sorted(health_counts.items()) if k and v
    )
    if health_summary:
        L.append(f"Health: {health_summary}\n")
    L.append("")

    tier1 = [r for r in rows if txt(r.get("tier")) == "1"]
    if tier1:
        L.append("## Active relationships (Tier 1)\n")
        L.append("| Name | Org | Owner | Health | Last signal | Next action |")
        L.append("|------|-----|-------|--------|-------------|-------------|")
        for r in sorted(tier1, key=lambda x: txt(x.get("name"))):
            dsince = days_since(r.get("last_signal"))
            health = effective_health(r.get("health"), dsince)
            slots = action_slots(r)
            L.append(
                f"| {txt(r.get('name'))} "
                f"| {txt(r.get('org'))} "
                f"| {txt(r.get('owner'))} "
                f"| {health} "
                f"| {txt(r.get('last_signal'))} "
                f"| {slots['next_action_display']} |"
            )
        L.append("")

    tier2 = [r for r in rows if txt(r.get("tier")) != "1"]
    if tier2:
        L.append("## Roster (Tier 2+)\n")
        L.append("| Name | Org | Owner | Health | Last signal | Next action |")
        L.append("|------|-----|-------|--------|-------------|-------------|")
        for r in sorted(tier2, key=lambda x: txt(x.get("name"))):
            dsince = days_since(r.get("last_signal"))
            health = effective_health(r.get("health"), dsince)
            slots = action_slots(r)
            L.append(
                f"| {txt(r.get('name'))} "
                f"| {txt(r.get('org'))} "
                f"| {txt(r.get('owner'))} "
                f"| {health} "
                f"| {txt(r.get('last_signal'))} "
                f"| {slots['next_action_display']} |"
            )
        L.append("")

    with_action = [
        r for r in rows if txt(r.get("next_action")) and txt(r.get("owner"))
    ]
    if with_action:
        L.append("## Open next actions\n")
        L.append("| Owner | Contact | Action | Due |")
        L.append("|-------|---------|--------|-----|")
        for r in sorted(with_action, key=lambda x: (txt(x.get("owner")), txt(x.get("name")))):
            slots = action_slots(r)
            due = extract_due_date(
                r.get("next_action_due") or r.get("next_action") or ""
            )
            L.append(
                f"| {txt(r.get('owner'))} "
                f"| {txt(r.get('name'))} "
                f"| {slots['next_action_display']} "
                f"| {due} |"
            )
        L.append("")

    thin = [r for r in rows if context_state(r)["state"] == "thin"]
    if thin:
        L.append(f"## Thin records ({len(thin)} contacts need more data)\n")
        for r in thin:
            cs = context_state(r)
            L.append(f"- **{txt(r.get('name'))}** — missing: {', '.join(cs['missing'])}")
        L.append("")

    return "\n".join(L)


def build_html_payload(rows):
    """Serialize CRM rows into the JSON payload embedded in CRM.html."""
    payload = []
    for r in rows:
        slots = action_slots(r)
        payload.append({
            "id":            txt(r.get("id")),
            "name":          txt(r.get("name")),
            "org":           txt(r.get("org")),
            "owner":         txt(r.get("owner")),
            "tier":          txt(r.get("tier")) or "2",
            "health":        normalize_health(r.get("health")),
            "lastSignal":    txt(r.get("last_signal")),
            "lastAction":    slots["last_action_display"],
            "nextAction":    slots["next_action_display"],
            "nextActionDue": txt(r.get("next_action_due")),
            "notes":         txt(r.get("notes")),
            "notesDigest":   txt(r.get("notes_digest")),
        })
    return payload


def build_html(rows):
    """Inject CRM data into pipeline-ui.html and return the complete HTML."""
    if not TEMPLATE.exists():
        print(f"build-crm: WARNING — {TEMPLATE} not found, skipping CRM.html")
        return None
    template = TEMPLATE.read_text(encoding="utf-8")
    payload = build_html_payload(rows)
    data_json = json.dumps(payload, ensure_ascii=False)
    html = template.replace("__CRM_DATA__", data_json)
    html = html.replace("__CRM_GENERATED__", TODAY.isoformat())
    return html


def main():
    rows = load_crm()

    md = build_markdown(rows)
    atomic_write_text(OUT_MD, md)

    html = build_html(rows)
    if html:
        atomic_write_text(OUT_HTML, html)
        print(f"build-crm: wrote {OUT_MD} and {OUT_HTML} ({len(rows)} contacts)")
    else:
        print(f"build-crm: wrote {OUT_MD} ({len(rows)} contacts)")


if __name__ == "__main__":
    main()
