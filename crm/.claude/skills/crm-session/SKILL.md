# crm-session

Load CRM context at the start of any session that touches contacts or pipeline.

## When to use

Invoke at session start when the user wants to add, update, or find a contact, review open next actions, or understand where things stand with a specific person.

## What to load

1. Read `crm.csv` — scan all rows; build a mental model. Don't print the raw CSV.
2. Note contacts with `next_action` set and `owner` set — these are open worklist items.
3. Note contacts with health ⚠️ or ❄️, or `last_signal` blank or > 30 days ago — may need attention.

## Working patterns

**Adding a contact:**
1. Edit `crm.csv` — append a new row with all known fields.
2. Run `python3 automation/assign-ids.py` to assign a stable id.
3. Run `python3 build-crm.py` to regenerate CRM.md.
4. Commit both files.

**Updating a contact:**
1. Find the row by `id` or `name`.
2. Update fields — follow the three-slot rules in CLAUDE.md.
3. Run `python3 build-crm.py`.
4. Commit.

**Finding information:**
- Search `crm.csv` by name, org, or owner.
- For context on a specific person, read their `notes` field and `notes_digest`.
- For open actions, filter rows where `next_action` is non-empty.

## Three-slot rules (enforce on every edit)

- `next_action`: one imperative verb sentence, max 200 chars. Overwrite; never append.
- `last_action`: what most recently happened, max 240 chars, past tense. Overwrite.
- `notes`: append-only chronology. Never delete or truncate past entries.
- `notes_digest`: refresh whenever `notes` is substantively updated.

After any `crm.csv` edit, always run `python3 build-crm.py` before committing.
