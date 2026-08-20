# What this starter kit carries over

This kit distills the structural decisions behind one specific person's
automation fleet — a self-chat bot, financial-account hooks, macOS
launchd jobs, a family-radar watcher. None of that is reusable as-is;
it's tuned to one household. What *is* reusable is the set of structural
decisions that made
the fleet maintainable instead of a pile of one-off scripts. This starter
kit extracts those decisions, generic and unopinionated about your
channels, tools, or domains. Each one exists because skipping it caused a
real problem in the source project — noted below so the "why" survives the
copy.

## 1. The vault and the tooling are two different repos, on purpose

Your notes hold private information (finances, health, relationships,
whatever you choose to track). Your automation code is just code. Conflating
them means either your notes ride along in a public/shared git history, or
your tooling can't be versioned without dragging private data with it.

**Keep them separate from day one.** The vault (`$VAULT`) is a plain
directory of Markdown files — versioned locally if you want history, but
never pushed anywhere public. The tooling (this kit, and anything you build
on top of it) is ordinary code that's safe to put on GitHub.

## 2. One environment variable, never a hardcoded path

Every script that touches your notes resolves the vault the same way:

```sh
VAULT="${VAULT:-$HOME/SecondBrain}"
```

No script bakes in *your* username, *your* disk layout, or *your* cloud
sync folder name. That's what let the source project's install script run
unmodified on a second machine — override `VAULT` once and everything else
just works. The same rule applies to anything else that's specific to you:
a phone number, an API endpoint, a notification title. Put it in one config
file with a default, never inline in a script body.

## 3. One naming rule for every recurring job

If you add scheduled automation later (a cron job, a launchd agent, a
GitHub Action), give every job **one name** used everywhere: the script
(`bin/<job>.sh`), its log file (`<job>.log`), its scheduler label
(`com.<you>.sb.<job>` on macOS, or just `<job>` in crontab -l). A job's name
should be enough to find its script, its log, and its schedule without
grepping three different naming schemes. The source project learned this the
hard way — a mid-project rename left months of dead references between the
README, the installer, and the scheduler until the naming rule was made
explicit and enforced by the installer itself (it boots out anything using
the old scheme).

## 4. A health check that verifies dependencies BEFORE something runs at 3am

A scheduled job that fails silently because a dependency went missing is
the single most common failure mode in this kind of system — you don't
find out until you notice the automation stopped working, sometimes weeks
later. `doctor.sh` exists to turn that into an upfront, loud diagnosis:
run it after any setup or config change, and it reports every missing
piece before you rely on the jobs.

## 5. An idempotent installer

Whatever `install.sh` you build should be safe to re-run: rendering
templates, chmod'ing scripts, (re)loading scheduled jobs — running it twice
in a row should reach the same end state as running it once, with no manual
cleanup step in between. This is what lets you reproduce your setup on a
new machine, or recover from a half-broken state, with one command instead
of a mental runbook.

## 6. Secrets never live in the repo

Credentials, tokens, and API keys are read from files **outside** the
tooling repo (`~/.config/...`, environment variables) and the `.gitignore`
defensively blocks common secret-shaped filenames. This is what makes it
safe for the tooling repo to be public or shared, even though it operates
on private data.

## 7. Capture first, structure later

The fastest way to lose a second brain's habit-forming loop is to force
structure at capture time — "which folder does this belong in?" is a
question that kills the impulse to write something down. The pattern that
worked: a flat `raw/` inbox that accepts anything (a pasted link, a voice
memo transcript, a stray thought) with zero triage required, and a
separate, deliberate step — a review, a nightly sweep, an explicit
`/ingest` — that reads `raw/` and files things into structured notes
(`wiki/entities/`, `wiki/concepts/`, whatever taxonomy you choose). Keeping
those two steps separate is why the source project's vault didn't accumulate
a graveyard of half-organized notes.

## 8. The review cadence is the thing that makes it a *second brain*

A folder of notes nobody revisits is just an archive. Two lightweight,
recurring review artifacts are what turn accumulation into synthesis:

- A **daily** note-of-the-day — recent captures, open threads, anything
  worth carrying into tomorrow.
- A **weekly** rollup — patterns across the week's daily notes, decisions
  made, threads to close or promote into permanent structure.

Both are cheap to generate and easy to skip if nobody's watching for the
gap — so if you automate anything first, automate the daily one; the
weekly one is more valuable done by hand while you're new to the system.

---

None of the above requires macOS, or any other specific platform or tool.
Everything in this kit implements these eight ideas with the minimum
scaffolding needed to be useful, and nothing else. Add your own channels,
domains, and scheduled jobs on top — that's the customization surface this
kit is meant to leave open.
