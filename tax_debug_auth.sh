#!/usr/bin/env bash
set -euo pipefail

BASE="https://canadatax.omchat.ovh"
COOKIES="cookies.txt"
LOGIN_HEADERS="login_headers.txt"

USERNAME="$1"
PASSWORD="$2"
YEAR="${3:-2025}"

if [ -z "${USERNAME:-}" ] || [ -z "${PASSWORD:-}" ]; then
  echo "Usage: ./tax_debug_auth.sh <username> <password> [tax_year]"
  exit 1
fi

echo "=== 1) LOGIN (capturing headers + cookies) ==="
curl -s -i -D "$LOGIN_HEADERS" -c "$COOKIES" \
  -X POST \
  -F "username=$USERNAME" \
  -F "password=$PASSWORD" \
  "$BASE/login" > /dev/null

echo
echo "--- Set-Cookie from /login ---"
grep -i '^Set-Cookie:' "$LOGIN_HEADERS" || echo "(no Set-Cookie header found)"

echo
echo "--- cookies.txt contents ---"
cat "$COOKIES" || echo "(no cookie file)"

echo
echo "=== 2) CALL /app/summary WITH COOKIES (should be 200) ==="
curl -s -i -b "$COOKIES" "$BASE/app/summary?tax_year=$YEAR" | head -n 20

echo
echo "=== 3) CALL /api/v2/auth/me WITH COOKIES (critical test) ==="
curl -s -i -b "$COOKIES" "$BASE/api/v2/auth/me"

echo
echo
echo "=== 4) CALL /api/v2/tax/year-summary WITH COOKIES ==="
curl -s -i -b "$COOKIES" "$BASE/api/v2/tax/year-summary?tax_year=$YEAR"

echo
echo
echo "=== 5) CALL /api/v2/tax/run-from-uploads WITH COOKIES ==="
curl -s -i -b "$COOKIES" -X POST "$BASE/api/v2/tax/run-from-uploads?tax_year=$YEAR"

echo
echo
echo "=== 6) CALL /api/v2/tax/year-summary/download WITH COOKIES ==="
curl -s -i -b "$COOKIES" "$BASE/api/v2/tax/year-summary/download?tax_year=$YEAR"
echo
