#!/usr/bin/env bash
# One-step setup: registers the read-only Expensify connector with Claude Code.
# Each person runs this on their own machine with THEIR OWN Expensify credentials.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "== Expensify connector setup =="
echo

# 1. Check prerequisites.
if ! command -v uv >/dev/null 2>&1; then
  echo "ERROR: 'uv' is not installed. Install it first:"
  echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
  echo "then re-run this script."
  exit 1
fi
if ! command -v claude >/dev/null 2>&1; then
  echo "ERROR: Claude Code ('claude') is not installed / not on PATH."
  echo "  https://docs.claude.com/claude-code  then re-run this script."
  exit 1
fi

# 2. Get THIS user's own credentials.
echo "Generate your own API credentials at:"
echo "  https://www.expensify.com/tools/integrations/"
echo "(Log in as yourself. These are read-only and tied to YOUR account.)"
echo
read -r -p "partnerUserID: " USER_ID
read -r -s -p "partnerUserSecret: " USER_SECRET
echo
if [ -z "$USER_ID" ] || [ -z "$USER_SECRET" ]; then
  echo "ERROR: both values are required."
  exit 1
fi

# 3. Register with Claude Code. Self-contained launch: uv fetches Python 3.12
#    and the deps on first run (cached afterwards) — no venv to manage.
claude mcp remove expensify 2>/dev/null || true
claude mcp add expensify \
  -e "EXPENSIFY_PARTNER_USER_ID=$USER_ID" \
  -e "EXPENSIFY_PARTNER_USER_SECRET=$USER_SECRET" \
  -- uv run --directory "$DIR" --python 3.12 \
       --with "mcp[cli]" --with httpx python server.py

echo
echo "Done. Open Claude Code and try:  \"list my Expensify policies\""
