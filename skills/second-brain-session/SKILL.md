---
name: second-brain-session
description: >-
  Loads __NAME__'s Second Brain vault into context at the start of a
  session. Use this skill at the beginning of ANY session where the user
  wants to work with their notes, wiki, or Second Brain — including
  ingesting new sources, querying information, linting the wiki, updating
  entities, or extracting actions. Also trigger when the user mentions
  "brain", "vault", "second brain", "wiki", "ingest", or asks about
  entities, notes, or open threads that likely live in the vault.
---

# Second Brain — session start

Load enough of the vault to work effectively, without reading everything.

## Vault location

```
VAULT=__VAULT__
```

## What to load

1. `$VAULT/README.md` — the vault's own map (domains, conventions).
2. The most recent 2-3 files in `$VAULT/Daily Reviews/` — recent context on
   what's active right now.
3. `$VAULT/wiki/` directory listing (not file contents) — so you know what
   domains and notes exist before deciding what to open.
4. Anything in `$VAULT/raw/` that hasn't been triaged yet — flag it to the
   user rather than silently ignoring it; an inbox that nobody looks at
   defeats the point of having one.

Don't eagerly read every note in `wiki/` — open specific notes only once
the task at hand tells you which domain or entity is relevant.

## Working in the vault

- **Ingesting a new source** (a link, a document, a transcript): read it,
  extract what's worth keeping, and either add it to the right `wiki/`
  note (creating one if the domain doesn't have one yet) or drop it in
  `raw/` if it needs a closer look later. Link related notes as you go
  (`[[wikilink]]` syntax works in most Markdown vault apps).
- **Querying**: search `wiki/` and recent `Daily Reviews/` for the answer
  before saying you don't know — the vault is often the actual source of
  truth for questions about the user's own life/work.
- **Linting**: check for orphaned notes (nothing links to them), duplicate
  entities under slightly different names, and stale open threads in
  `Daily Reviews/` that never got closed out.
- Never write outside `$VAULT` when the task is "update my notes" — a
  vault edit should land in the vault, not in this repo.
