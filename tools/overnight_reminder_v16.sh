#!/bin/bash
set -euo pipefail
PUSH_MODE=none
ROOT="${WORKTREE_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
VERSION="${REMINDER_VERSION:-v11}"
[[ "$VERSION" == v11 || "$VERSION" == v12 || "$VERSION" == v13 || "$VERSION" == v14 || "$VERSION" == v16 ]] || exit 2
export REMINDER_VERSION="$VERSION"
HANDOFF="docs/$VERSION/handoff"
LOCK="$HANDOFF/.reminder.lock"
MESSAGE="[NHAC TU DONG $VERSION] Da 60 phut. Hoan tat don vi hien tai; kiem STOP, doi chieu backlog, cap nhat docs/$VERSION/HANDOFF_$VERSION.md, commit/push theo checkpoint da duoc phep, roi tiep tuc. Tin nay khong mo them quyen."
DRY=0
ONCE=0
for arg in "$@"; do
  case "$arg" in --dry-run) DRY=1;; --once) ONCE=1;; *) printf 'Unknown argument\n' >&2; exit 2;; esac
done
if [[ "$PUSH_MODE" != none ]]; then printf 'Unverified push channel disabled\n' >&2; exit 2; fi
if [[ "$DRY" == 1 ]]; then
  printf 'DRY-RUN: inspect STOP/DONE; acquire singleton; snapshot at start and every 45 min; fixed reminder every 60 min; stop at the authorized version deadline; release own lock. No files written.\n'
  exit 0
fi
mkdir -p "$HANDOFF"
log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >> "$HANDOFF/reminder.log"; }
if [[ -e STOP || -e "$HANDOFF/DONE" ]]; then log 'STOP_OR_DONE before start'; exit 0; fi
# Atomically claim; stale files remain evidence until replaced by the sole owner.
if ! python3 - "$LOCK" "$$" <<'PY'
import os,pathlib,subprocess,sys
p=pathlib.Path(sys.argv[1]);pid=sys.argv[2];guard=p.with_name('.reminder.guard')
try:guard.mkdir()
except FileExistsError:
 print('INSTANCE_EXISTS_OR_LOCK_CONTENTION');sys.exit(3)
try:
 if p.exists():
  old=p.read_text().strip()
  if old.isdigit() and subprocess.run(['ps','-p',old],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
   print('INSTANCE_EXISTS');sys.exit(3)
  stamp=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
  p.rename(p.with_name('stale-lock-'+stamp))
 fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
 with os.fdopen(fd,'w') as f:f.write(pid+'\n')
finally:guard.rmdir()
PY
then log 'INSTANCE_EXISTS_OR_LOCK_CONTENTION'; exit 0; fi
release() {
  python3 - "$LOCK" "$$" <<'PY'
import pathlib,sys
p=pathlib.Path(sys.argv[1])
if p.exists() and p.read_text().strip()==sys.argv[2]:p.unlink()
PY
}
trap release EXIT
START=$(date +%s)
LAST_SNAPSHOT=$START
LAST_REMINDER=$START
SEQ=0
snapshot() { python3 "$SCRIPT_DIR/overnight_snapshot_v16.py"; log 'SNAPSHOT'; }
reminder() {
  SEQ=$((SEQ + 1))
  if [[ ! -e "$HANDOFF/REMINDER_DUE" ]]; then
    printf '%s %s\n%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$SEQ" "$MESSAGE" > "$HANDOFF/REMINDER_DUE"
    log "REMINDER_DUE $SEQ"
  else log "REMINDER_PENDING $SEQ"; fi
  if command -v osascript >/dev/null 2>&1; then
    osascript -e 'display notification "Kiem REMINDER_DUE va cap nhat HANDOFF; khong mo them quyen." with title "SC203"' >/dev/null 2>&1 || log 'NOTIFICATION_UNAVAILABLE'
  fi
}
log "START pid=$$ push=$PUSH_MODE"
snapshot
if [[ "$ONCE" == 1 ]]; then reminder; log 'ONCE_COMPLETE'; exit 0; fi
while true; do
  NOW=$(date +%s)
  if [[ -e STOP || -e "$HANDOFF/DONE" ]]; then log 'STOP_OR_DONE'; break; fi
  # v16 has its own endpoint; keep v14 history unchanged.
  if [[ "$VERSION" == v16 ]]; then
    if (( NOW >= 1794229200 )); then log 'V16_DEADLINE_20261109T130000Z'; break; fi
  elif [[ "$VERSION" == v14 ]]; then
    if (( NOW >= 1794150000 )); then log 'V14_DEADLINE_20261108T150000Z'; break; fi
  elif (( NOW - START >= 50400 )); then log 'TIME_LIMIT_14H'; break; fi
  if (( NOW - LAST_SNAPSHOT >= 2700 )); then snapshot; LAST_SNAPSHOT=$NOW; fi
  if (( NOW - LAST_REMINDER >= 3600 )); then reminder; LAST_REMINDER=$NOW; fi
  sleep 60
done
