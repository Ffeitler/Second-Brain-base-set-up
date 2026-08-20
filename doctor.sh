#!/usr/bin/env bash
# ============================================================
# doctor.sh — preflight health check for your second-brain automation.
#
# A scheduled job that fails because a dependency went missing usually
# fails silently, hours or weeks before you notice. This turns that into
# an upfront, loud diagnosis — run it after setup or any config change.
#
# Usage:
#   ./doctor.sh              # run all checks, print a report
#   VAULT=/path ./doctor.sh  # check against a vault elsewhere
#
# Exit 0 = all required checks pass (warnings allowed).
# Exit 1 = at least one required dependency is missing.
# ============================================================

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$REPO/lib/common.sh" ] && source "$REPO/lib/common.sh"

RED='\033[0;31m'; YELLOW='\033[1;33m'; GREEN='\033[0;32m'; BOLD='\033[1m'; NC='\033[0m'
PASS=0; WARN=0; FAIL=0

section() { printf "\n${BOLD}%s${NC}\n" "$1"; }
ok()      { printf "  ${GREEN}✅ %s${NC}\n" "$1"; PASS=$((PASS+1)); }
warn()    { printf "  ${YELLOW}⚠️  %s${NC}\n" "$1"; WARN=$((WARN+1)); }
fail()    { printf "  ${RED}❌ %s${NC}\n" "$1"; FAIL=$((FAIL+1)); }

have() { command -v "$1" >/dev/null 2>&1; }

req_cmd() { if have "$1"; then ok "$1 on PATH"; else fail "$1 NOT found — required by $2"; fi; }
opt_cmd() { if have "$1"; then ok "$1 on PATH"; else warn "$1 not found — $2 will be skipped/degraded"; fi; }

echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"
echo -e "${BOLD}  second-brain automation — dependency doctor${NC}"
echo -e "${BOLD}  REPO=$REPO${NC}"
echo -e "${BOLD}  VAULT=${VAULT:-<unset>}${NC}"
echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"

section "[1] Core toolchain"
req_cmd bash    "every job"
req_cmd git     "vault + repo version control"
opt_cmd python3 "any job that needs more than shell text-munging"
opt_cmd claude  "Claude Code skills / any job that shells out to \`claude -p\`"

section "[2] Vault (\$VAULT)"
if [ -d "${VAULT:-}" ]; then ok "vault dir exists: $VAULT"
else fail "vault dir missing: ${VAULT:-<unset>} — set VAULT, or re-run init.sh from https://github.com/Ffeitler/Second-Brain-base-set-up"; fi
if [ -d "${VAULT:-}/raw" ]; then ok "raw/ inbox exists"
else warn "'\$VAULT/raw' missing — captures have nowhere to land"; fi
if [ -d "${VAULT:-}/wiki" ]; then ok "wiki/ exists"
else warn "'\$VAULT/wiki' missing — structured notes have nowhere to live"; fi

section "[3] Notifications"
if have osascript; then ok "osascript available (macOS notifications)"
elif have notify-send; then ok "notify-send available (Linux notifications)"
else warn "no notifier found — sb_notify will no-op silently"; fi

section "[4] Scheduler"
if have launchctl; then ok "launchd available (macOS)"
elif have crontab; then ok "cron available"
else warn "no recognized scheduler on PATH — you'll need to trigger jobs manually or via another mechanism"; fi

TOTAL=$((PASS + WARN + FAIL))
echo -e "\n${BOLD}═══════════════════════════════════════════════════${NC}"
echo -e "${BOLD}  $TOTAL checks | ${GREEN}$PASS ok${NC} | ${YELLOW}$WARN warn${NC} | ${RED}$FAIL fail${NC}"
echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"
if [ "$FAIL" -eq 0 ]; then
    echo -e "${GREEN}${BOLD}🟢 All required dependencies present.${NC}\n"
    exit 0
else
    echo -e "${RED}${BOLD}🔴 $FAIL required dependency/dependencies missing — fix before relying on jobs.${NC}\n"
    exit 1
fi
