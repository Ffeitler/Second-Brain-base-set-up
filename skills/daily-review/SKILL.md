---
name: daily-review
description: >-
  Generates or updates today's Daily Review note in __NAME__'s Second Brain
  vault — a rollup of what came in today, open threads, and what to carry
  forward. Use when the user asks for their daily review, a summary of
  today, or invokes /daily-review.
---

# Daily review

## Vault location

```
VAULT=__VAULT__
FILE="$VAULT/Daily Reviews/$(date +%Y-%m-%d).md"
```

## What goes in it

1. **Captured today** — summarize anything added to `raw/` today (by file
   mtime) and anything the `raw-capture` skill saved during today's
   sessions.
2. **Open threads** — carry forward unresolved items from yesterday's
   review that are still open; drop ones that got resolved.
3. **Worth revisiting** — anything from today's conversations that's a
   candidate for promotion into `wiki/` (a new entity, a concept worth its
   own note) but hasn't been filed yet.

Keep it short — a working note, not an essay. If the file already exists
for today, update it rather than starting over; don't discard what's
already there.

## Format

```markdown
# Daily Review — YYYY-MM-DD

## Captured today
- ...

## Open threads
- [ ] ...

## Worth revisiting
- ...
```

If genuinely nothing happened today, write a one-line note saying so
rather than skipping the file — a missing day is indistinguishable from a
forgotten one when you look back later.
