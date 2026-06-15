#!/usr/bin/env bash
# Send all sample logs to the Log Normalizer Service
PORT=${1:-5044}
HOST=${2:-127.0.0.1}
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

send_line() {
  printf '%s\n' "$1" | nc "$HOST" "$PORT"
}

echo "Sending syslog samples..."
for f in "$ROOT/samples/syslog/"*.log; do
  echo "  $(basename "$f")"
  send_line "$(tr -d '\n' < "$f")"
done

echo "Sending JSON samples (minified)..."
for f in "$ROOT/samples/json/"*.json; do
  echo "  $(basename "$f")"
  if command -v jq >/dev/null 2>&1; then
    send_line "$(jq -c . "$f")"
  else
    send_line "$(python -c "import json; print(json.dumps(json.load(open('$f'))))")"
  fi
done

echo "Done."
