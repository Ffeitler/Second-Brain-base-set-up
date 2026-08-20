#!/usr/bin/env bash
# ============================================================
# bin/example-flow.sh — template for a scheduled job.
#
# Copy this file to give a new job the shared plumbing (vault resolution,
# logging, single-instance lock) for free. Rename the copy to
# bin/<your-job-name>.sh and use that SAME name for its log file and its
# scheduler label — see https://github.com/Ffeitler/Second-Brain-base-set-up/blob/main/docs/LEARNINGS.md #3 for why that
# one-name rule matters once you have more than a couple of jobs.
#
# This one just logs that it ran and exits — replace the body with
# whatever the job is actually for.
# ============================================================
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$REPO/lib/common.sh"

FLOW="example-flow"
SB_LOG_FILE="$VAULT/Daily Reviews/logs/$FLOW.log"
mkdir -p "$(dirname "$SB_LOG_FILE")"

STATE_DIR="$HOME/.local/state/second-brain/$FLOW"
mkdir -p "$STATE_DIR"
sb_lock "$STATE_DIR/.lockdir" || { sb_log "already running, skipping"; exit 0; }

sb_log "$FLOW: started"

# --- do the job's actual work here ---

sb_log "$FLOW: done"
