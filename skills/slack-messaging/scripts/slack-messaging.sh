#!/usr/bin/env bash
set -euo pipefail

SLACK_API_URL="${SLACK_API_URL:-https://slack.com/api}"

usage() {
  cat <<'USAGE'
Usage:
  slack-messaging.sh auth
  slack-messaging.sh channels [--limit N]
  slack-messaging.sh read --channel ID_OR_NAME [--limit N]
  slack-messaging.sh send --channel ID_OR_NAME --message TEXT
  slack-messaging.sh search --query TEXT [--limit N]
  slack-messaging.sh react --channel ID_OR_NAME --timestamp TS --emoji EMOJI
  slack-messaging.sh thread --channel ID_OR_NAME --timestamp TS

Environment:
  SLACK_BOT_TOKEN       Preferred token for bot operations
  SLACK_USER_TOKEN      Optional fallback token for user-scoped operations
  SLACK_DEFAULT_CHANNEL Optional channel ID/name when --channel is omitted
USAGE
}

token() {
  if [[ -n "${SLACK_BOT_TOKEN:-}" ]]; then
    printf '%s' "$SLACK_BOT_TOKEN"
  elif [[ -n "${SLACK_USER_TOKEN:-}" ]]; then
    printf '%s' "$SLACK_USER_TOKEN"
  else
    echo "Set SLACK_BOT_TOKEN or SLACK_USER_TOKEN before using this script." >&2
    exit 1
  fi
}

api_get() {
  local method="$1"
  shift
  curl -fsS -G "${SLACK_API_URL}/${method}" \
    -H "Authorization: Bearer $(token)" \
    "$@"
}

api_post() {
  local method="$1"
  shift
  curl -fsS -X POST "${SLACK_API_URL}/${method}" \
    -H "Authorization: Bearer $(token)" \
    -H "Content-Type: application/json; charset=utf-8" \
    "$@"
}

pretty() {
  if command -v jq >/dev/null 2>&1; then
    jq .
  else
    cat
  fi
}

require_ok() {
  if command -v jq >/dev/null 2>&1; then
    jq -e 'if .ok == true then . else error(.error // "Slack API request failed") end'
  else
    cat
  fi
}

parse_option_value() {
  local wanted="$1"
  shift
  while [[ $# -gt 0 ]]; do
    if [[ "$1" == "$wanted" ]]; then
      if [[ $# -lt 2 ]]; then
        echo "$wanted requires a value" >&2
        exit 1
      fi
      printf '%s' "$2"
      return
    fi
    shift
  done
}

channel_arg() {
  local value
  value="$(parse_option_value --channel "$@" || true)"
  if [[ -z "$value" ]]; then
    value="${SLACK_DEFAULT_CHANNEL:-}"
  fi
  if [[ -z "$value" ]]; then
    echo "Provide --channel or set SLACK_DEFAULT_CHANNEL." >&2
    exit 1
  fi
  printf '%s' "$value"
}

resolve_channel() {
  local channel="$1"
  if [[ "$channel" =~ ^[CDG][A-Z0-9]+$ ]]; then
    printf '%s' "$channel"
    return
  fi

  local name="${channel#\#}"
  local response
  response="$(api_get conversations.list --data-urlencode types=public_channel,private_channel --data-urlencode limit=1000)"

  if command -v jq >/dev/null 2>&1; then
    local id
    id="$(printf '%s' "$response" | jq -r --arg name "$name" '.channels[]? | select(.name == $name) | .id' | head -n 1)"
    if [[ -n "$id" && "$id" != "null" ]]; then
      printf '%s' "$id"
      return
    fi
  fi

  echo "Could not resolve Slack channel: $channel" >&2
  exit 1
}

action="${1:-}"
shift || true

case "$action" in
  auth)
    api_get auth.test | require_ok | pretty
    ;;
  channels)
    limit="$(parse_option_value --limit "$@" || true)"
    api_get conversations.list --data-urlencode types=public_channel,private_channel --data-urlencode "limit=${limit:-100}" | require_ok | pretty
    ;;
  read)
    channel="$(resolve_channel "$(channel_arg "$@")")"
    limit="$(parse_option_value --limit "$@" || true)"
    api_get conversations.history --data-urlencode "channel=${channel}" --data-urlencode "limit=${limit:-25}" | require_ok | pretty
    ;;
  send)
    channel="$(resolve_channel "$(channel_arg "$@")")"
    message="$(parse_option_value --message "$@" || true)"
    if [[ -z "$message" ]]; then
      echo "Provide --message." >&2
      exit 1
    fi
    if command -v jq >/dev/null 2>&1; then
      payload="$(jq -n --arg channel "$channel" --arg text "$message" '{channel: $channel, text: $text}')"
    else
      payload="{\"channel\":\"${channel}\",\"text\":\"${message}\"}"
    fi
    api_post chat.postMessage --data "$payload" | require_ok | pretty
    ;;
  search)
    query="$(parse_option_value --query "$@" || true)"
    limit="$(parse_option_value --limit "$@" || true)"
    if [[ -z "$query" ]]; then
      echo "Provide --query." >&2
      exit 1
    fi
    api_get search.messages --data-urlencode "query=${query}" --data-urlencode "count=${limit:-20}" | require_ok | pretty
    ;;
  react)
    channel="$(resolve_channel "$(channel_arg "$@")")"
    timestamp="$(parse_option_value --timestamp "$@" || true)"
    emoji="$(parse_option_value --emoji "$@" || true)"
    if [[ -z "$timestamp" || -z "$emoji" ]]; then
      echo "Provide --timestamp and --emoji." >&2
      exit 1
    fi
    api_post reactions.add \
      --data-urlencode "channel=${channel}" \
      --data-urlencode "timestamp=${timestamp}" \
      --data-urlencode "name=${emoji}" | require_ok | pretty
    ;;
  thread)
    channel="$(resolve_channel "$(channel_arg "$@")")"
    timestamp="$(parse_option_value --timestamp "$@" || true)"
    if [[ -z "$timestamp" ]]; then
      echo "Provide --timestamp." >&2
      exit 1
    fi
    api_get conversations.replies --data-urlencode "channel=${channel}" --data-urlencode "ts=${timestamp}" | require_ok | pretty
    ;;
  ""|-h|--help|help)
    usage
    ;;
  *)
    echo "Unknown action: $action" >&2
    usage >&2
    exit 1
    ;;
esac
