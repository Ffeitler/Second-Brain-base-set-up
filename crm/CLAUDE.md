# CRM Starter — Operator Guide

`crm.csv` is the source of record. `CRM.md` is generated output — never hand-edit it.

## Quick start

1. Edit `crm.csv` to add or update contacts.
2. Run `python3 build-crm.py` to regenerate `CRM.md`.
3. Commit both files together.

## Day-to-day prompt

> "Update the CRM — [add / update / find …] — then regenerate CRM.md."

Claude will edit `crm.csv`, run `build-crm.py`, and commit.

## The three slots — never merge them

Every contact row answers three distinct questions. Each has its own field.

| Slot | Field(s) | Rule |
|------|----------|------|
| **Context** | `notes_digest` | Current state of the relationship, 1–2 sentences. Slow-changing. Overwrite; don't append. |
| **Last action** | `last_action` + `last_signal` | What most recently happened. One line, max 240 chars, past tense. Overwrite on every new touch. |
| **Next action** | `next_action` + `next_action_due` + `owner` | The single next step. One imperative sentence starting with a verb, max 200 chars. Overwrite; never append. |
| **Chronology** | `notes` | Full append-only record. Never truncate. |

Rules:
1. **Never append to `next_action` or `last_action`.** Overwrite. History lives in `notes`.
2. **No journal markers** in either field — no `UPDATED / PREVIOUS / NEW <date> / ||` separators. Dates go in `last_signal` / `next_action_due`; provenance goes in `notes`.
3. **`next_action` starts with a verb** and describes exactly one step.
4. **When you update `notes`, refresh `notes_digest`** in the same edit.

## Data model — crm.csv columns

`id, name, org, owner, tier, health, last_signal, last_action, next_action, next_action_due, notes, notes_digest`

- **id**: stable unique slug — set once by `automation/assign-ids.py`, never edited. Names change; ids don't.
- **tier**: `1` = active relationship · `2` = roster / watch list
- **health**: 🟢 healthy · 🟡 watch · ⚠️ at-risk · ❄️ inactive. Auto-decays by signal age at display time: 30 days → 🟡, 60 → ⚠️, 90 → ❄️. The CSV value is never mutated.
- **owner**: who is actually responsible for the relationship — not who was CC'd.
- **last_signal**: ISO date (YYYY-MM-DD) of the most recent meaningful touch.
- **next_action_due**: ISO date by which the next action should happen.

## Ownership rule

`owner` = who actually owns the relationship. Only attribute a `next_action` to someone genuinely responsible — not because they were copied on a thread.

## Conflict resolution (if two people edit the same row)

1. Favor the value with the newest concrete business signal (`last_signal`).
2. Never silently drop a `next_action` that has more specificity than the incoming version.
3. Merge both sides' `notes` — append both, don't drop one.
4. Regenerate after resolving.

## Automation

- `python3 automation/assign-ids.py` — assigns stable ids to any blank rows. Safe to run at any time; idempotent.
- `python3 automation/lint-next-actions.py` — reports overdue, no-owner, over-length, and journalled `next_action` fields. Never writes.
- `python3 build-crm.py` — regenerates `CRM.md` from `crm.csv`.

## Scope

This repo holds relationship data only. Do not add regulated personal data (government IDs, passport numbers, dates of birth), financial data that belongs in a secured system, or anything not visible to all repo collaborators.
