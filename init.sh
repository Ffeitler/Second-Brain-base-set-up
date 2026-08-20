#!/usr/bin/env bash
# ============================================================
# init.sh — bootstrap a personal Second Brain: a private notes vault plus
# a small, versionable automation repo to operate on it.
#
# Generic by design (see docs/LEARNINGS.md for why each piece exists).
# Nothing here hardcodes a username, a path, a phone number, or a specific
# tool — every choice below is either a prompt or an environment override.
#
# Usage:
#   ./init.sh                          interactive (prompts, Enter = default)
#   SB_NONINTERACTIVE=1 ./init.sh      accept all defaults, no prompts
#   SB_VAULT_DIR=~/Notes SB_REPO_DIR=~/notes-automation ./init.sh
#
# Safe to re-run: existing files/dirs are left alone, never overwritten.
#
# stdin without a terminal (piped, curl | bash, CI) can't be prompted, so it
# REQUIRES an explicit SB_NONINTERACTIVE=1 rather than silently guessing —
# without it, piped input is silently ignored (it isn't read as answers) and
# a naive fallback to "prompt anyway" would write to the default paths
# ($HOME/SecondBrain, $HOME/second-brain-automation) with no confirmation.
# ============================================================
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NONINTERACTIVE="${SB_NONINTERACTIVE:-0}"
if [ "$NONINTERACTIVE" != "1" ] && [ ! -t 0 ]; then
    echo "init.sh: stdin isn't a terminal, so it can't prompt interactively." >&2
    echo "Re-run with SB_NONINTERACTIVE=1 (and any SB_* overrides you want), e.g.:" >&2
    echo "  SB_NONINTERACTIVE=1 SB_VAULT_DIR=~/Notes SB_REPO_DIR=~/notes-automation ./init.sh" >&2
    exit 1
fi

ask() {  # ask <var-name> <prompt> <default>
    local __var="$1" __prompt="$2" __default="$3" __reply
    if [ -n "${!__var:-}" ]; then return; fi   # already set via env
    if [ "$NONINTERACTIVE" = "1" ]; then
        printf -v "$__var" '%s' "$__default"
        return
    fi
    read -r -p "$__prompt [$__default]: " __reply || true
    printf -v "$__var" '%s' "${__reply:-$__default}"
}

echo "── Personal Second Brain — setup ──────────────────────────"
echo "  Two things get created: a private notes vault, and a small"
echo "  automation repo that operates on it. They stay separate on"
echo "  purpose (see docs/LEARNINGS.md, item 1)."
echo

ask SB_YOUR_NAME     "Your name (used in notification titles, nothing else)" "$(id -F 2>/dev/null || whoami)"
ask SB_VAULT_DIR      "Where should your private notes vault live" "$HOME/SecondBrain"
ask SB_REPO_DIR       "Where should the automation repo live" "$HOME/second-brain-automation"
ask SB_EXTRA_DOMAINS  "Extra wiki domains, comma-separated (beyond concepts,entities,sources,sessions,diary)" ""

SB_VAULT_DIR="${SB_VAULT_DIR/#\~/$HOME}"
SB_REPO_DIR="${SB_REPO_DIR/#\~/$HOME}"

echo
echo "Creating vault at:      $SB_VAULT_DIR"
echo "Creating automation at: $SB_REPO_DIR"
echo

# ── 1. The vault ─────────────────────────────────────────────
DOMAINS="concepts entities sources sessions diary"
if [ -n "$SB_EXTRA_DOMAINS" ]; then
    DOMAINS="$DOMAINS $(echo "$SB_EXTRA_DOMAINS" | tr ',' ' ')"
fi

mkdir -p "$SB_VAULT_DIR/raw" "$SB_VAULT_DIR/Daily Reviews/logs" "$SB_VAULT_DIR/Weekly Reviews"
for d in $DOMAINS; do
    mkdir -p "$SB_VAULT_DIR/wiki/$d"
    [ -f "$SB_VAULT_DIR/wiki/$d/.gitkeep" ] || touch "$SB_VAULT_DIR/wiki/$d/.gitkeep"
done
[ -f "$SB_VAULT_DIR/raw/.gitkeep" ] || touch "$SB_VAULT_DIR/raw/.gitkeep"

if [ ! -f "$SB_VAULT_DIR/README.md" ]; then
    cp "$KIT_DIR/vault-template/README.md" "$SB_VAULT_DIR/README.md"
    sed -i.bak "s/{{DOMAINS}}/$(echo "$DOMAINS" | tr ' ' ',')/g" "$SB_VAULT_DIR/README.md" 2>/dev/null \
        || sed -i "s/{{DOMAINS}}/$(echo "$DOMAINS" | tr ' ' ',')/g" "$SB_VAULT_DIR/README.md"
    rm -f "$SB_VAULT_DIR/README.md.bak"
fi

if [ ! -d "$SB_VAULT_DIR/.git" ] && command -v git >/dev/null 2>&1; then
    git -C "$SB_VAULT_DIR" init -q
    cat > "$SB_VAULT_DIR/.gitignore" <<'EOF'
.DS_Store
EOF
    git -C "$SB_VAULT_DIR" add -A
    git -C "$SB_VAULT_DIR" commit -q -m "Bootstrap second brain vault" || true
    echo "  vault: local git repo initialized (never push this — see README.md)"
fi

# ── 2. The automation repo ───────────────────────────────────
mkdir -p "$SB_REPO_DIR"/{bin,lib,config,.claude/skills}

if [ ! -f "$SB_REPO_DIR/lib/common.sh" ]; then
    cp "$KIT_DIR/lib/common.sh" "$SB_REPO_DIR/lib/common.sh"
fi
if [ ! -f "$SB_REPO_DIR/doctor.sh" ]; then
    cp "$KIT_DIR/doctor.sh" "$SB_REPO_DIR/doctor.sh"
    chmod +x "$SB_REPO_DIR/doctor.sh"
fi
if [ ! -f "$SB_REPO_DIR/bin/example-flow.sh" ]; then
    cp "$KIT_DIR/bin/example-flow.sh" "$SB_REPO_DIR/bin/example-flow.sh"
    chmod +x "$SB_REPO_DIR/bin/example-flow.sh"
fi
if [ ! -f "$SB_REPO_DIR/config/second-brain.env" ]; then
    sed -e "s#__VAULT__#$SB_VAULT_DIR#g" -e "s#__NAME__#$SB_YOUR_NAME#g" \
        "$KIT_DIR/config/second-brain.env.example" > "$SB_REPO_DIR/config/second-brain.env"
fi
if [ ! -f "$SB_REPO_DIR/.gitignore" ]; then
    cat > "$SB_REPO_DIR/.gitignore" <<'EOF'
# Secrets — never commit. Real credentials live outside the repo.
.env
*.token
config/second-brain.local.env

# Runtime / OS noise
.DS_Store
__pycache__/
*.pyc
*.log
EOF
fi
if [ ! -f "$SB_REPO_DIR/README.md" ]; then
    cat > "$SB_REPO_DIR/README.md" <<EOF
# ${SB_YOUR_NAME}'s Second Brain — automation

If you're not a developer: you don't need to open or edit anything in
here. This folder is what Claude uses behind the scenes to work with your
notes — just keep talking to Claude the way you already have been.

The rest of this file is technical reference, generated by
[Second-Brain-base-set-up](https://github.com/Ffeitler/Second-Brain-base-set-up).
See that project's \`docs/LEARNINGS.md\` for the reasoning behind
the structure below — it's worth reading once if you're curious.

## The \`\$VAULT\` contract

No script here hardcodes a path. Every script resolves the vault via:

\`\`\`sh
VAULT="\${VAULT:-$SB_VAULT_DIR}"
\`\`\`

Override by exporting \`VAULT\` before running.

## Layout

| Dir | Contents |
|---|---|
| \`bin/\` | Your scripts — one file per job, named \`bin/<job>.sh\` |
| \`lib/common.sh\` | Shared helpers: vault resolution, logging, single-instance lock |
| \`config/second-brain.env\` | Shared defaults (tracked); \`config/second-brain.local.env\` for per-machine secrets/overrides (gitignored) |
| \`.claude/skills/\` | Claude Code skills that operate on the vault (session loader, raw capture, daily/weekly review, an optional daily email/calendar/chat sweep) |

## Getting started

\`\`\`sh
./doctor.sh              # check what's installed / missing
\`\`\`

Add jobs by copying \`bin/example-flow.sh\` — it shows the pattern (vault
resolution, logging, single-instance lock). Give each one a name and stick
to it everywhere: script, log file, scheduler label (see LEARNINGS.md #3).
EOF
fi

# Copy the generic skills in.
for skill in second-brain-session raw-capture daily-review weekly-review daily-sweep; do
    if [ ! -d "$SB_REPO_DIR/.claude/skills/$skill" ]; then
        mkdir -p "$SB_REPO_DIR/.claude/skills/$skill"
        sed -e "s#__VAULT__#$SB_VAULT_DIR#g" -e "s#__NAME__#$SB_YOUR_NAME#g" \
            "$KIT_DIR/skills/$skill/SKILL.md" > "$SB_REPO_DIR/.claude/skills/$skill/SKILL.md"
    fi
done

if [ ! -d "$SB_REPO_DIR/.git" ] && command -v git >/dev/null 2>&1; then
    git -C "$SB_REPO_DIR" init -q
    git -C "$SB_REPO_DIR" add -A
    git -C "$SB_REPO_DIR" commit -q -m "Bootstrap second-brain automation repo" || true
    echo "  automation repo: git repo initialized with a first commit"
fi

echo
echo "── Done ─────────────────────────────────────────────────────"
echo "  Vault:      $SB_VAULT_DIR"
echo "  Automation: $SB_REPO_DIR"
echo
echo "  Next steps:"
echo "    cd \"$SB_REPO_DIR\" && ./doctor.sh"
echo "    Open $SB_VAULT_DIR in your notes app of choice (Obsidian, or any"
echo "    plain-Markdown editor — nothing here requires a specific one)."
echo "    Point Claude Code at \"$SB_REPO_DIR\" to pick up the .claude/skills/."
echo "═══════════════════════════════════════════════════════════════"
