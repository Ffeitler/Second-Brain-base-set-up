# Second Brain — vault

This is a private notes vault: plain Markdown files, readable by any editor
(Obsidian, Logseq, VS Code, whatever you like — nothing here depends on a
specific app). It is **local-only** — even if this folder is a git repo for
local version history, don't push it to a public or shared remote. It's
likely to end up holding things you'd rather keep private: health notes,
financial details, relationships, unfinished thoughts.

Your automation code (the scripts that read and write this vault) lives in
a **separate** repo, so that code can be shared, backed up on GitHub, or
handed to someone else without dragging your notes along with it. See
[the LEARNINGS doc](https://github.com/Ffeitler/Second-Brain-base-set-up/blob/main/docs/LEARNINGS.md)
for why that split matters.

## Layout

| Dir | Contents |
|---|---|
| `raw/` | Inbox. Anything goes here first — a pasted link, a voice memo transcript, a stray thought — with zero triage required. |
| `wiki/` | Structured, permanent notes, organized by domain: `{{DOMAINS}}`. Filled in from `raw/` during a deliberate review step, not at capture time. |
| `Daily Reviews/` | One note per day: what came in, open threads, what to carry forward. |
| `Weekly Reviews/` | One note per week: patterns across the week's daily notes, decisions made, threads to close or promote into `wiki/`. |

## Adding your own domains

`wiki/` starts with a handful of general-purpose folders. Add more as your
own life needs them — `wiki/health/`, `wiki/travel/`, `wiki/work/`, whatever
fits. There's no schema to update elsewhere; a new folder under `wiki/` is
just a new domain.

## Capture, then structure

Don't try to file something correctly on the way in — that's the habit
that kills the impulse to write things down at all. Drop it in `raw/`.
A later pass (manual, or a Claude Code skill/scheduled job you build)
reads `raw/` and moves things into the right `wiki/` note, linking as it
goes.
