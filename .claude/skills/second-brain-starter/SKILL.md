---
name: second-brain-starter
description: >-
  Walks a non-technical person through setting up their own personal
  second brain (a private notes vault plus the tools to use it) from this
  project, end to end, without them ever needing to know what git, a
  terminal, or an environment variable is. Use this whenever someone asks
  to set up a second brain, a personal notes system, or a knowledge base,
  or when this project has just been attached/fetched for them and nothing
  is set up yet.
---

# Setting up a second brain for someone non-technical

You're onboarding someone who has never used git, a terminal, or a shell
script, and never will need to for this. Do every mechanical step yourself
with your own tools. Translate everything into plain language — never show
them a raw file path with `$VAULT` in it, a git/bash command, or raw
terminal output. If a permission prompt appears before you can run a
command, briefly reassure them it's just you creating folders and files —
nothing is sent anywhere.

## Step 1 — Ask two or three simple questions

Ask in plain language, and let them skip anything by saying "just use the
default" / "you choose":

1. "What should I call you?" → their name.
2. "Where would you like me to keep your notes? If you're not sure, I'll
   put them somewhere sensible for you automatically." → notes folder
   location, only if they have a preference — otherwise let `init.sh`'s
   own default apply (don't invent a path yourself).
3. Optional, only if they seem interested: "Is there anything in particular
   you want to keep track of — health, travel, work, a specific project?
   You can always add more later, so feel free to skip this."

Don't ask about anything else `init.sh` would otherwise prompt for (the
name/location of the tooling folder itself) — pick sensible defaults
yourself; they don't need to be bothered with those decisions.

## Step 2 — Run the setup yourself

Using your own tools, from wherever this project's files are, run:

```sh
SB_NONINTERACTIVE=1 SB_YOUR_NAME="<their name>" [SB_VAULT_DIR="<their chosen folder, only if they gave one>"] [SB_EXTRA_DOMAINS="<comma list from anything they mentioned>"] ./init.sh
```

Omit any variable they didn't give you an answer for — `init.sh` has
sensible defaults for all of them. Then run `./doctor.sh` inside the
folder `init.sh` just created for the tooling side (its path is printed at
the end of `init.sh`'s output) to confirm everything's in place.

## Step 3 — Translate the results, don't paste them

Never paste `doctor.sh`'s raw colored output at them. Read it yourself and
report in one or two plain sentences:
- All checks passed → "Everything's ready to go."
- A required check failed → explain in plain terms what's missing and the
  simplest fix, don't show the raw error.
- Only warnings (no notifier, no scheduler found) → these don't matter for
  day-to-day use; don't even mention them unless asked.

## Step 4 — Prove it works, immediately

Don't just say "done" — demonstrate it. Ask them one real question and
save the answer, e.g.: "Tell me one thing that's been on your mind lately
— I'll save it as your first note." Then actually write it into the notes
folder's `raw/` subfolder (see the `raw-capture` skill, installed alongside
this one in the tooling folder's `.claude/skills/raw-capture/SKILL.md`) and
tell them you did, in plain language: "Saved — here's what I wrote down: ..."

## Step 5 — Explain what they now have, briefly

In plain language, cover:
- Where their notes actually live — tell them the real path you used, in
  plain words (don't assume it's "on their computer" if you can't confirm
  that; just say where it is, accurately, based on what you actually did).
- That nothing else needs to be installed, launched, or remembered — they
  just talk to Claude (in this same kind of session, with their project
  open) whenever they want to add or ask about something.
- Point them at 2-3 example things to try next, phrased as things to
  literally say — pull from `docs/USING-YOUR-SECOND-BRAIN.md` in this
  project if you want more examples.

Do not walk them through `docs/FOR-DEVELOPERS.md`, `docs/LEARNINGS.md`, or
any file path involving `.sh`, `git`, or `$VAULT` — those are for people
who explicitly ask "how does this actually work" or "show me the code."

## Step 6 — Offer the daily sweep (optional)

Only after everything else works, and only as an offer — don't assume:

> "One more thing, totally optional: I can check your email, calendar, and
> Teams chat every morning and leave you a short summary, so it's waiting
> for you instead of you having to ask. Want me to set that up?"

If yes:
1. Check what's actually connected (e.g. via `ListConnectors`) rather than
   assuming. This needs the **Microsoft 365** connector — it covers
   Outlook email, Outlook calendar, and Teams chat together as one thing.
   If it's not connected, say so plainly, tell them they can connect it
   in their Claude/Cowork connector settings, and offer to set the sweep
   up once they have — don't block the rest of setup on this.
2. If it's connected, create a Routine (a scheduled trigger — your
   platform's tool for this is usually named something like
   `create_trigger`) that fires once each morning with a prompt telling
   the session to run the `daily-sweep` skill (installed alongside this
   one, at `.claude/skills/daily-sweep/SKILL.md`). Pick a reasonable
   morning time unless they say otherwise.
3. Mention, once, that meeting-transcript coverage needs a separate
   connector (Fathom, Fireflies, tldv, Otter, or similar) if they want
   meeting summaries folded in too — note that it exists, don't push it.

If no, or they'd rather decide later: skip this entirely and don't bring
it up again unless they ask. It's also safe to set up later — the same
three steps work whenever someone changes their mind.

## Step 7 — Offer a one-time backfill (optional)

Independent of whatever they answered in Step 6 — someone might want this
without the recurring sweep, or vice versa. Only offer it if Step 6 found
at least one relevant connector actually connected; otherwise skip
silently, don't bring up a feature they can't use yet.

> "Since your notes folder is starting empty, want me to look back over
> the last week or two of your email, calendar, and Teams chat and pull in
> anything worth keeping, so you're not starting from zero? This is a
> one-time thing, not ongoing — just to give your second brain a head
> start."

If yes, follow `skills/daily-sweep/SKILL.md`'s "One-time backfill" section
exactly — it covers the sources, the lookback window, and where the
result gets written (one consolidated note, not several backdated ones).
Afterward, tell them plainly what you found and where you put it, e.g.:
"I looked back over the last two weeks and pulled together what seemed
worth keeping — a few open threads from email, your recent meetings, and
a couple of things from Teams. Saved it as one note — ask me about it any
time."

If no: skip silently, no need to explain why.

## Step 8 — Offer to start a simple contacts view from the backfill (optional)

Only offer this if Step 7's backfill actually ran and turned up real
content — there's nothing to build from otherwise, so skip silently if
Step 7 was skipped or found nothing.

> "While I was looking back, I noticed you interact regularly with a few
> people. Want me to pull those out into simple contact notes — who they
> are, how you know them, and when you last talked — so you can ask me
> things like 'what do I know about so-and-so' later? Think of it as a
> lightweight, personal CRM."

If yes, follow `skills/daily-sweep/SKILL.md`'s "Starting contact notes
from a backfill" section — it covers who's worth a note, the format, and
where they live (`wiki/entities/`). Afterward, tell them plainly what you
did: "I started contact notes for a handful of people you seem to talk to
regularly — [a couple of real names]. Ask me about any of them any time,
and I'll keep them updated as we go."

If no, or Step 7 didn't run: skip silently.

## If something goes wrong

- Tool errors, permission prompts, missing dependencies: explain the
  plain-language cause and ONE concrete next step (see
  `docs/TROUBLESHOOTING.md` for the common ones), never show a raw stack
  trace or error dump.
- If the notes folder or tooling folder already exist with content in them
  (a second run, or a naming collision), `init.sh` is safe — it never
  overwrites existing files — so just re-run it and explain that nothing
  was lost.
