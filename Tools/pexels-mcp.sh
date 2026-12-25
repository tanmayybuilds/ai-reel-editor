#!/usr/bin/env bash
# Starts the Pexels MCP server (pexels-mcp-server==0.0.4).
# Reads PEXELS_API_KEY from the studio's git-ignored .env (or .env.local).
set -euo pipefail

TOOLS="$(cd "$(dirname "$0")" && pwd)"
STUDIO="$(cd "$TOOLS/.." && pwd)"

read_env_key() {
  local file="$1" key="$2"
  [ -f "$file" ] || return 0
  grep -E "^${key}=" "$file" | tail -1 | cut -d= -f2- | tr -d "\"' \r" || true
}

if [ -z "${PEXELS_API_KEY:-}" ]; then
  PEXELS_API_KEY="$(read_env_key "$STUDIO/.env" PEXELS_API_KEY)"
fi
local_key="$(read_env_key "$STUDIO/.env.local" PEXELS_API_KEY)"
[ -n "$local_key" ] && PEXELS_API_KEY="$local_key"
export PEXELS_API_KEY

UVX="$(command -v uvx || true)"
if [ -z "$UVX" ] && [ -x "$HOME/.local/bin/uvx" ]; then UVX="$HOME/.local/bin/uvx"; fi
if [ -z "$UVX" ] && [ -x "/opt/homebrew/bin/uvx" ]; then UVX="/opt/homebrew/bin/uvx"; fi
if [ -z "$UVX" ] && [ -x "/usr/local/bin/uvx" ]; then UVX="/usr/local/bin/uvx"; fi
if [ -z "$UVX" ]; then
  echo "uvx not found on PATH. Install uv first (brew install uv, or curl -LsSf https://astral.sh/uv/install.sh | sh)." >&2
  exit 1
fi

cd "$TOOLS"
exec "$UVX" pexels-mcp-server==0.0.4
