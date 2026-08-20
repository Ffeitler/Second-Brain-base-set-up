# Your Second Brain

A "second brain" is just a place where your notes, ideas, and decisions
live — instead of scattered across sticky notes, texts to yourself, and
things you meant to write down but forgot. This project sets one up for
you, with Claude as the assistant that reads and writes into it for you.

You don't need to know how to code. If you have access to **Claude
Cowork**, this takes a couple of minutes and you'll never need to open a
terminal or see a line of code.

## Set it up

1. Open Cowork.
2. Paste this message to Claude, exactly as-is:

```
Please set up a private, personal second brain for me using the project
at https://github.com/Ffeitler/Second-Brain-base-set-up — open and follow
the instructions in that project's .claude/skills/second-brain-starter/SKILL.md
file to walk me through the rest. I'm not a developer, so please handle
all the technical steps yourself, explain everything in plain language,
and don't make me use a terminal.
```

3. Answer Claude's questions — just your name, and (optionally) where
   you'd like your notes kept. If you're not sure, say so; Claude will pick
   a sensible default for you.

That's it. Claude does the rest and will explain, in plain language, what
it's about to do before doing it, and what it made afterward. It should
read the setup script itself and tell you honestly what it does, rather
than just asserting it's safe — if you want more detail than it offers,
or want to see the actual script or command before approving anything,
just ask.

## What you get

- **A private notes folder**, just plain text files, that this project
  never pushes to GitHub or anywhere shared.
- **Claude, wired up to read and write into it** — so you can just talk
  normally ("I just got back from a great trip to...", "remind me what I
  decided about...") and it keeps track for you.
- **Daily and weekly summaries**, whenever you ask for them.
- **An optional morning sweep** of your email, calendar, and Teams chat —
  Claude will offer to set this up during setup if you want it; it's the
  one thing in this project that runs on its own schedule.
- **An optional one-time backfill** — Claude can also look back over the
  last week or two of that same email/calendar/chat and pull in anything
  worth keeping, so your notes folder isn't starting completely empty.
- **An optional lightweight CRM**, seeded from that backfill — simple
  contact notes for the people you actually interact with, kept current
  by the morning sweep afterward, so you can ask "what do I know about
  [someone]" and get a real answer.

Full day-to-day usage guide → [`docs/USING-YOUR-SECOND-BRAIN.md`](docs/USING-YOUR-SECOND-BRAIN.md)

## If something goes wrong

Short answers → [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md)

## For developers

Comfortable with git and a terminal, or want to know exactly what this
does and why? → [`docs/FOR-DEVELOPERS.md`](docs/FOR-DEVELOPERS.md) and
[`docs/LEARNINGS.md`](docs/LEARNINGS.md)
