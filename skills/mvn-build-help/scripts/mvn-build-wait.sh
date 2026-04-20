#!/usr/bin/env bash
# mvn-build-wait.sh — Run a Maven command and poll for completion.
#
# Usage:
#   ./mvn-build-wait.sh <output_file> <poll_interval_seconds> -- <mvn args...>
#
# Examples:
#   ./mvn-build-wait.sh /tmp/build.tmp 30 -- clean install -B -fae
#   ./mvn-build-wait.sh /tmp/build_core.tmp 30 -- clean install -pl core -am -B
#
# Output (to stdout, minimal):
#   RUNNING   <elapsed>s — printed every poll interval while build is in progress
#   DONE      exit=<code>  elapsed=<seconds>s  lines=<n>  output=<file>  errors=<file>  summary=<file>  warnings=<file>
#
# Also writes status to:
#   <output_file>.status
# The status file is overwritten on each update and is safe for other tools/agents to poll.
#
# The calling agent should only act once it sees the "DONE" line.

set -euo pipefail

# ── Parse args ────────────────────────────────────────────────────────────────
if [[ $# -lt 4 || "$3" != "--" ]]; then
  echo "Usage: $0 <output_file> <poll_seconds> -- <mvn args...>" >&2
  exit 1
fi

OUTPUT_FILE="$1"
POLL_INTERVAL="$2"
shift 3                        # consume output_file, poll_seconds, and --

STATUS_FILE="${OUTPUT_FILE}.status"
ERRORS_FILE="${OUTPUT_FILE}.errors"
SUMMARY_FILE="${OUTPUT_FILE}.summary"
WARNINGS_FILE="${OUTPUT_FILE}.warnings"
MVN_ARGS=("$@")

# ── Launch Maven in the background ───────────────────────────────────────────
mkdir -p "$(dirname "$OUTPUT_FILE")"

# Ensure artifact files exist and status starts clean
: > "$STATUS_FILE"
: > "$ERRORS_FILE"
: > "$SUMMARY_FILE"
: > "$WARNINGS_FILE"
echo "START     output=${OUTPUT_FILE}" > "$STATUS_FILE"

mvn "${MVN_ARGS[@]}" -B > "$OUTPUT_FILE" 2>&1 &
MVN_PID=$!

START_TS=$(date +%s)

# ── Poll loop (adaptive: start at 5s, back off to POLL_INTERVAL) ──────────────
CURRENT_INTERVAL=5
while kill -0 "$MVN_PID" 2>/dev/null; do
  sleep "$CURRENT_INTERVAL"
  ELAPSED=$(( $(date +%s) - START_TS ))
  echo "RUNNING   ${ELAPSED}s"
  echo "RUNNING   ${ELAPSED}s" > "$STATUS_FILE"
  # Double interval up to the user-specified maximum
  if (( CURRENT_INTERVAL < POLL_INTERVAL )); then
    CURRENT_INTERVAL=$(( CURRENT_INTERVAL * 2 < POLL_INTERVAL ? CURRENT_INTERVAL * 2 : POLL_INTERVAL ))
  fi
done

# ── Capture exit code (wait returns the background job's exit status) ─────────
EXIT_CODE=0
wait "$MVN_PID" 2>/dev/null || EXIT_CODE=$?

# Append sentinel so grepping the file is unambiguous
echo "EXIT_CODE: $EXIT_CODE" >> "$OUTPUT_FILE"

ELAPSED=$(( $(date +%s) - START_TS ))
LINE_COUNT=$(wc -l < "$OUTPUT_FILE")

# ── Post-build extraction: pre-filter to small summary files ──────────────────
# .errors — all actionable errors (capped at 400 lines to bound token cost)
grep -n -i -E \
  "(^\[ERROR\]|BUILD FAILURE|cannot find symbol|package .* does not exist|\
compilation failure|Could not resolve|Could not find artifact|\
Non-resolvable|Tests run:.*FAILURE|Tests run:.*ERROR)" \
  "$OUTPUT_FILE" | head -400 > "$ERRORS_FILE" || true

# .summary — reactor summary + build outcome (typically 15–40 lines)
grep -n -E \
  "(\[INFO\] Building |\[INFO\] BUILD (SUCCESS|FAILURE)|\[INFO\] Total time:|\
\[INFO\] Final Memory:|\[INFO\] Reactor Summary|\[INFO\] -+)" \
  "$OUTPUT_FILE" > "$SUMMARY_FILE" || true

# .warnings — warning lines to aid diagnostics (capped at 400 lines)
grep -n -i -E "(\[WARNING\]|\bWARNING\b)" \
  "$OUTPUT_FILE" | head -400 > "$WARNINGS_FILE" || true

DONE_LINE="DONE      exit=${EXIT_CODE}  elapsed=${ELAPSED}s  lines=${LINE_COUNT}  output=${OUTPUT_FILE}  errors=${ERRORS_FILE}  summary=${SUMMARY_FILE}  warnings=${WARNINGS_FILE}"
echo "$DONE_LINE"
echo "$DONE_LINE" > "$STATUS_FILE"