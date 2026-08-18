---
name: raw-capture
description: >-
  Saves note-worthy snippets, facts, decisions, or insights directly to
  __NAME__'s Second Brain vault's raw/ folder — no explicit "save this"
  required. Trigger this proactively whenever something in the conversation
  looks worth keeping for later (a researched conclusion, a decision, a
  useful comparison, a recommendation, a fact the user reacted to) — not
  just when they say "save to my vault" or "add to my notes." Skip it for
  pure small talk or routine tool output with no standalone informational
  value.
---

# Raw capture

A lightweight, low-friction capture step — distinct from a full ingest or
wiki update, which is a separate, deliberate pass (see the
`second-brain-session` skill). The point of `raw/` is that nothing has to
be filed correctly to be saved; filing happens later.

## Vault location

```
VAULT=__VAULT__
```

## When to capture

Save something to `raw/` when it's the kind of thing the user would be
annoyed to have lost:

- A conclusion reached after research or analysis, especially if it took
  real back-and-forth to get to.
- A decision made in conversation ("let's go with X", "we decided not to Y").
- A fact the user reacted to, corrected, or confirmed.
- A recommendation or comparison worth referencing again.
- Something the user explicitly says to remember, even in passing.

**Don't** capture: routine tool output with no independent value, small
talk, or anything that's just restating what's already in the vault.

## How to capture

Append a new file to `$VAULT/raw/`, named `YYYY-MM-DD-HHmm-<short-slug>.md`,
containing:

```markdown
# <one-line summary>

<the content — a few sentences to a short paragraph, plus enough context
that it makes sense read cold weeks later>

---
captured: <ISO timestamp>
source: <conversation topic / session, if useful>
```

Don't ask permission first — this is meant to be invisible, low-friction
capture. If you're unsure whether something clears the bar, err toward
capturing; an unused note in `raw/` costs nothing, a lost insight does.
