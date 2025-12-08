#!/usr/bin/env bash
set -euo pipefail

BASE="https://canadatax.omchat.ovh"
COOKIES="cookies.txt"

USER="$1"
PASS="$2"
YEAR="${3:-2025}"

echo "=== 1) GET /login (prime cookies) ==="
curl --http1.1 -v -c "$COOKIES" "$BASE/login" -o /tmp/login_get.html
echo
echo "--- first lines of /tmp/login_get.html ---"
sed -n '1,15p' /tmp/login_get.html || true

echo
echo "=== 2) POST /login (form-urlencoded, browser-style) ==="
curl --http1.1 -v -b "$COOKIES" -c "$COOKIES" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "email=$USER" \
  --data-urlencode "password=$PASS" \
  "$BASE/login" -o /tmp/login_post.html
echo
echo "--- first lines of /tmp/login_post.html ---"
sed -n '1,15p' /tmp/login_post.html || true

echo
echo "--- cookies.txt after POST /login ---"
cat "$COOKIES" || echo "(no cookie file)"

echo
echo "=== 3) GET /api/v2/auth/me ==="
curl --http1.1 -v -b "$COOKIES" "$BASE/api/v2/auth/me"
echo

echo
echo "=== 4) GET /api/v2/tax/year-summary ==="
curl --http1.1 -v -b "$COOKIES" "$BASE/api/v2/tax/year-summary?tax_year=$YEAR"
echo
