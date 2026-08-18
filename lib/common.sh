#!/usr/bin/env bash
# ============================================================
# lib/common.sh — shared helpers for your second-brain automation jobs.
#
# Source near the top of a job script:
#     source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"
#
# Then, before using the helpers, you may set:
#     SB_LOG_FILE      — where sb_log appends (default: stderr)
#     SB_NOTIFY_TITLE  — notification title (default: "Second Brain")
#
# Generic on purpose: no channel-specific senders (WhatsApp/Slack/etc) are
# baked in here — add your own alongside sb_notify once you know which
# channel you actually want. See https://github.com/Ffeitler/Second-Brain-base-set-up/blob/main/docs/LEARNINGS.md.
# ============================================================

SB_REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Env vars exported before launch always win. Per-machine secrets/overrides
# go in config/second-brain.local.env (gitignored) — sourced after the
# tracked defaults so it can override them.
[ -f "$SB_REPO/config/second-brain.env" ] && source "$SB_REPO/config/second-brain.env"
[ -f "$SB_REPO/config/second-brain.local.env" ] && source "$SB_REPO/config/second-brain.local.env"

# The one contract every script shares — see LEARNINGS.md #2.
: "${VAULT:=$HOME/SecondBrain}"

# Schedulers (launchd, systemd, cron) often start jobs with a minimal PATH.
# Prepend common tool locations so things like `python3`, `git`, `claude`
# still resolve without every job re-deriving this.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

# Append a timestamped line to SB_LOG_FILE (falls back to stderr if unset).
sb_log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') $1" >> "${SB_LOG_FILE:-/dev/stderr}"
}

# Best-effort desktop notification. No-ops quietly on platforms without a
# notifier so the same script runs unmodified on macOS and Linux.
sb_notify() {
    local title="${SB_NOTIFY_TITLE:-Second Brain}" msg="$1"
    if command -v osascript >/dev/null 2>&1; then
        osascript -e "display notification \"$msg\" with title \"$title\"" 2>/dev/null || true
    elif command -v notify-send >/dev/null 2>&1; then
        notify-send "$title" "$msg" 2>/dev/null || true
    fi
}

# Single-instance guard. Usage:  sb_lock "$STATE_DIR/.job.lockdir" || exit 0
# Acquires the lock by atomically creating a dir (recording $$ inside) and
# registers an EXIT trap to release it. Returns non-zero (without setting a
# trap) if already held by a LIVE process.
#
# Stale-lock self-healing: the EXIT trap never fires on SIGKILL, a crash, or
# power loss. A lock whose recorded owner PID is dead (or missing) is
# treated as broken and re-acquired, so one crashed run can't wedge every
# future run of the job silently forever.
sb_lock() {
    local dir="$1" owner
    if ! mkdir "$dir" 2>/dev/null; then
        owner=$(cat "$dir/pid" 2>/dev/null)
        if [ -n "$owner" ] && kill -0 "$owner" 2>/dev/null; then
            return 1
        fi
        rm -rf "$dir" 2>/dev/null
        mkdir "$dir" 2>/dev/null || return 1
    fi
    echo $$ > "$dir/pid"
    trap 'rm -rf "'"$dir"'" 2>/dev/null' EXIT
    return 0
}

# Load a Claude Code OAuth token into CLAUDE_CODE_OAUTH_TOKEN if present.
# Only relevant if a job shells out to `claude -p`; harmless no-op otherwise.
sb_load_token() {
    local f="${1:-$HOME/.claude/scheduled-tasks/.oauth-token}"
    [ -f "$f" ] && export CLAUDE_CODE_OAUTH_TOKEN="$(tr -d '\r\n' < "$f")"
    return 0
}
