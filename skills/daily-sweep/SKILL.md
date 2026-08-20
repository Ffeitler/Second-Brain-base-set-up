---
name: daily-sweep
description: >-
  Checks __NAME__'s connected email, calendar, and chat for what came in
  since the last sweep, and leaves a short summary in today's Daily Review
  note. Runs automatically once a day if a daily-sweep Routine was set up
  during onboarding, and can also be run on demand — use it whenever
  __NAME__ asks for a morning briefing, to check their email/calendar/Teams,
  or to "catch me up."
---

# Daily sweep

A lightweight morning digest: what showed up overnight/today across email,
calendar, and chat, written straight into the vault so it's there before
__NAME__ even asks. This is the one flow in this kit that runs on a
schedule by default — everything else in the vault is pull-based (they
ask, Claude answers); this one is push-based, and deliberately narrow in
scope.

## Vault location

```
VAULT=__VAULT__
FILE="$VAULT/Daily Reviews/$(date +%Y-%m-%d).md"
```

## What to check

Only check sources that are actually connected — never fail the whole
sweep because one source isn't available; skip it and say so plainly at
the end rather than silently.

1. **Email** — `outlook_email_search` (Microsoft 365 connector). Anything
   from the last ~18-24 hours that looks like it needs a response, a
   decision, or is otherwise worth surfacing — not a full inbox dump.
2. **Calendar** — `outlook_calendar_search` (Microsoft 365 connector).
   Today's meetings, and anything notable coming up in the next day or
   two (reschedules, new invites).
3. **Chat** — `chat_message_search` (Microsoft 365 connector, Teams).
   Anything that looks time-sensitive or directed at them specifically —
   not a full channel replay.
4. **Meeting transcripts** — best-effort only, and not part of the
   Microsoft 365 connector. If a separate meeting-notes connector is
   connected (Fathom, Fireflies, tldv, Otter, Granola, or similar), pull a
   short summary of any meetings from the last day. If none is connected,
   skip this silently on later runs — mention once, the first time this
   flow ever runs, that it's available if they want to connect one; don't
   nag about it every day after that.

If you're unsure what's connected, check with your connector-listing tool
(e.g. `ListConnectors`) rather than guessing or assuming a source exists.

## Writing the summary

Append (don't overwrite) a section to today's Daily Review note:

```markdown
## Morning sweep — HH:MM
- Email: ...
- Calendar: ...
- Chat: ...
- Meetings: ... (only if a transcript source was checked)

_Checked: email, calendar, chat[, meetings]. Not connected: <anything skipped>._
```

Keep each line to one or two sentences — this is a scan, not a transcript.
If genuinely nothing notable came up in a source, say so in one line
("Email: nothing that needs your attention") rather than omitting the
line — a missing section should never be mistaken for "didn't check."

If the `daily-review` skill (the on-demand full-day recap) runs later the
same day, it should build on this section, not duplicate or discard it.

## Delivering it

After writing the note, also try a push notification with a one-line
version of the summary, if your session has a notification tool available
(e.g. `PushNotification`) — best-effort. If there isn't one, the note in
the vault is the delivery, and that's sufficient on its own.

## One-time backfill (only during onboarding)

Separate from the daily version above — a single, one-time deeper look
back, not an ongoing habit. Used when `second-brain-starter` offers it
during setup (its own step for this) — never run this automatically, and
never more than once for the same person.

Same sources, same connect-before-assume rule as the daily sweep, but:
- Look back further — default to the last 1-2 weeks rather than the last
  day, unless told otherwise. Don't ask "how many days exactly," just
  pick something reasonable and say what window you used.
- Write ONE consolidated note instead of writing into daily notes:
  `$VAULT/wiki/sessions/<date>-getting-started.md`, formatted as:

```markdown
# Getting started — first look back

Backfilled on <date>, covering the last <window>.

## From email
- ...

## From your calendar
- ...

## From Teams
- ...

## From meeting transcripts
- ... (only if a transcript source was checked)

_Checked: email, calendar, chat[, meetings]. Not connected: <anything skipped>._
```

Keep it to the handful of things that actually look worth keeping, not a
full replay of two weeks of inbox — this is meant to give the vault a
running start, not become its biggest file.

## Starting contact notes from a backfill (only during onboarding)

Offered separately by `second-brain-starter`'s contact-notes step, only
after a backfill has actually run. Turns the same backfilled data into a handful
of lightweight contact notes — the seed of a personal CRM, not an
exhaustive directory.

1. From the backfilled email/calendar/chat/meeting data, identify people
   who came up more than once or clearly represent an ongoing
   relationship — a colleague, a recurring meeting attendee, a real
   back-and-forth thread. Skip one-off senders, mailing lists, automated
   notifications, and anyone you can't say anything real about.
2. For each one, create a note at `$VAULT/wiki/entities/<person-name>.md`:

```markdown
# <Name>

- **Who**: <role/company if known>
- **How you know them**: <best guess from context — colleague, client,
  recurring meeting, etc.>
- **Last contact**: <date>

## Recent interactions
- <date> — <one-line summary>
```

3. Don't create dozens of these. A handful of real, recognizable people
   is more useful than an exhaustive list of everyone who ever emailed
   them — if in doubt, leave someone out rather than force a thin note.

## Keeping contact notes current (every sweep, if any exist)

If `$VAULT/wiki/entities/` already has notes (from a backfill, or ones
the person created themselves), check whether anyone from today's sweep
matches one. If so, append a line to that person's "Recent interactions"
list and update "Last contact" — in addition to, not instead of, the
daily summary above. Don't create *new* entity notes during a routine
daily sweep, only update existing ones; growing the contact list is an
onboarding-time offer, not something that should happen silently.

## Setting this up (only needed once)

This flow only runs when something triggers it — either someone asking
for it directly, or a Routine (a scheduled trigger) firing once a day. To
set up the schedule, create a Routine (your platform's tool for this is
usually named something like `create_trigger`) whose prompt tells the
fired session to run this skill. See the `second-brain-starter` skill's
optional step for the exact flow used during onboarding — the same steps
work to set this up later if someone skips it at first and wants it after
the fact.
