# Second Brain — starter kit (technical reference)

This is the developer-facing reference for this project. If you're setting
this up for a non-technical person, point them at the main
[`README.md`](../README.md) instead — it walks them through the exact same
thing conversationally through Claude, with no terminal required.

A generic, from-scratch version of the patterns that make a real personal
automation fleet work — extracted so anyone can bootstrap their own private
notes vault plus a small automation repo, without inheriting a single
WhatsApp number, E*TRADE hook, or macOS-specific job. Read
[`docs/LEARNINGS.md`](LEARNINGS.md) first — it explains *why* each piece
exists, not just what it does.

## Quickstart

```sh
git clone https://github.com/Ffeitler/Second-Brain-base-set-up.git
cd Second-Brain-base-set-up
./init.sh
```

Prompts for a few paths, then creates:

- **A private notes vault** (`raw/` inbox, `wiki/` structured notes,
  `Daily Reviews/`, `Weekly Reviews/`) — plain Markdown, works with
  Obsidian, Logseq, or any editor. Local-only: never push it anywhere.
- **A small automation repo** (`lib/common.sh`, `doctor.sh`,
  `bin/example-flow.sh`, `.claude/skills/`) — safe to put on GitHub,
  because it holds no private data, only code.

Non-interactive (accepts every default, or whatever you set via env vars):

```sh
SB_NONINTERACTIVE=1 SB_VAULT_DIR=~/Notes SB_REPO_DIR=~/notes-automation ./init.sh
```

Re-running is safe — `init.sh` never overwrites a file or directory that
already exists. On Windows, run it from Git Bash or WSL — it won't run
directly in PowerShell or cmd.exe.

## What you get, and what you don't

You get: the vault/tooling split, the `$VAULT` contract, a health-check
script, an idempotent-by-construction layout, and four Claude Code skills
(`second-brain-session`, `raw-capture`, `daily-review`, `weekly-review`)
that operate on your vault from day one.

You don't get: any scheduled jobs, bots, or channel integrations — those
are specific to how *you* want to interact with your own second brain.
`bin/example-flow.sh` is a template for adding your own once you know what
you want (see `docs/LEARNINGS.md` #3 for the naming convention worth
following once you have more than one).

## Layout of this kit

| Path | Becomes |
|---|---|
| `init.sh` | The bootstrap script — run this |
| `docs/LEARNINGS.md` | Why the structure looks like this |
| `vault-template/` | Copied into the new vault as its `README.md` |
| `lib/`, `doctor.sh`, `config/`, `bin/` | Copied into the new automation repo |
| `skills/*/SKILL.md` | Copied into the new automation repo's `.claude/skills/` |
| `.claude/skills/second-brain-starter/` | The non-technical onboarding script Claude follows when someone asks it to "set up my second brain" from this project directly (not copied anywhere — it operates on *this* project) |

## Customizing further

- **More wiki domains**: answer the "extra domains" prompt, or just
  `mkdir` a new folder under `wiki/` any time — no schema to update.
- **A different review cadence**: edit `skills/daily-review` /
  `weekly-review` before running `init.sh`, or after, in the generated repo.
- **Scheduled automation**: copy `bin/example-flow.sh`, write the job, wire
  it into cron/launchd/systemd/a CI schedule — whatever your platform gives
  you. `doctor.sh` already checks for `launchctl`/`crontab` on PATH.
- **A different capture channel** (chat bot, email, voice memos, whatever):
  add a sender alongside `sb_notify` in `lib/common.sh` once you've picked
  one — deliberately not decided for you here.
