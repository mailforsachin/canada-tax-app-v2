#!/usr/bin/env bash

BASE="https://canadatax.omchat.ovh"
COOKIES="cookies.txt"

USERNAME="$1"
PASSWORD="$2"
YEAR="$3"

if [ -z "$USERNAME" ] || [ -z "$PASSWORD" ] || [ -z "$YEAR" ]; then
    echo "Usage: ./tax_test.sh <username> <password> <tax_year>"
    exit 1
fi

echo "🔄 Logging in as $USERNAME ..."
curl -s -i -c $COOKIES -X POST \
    -F "username=$USERNAME" \
    -F "password=$PASSWORD" \
    "$BASE/login" > /dev/null

if [ ! -s $COOKIES ]; then
    echo "❌ Login failed — no cookies saved!"
    exit 1
fi

echo "✅ Login successful (cookies saved in $COOKIES)"

echo "⚙️ Running tax calculation from uploads..."
curl -s -b $COOKIES \
    -X POST \
    "$BASE/api/v2/tax/run-from-uploads?tax_year=$YEAR" \
    | jq .

echo ""
echo "📊 Fetching year summary..."
curl -s -b $COOKIES \
    "$BASE/api/v2/tax/year-summary?tax_year=$YEAR" \
    | jq .

echo ""
echo "📄 Downloading summary (JSON)..."
curl -s -b $COOKIES \
    "$BASE/api/v2/tax/year-summary/download?tax_year=$YEAR" \
    | jq .

