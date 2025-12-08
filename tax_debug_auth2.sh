#!/usr/bin/env bash
set -euo pipefail

BASE="https://canadatax.omchat.ovh"
COOKIES="cookies.txt"
HEADERS="debug_headers.txt"

USER="$1"
PASS="$2"
YEAR="${3:-2025}"

echo "=== 1) GET /login (expect Set-Cookie for session) ==="
curl -s -i -D "$HEADERS" -c "$COOKIES" "$BASE/login" | sed -n '1,20p'

echo
echo "--- Set-Cookie from GET /login ---"
grep -i '^Set-Cookie:' "$HEADERS" || echo "(no Set-Cookie header found)"

echo
echo "--- cookies.txt after GET /login ---"
cat "$COOKIES" || echo "(no cookie file)"

echo
echo "=== 2) POST /login with existing cookies (perform login) ==="
curl -s -i -D "$HEADERS" -b "$COOKIES" -c "$COOKIES" \
  -X POST \
  -F "username=$USER" \
  -F "password=$PASS" \
  "$BASE/login" | sed -n '1,20p'

echo
echo "--- Set-Cookie from POST /login ---"
grep -i '^Set-Cookie:' "$HEADERS" || echo "(no Set-Cookie header found)"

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
