---
name: weekly-review
description: >-
  Generates __NAME__'s Weekly Review note in the Second Brain vault — a
  rollup of patterns across the week's Daily Reviews, decisions made, and
  threads to close or promote into permanent wiki notes. Use when the user
  asks for their weekly review, a summary of the week, or invokes
  /weekly-review.
---

# Weekly review

This is the highest-leverage regular habit in a second brain — daily
capture is cheap and easy to automate, but the weekly pass is where
scattered notes turn into synthesis. It's worth doing by hand (or
carefully, with an agent) rather than fully automating early on.

## Vault location

```
VAULT=__VAULT__
FILE="$VAULT/Weekly Reviews/$(date +%G-W%V).md"
```

Read all of `$VAULT/Daily Reviews/` for the current ISO week before
writing anything.

## What goes in it

1. **Patterns** — anything that showed up more than once across the
   week's daily reviews (a recurring open thread, a theme across several
   captures).
2. **Decisions made** — pull together anything the week's notes recorded
   as decided, in one place.
3. **Close or promote** — for each open thread still carried from the
   daily reviews: either it's resolved (close it out, don't carry it into
   next week), or it's substantial enough to become its own permanent
   `wiki/` note (create it, and say so in the review).
4. **Next week** — anything explicitly deferred to next week.

## Format

```markdown
# Weekly Review — YYYY-WNN

## Patterns
- ...

## Decisions made
- ...

## Promoted to wiki
- [[note-name]] — created from this week's <thread>

## Carried to next week
- [ ] ...
```
