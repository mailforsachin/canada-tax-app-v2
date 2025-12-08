#!/usr/bin/env bash
set -euo pipefail

BASE="https://canadatax.omchat.ovh"
COOKIES="cookies.txt"

USER="$1"
PASS="$2"
YEAR="${3:-2025}"

echo "=== 1) GET /login (prime things, optional) ==="
curl -s -i -c "$COOKIES" "$BASE/login" | sed -n '1,12p'

echo
echo "=== 2) POST /login as JSON (email + password) ==="
curl -s -i -b "$COOKIES" -c "$COOKIES" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$USER\",\"password\":\"$PASS\"}" \
  "$BASE/login" | sed -n '1,20p'

echo
echo "--- cookies.txt after POST /login ---"
cat "$COOKIES" || echo "(no cookie file)"

echo
echo "=== 3) /api/v2/auth/me with cookies ==="
curl -s -i -b "$COOKIES" "$BASE/api/v2/auth/me"

echo
echo
echo "=== 4) /api/v2/tax/year-summary with cookies ==="
curl -s -i -b "$COOKIES" "$BASE/api/v2/tax/year-summary?tax_year=$YEAR"
