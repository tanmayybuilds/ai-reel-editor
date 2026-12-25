#!/usr/bin/env bash
# Installs and configures optional MCP servers & publishing helpers on macOS/Linux:
#   - Google Flow MCP (Tools/flow-mcp -> Veo b-roll via signed-in Google account)
#   - ElevenLabs MCP + Claude Code plugin (.claude/settings.json + https://api.us.elevenlabs.io/v1/mcp)
#   - Pexels MCP (Tools/pexels-mcp.sh via uvx pexels-mcp-server==0.0.4 + PEXELS_API_KEY in .env)
#   - Checks optional cloudflared (for Tools/post_trial_reel.py Instagram Trial Reel uploads)
# Writes git-ignored .mcp.json at the studio root with local paths.
set -euo pipefail

SKIP_FLOW=0; REGISTER_CLAUDE=0
for a in "$@"; do
  case "$a" in
    --skip-flow) SKIP_FLOW=1 ;;
    --register-claude) REGISTER_CLAUDE=1 ;;
    *) echo "unknown option $a"; exit 2 ;;
  esac
done

STUDIO="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$STUDIO/Tools"
cd "$STUDIO"

step() { printf '\n\033[36m==> %s\033[0m\n' "$1"; }
ok() { printf '    \033[32mok\033[0m  %s\n' "$1"; }
warn() { printf '    \033[33m!!\033[0m  %s\n' "$1"; }
have() { command -v "$1" >/dev/null 2>&1; }

step "1/5  Ensure .env exists (keys stay local, git-ignored)"
if [ ! -f "$STUDIO/.env" ] && [ -f "$STUDIO/.env.example" ]; then
  cp "$STUDIO/.env.example" "$STUDIO/.env"
  ok "Created .env from .env.example"
else
  ok ".env already present (left untouched)"
fi

step "2/5  Check uv / uvx (required for Pexels MCP)"
if have uvx || [ -x "$HOME/.local/bin/uvx" ] || [ -x "/opt/homebrew/bin/uvx" ]; then
  ok "uvx ready (Tools/pexels-mcp.sh)"
else
  warn "uv not found. Install it: brew install uv  (macOS) or curl -LsSf https://astral.sh/uv/install.sh | sh"
fi

step "3/5  Google Flow MCP (Tools/flow-mcp)"
FLOW_DIR="$TOOLS/flow-mcp"
FLOW_ENTRY="$FLOW_DIR/dist/index.js"
if [ "$SKIP_FLOW" = 0 ]; then
  if have git && have node; then
    [ -d "$FLOW_DIR/.git" ] || git clone --depth 1 https://github.com/GTAI-1/flow-mcp.git "$FLOW_DIR"
    if [ ! -f "$FLOW_ENTRY" ]; then
      (cd "$FLOW_DIR" && npm ci --no-audit --no-fund && npm run build)
    fi
    [ -f "$FLOW_ENTRY" ] && ok "flow-mcp built at $FLOW_ENTRY" || warn "Tools/flow-mcp/dist/index.js missing"
  else
    warn "git and Node.js are required to build Tools/flow-mcp. Run setup/install.sh first."
  fi
else
  warn "Skipped flow-mcp (--skip-flow)"
fi

step "4/5  Check optional cloudflared (used by Tools/post_trial_reel.py)"
if have cloudflared; then
  ok "cloudflared ready"
else
  warn "Optional: install cloudflared only if publishing Instagram Trial Reels (brew install cloudflared)"
fi

step "5/5  Write git-ignored .mcp.json at studio root"
chmod +x "$TOOLS/pexels-mcp.sh" 2>/dev/null || true
NODE_CMD="$(command -v node || echo node)"
python3 - "$STUDIO/.mcp.json" "$NODE_CMD" "$FLOW_ENTRY" "$TOOLS/pexels-mcp.sh" <<'EOF'
import json, sys
out, node_cmd, flow_entry, pexels_cmd = sys.argv[1:5]
cfg = {
    "mcpServers": {
        "flow": {"type": "stdio", "command": node_cmd, "args": [flow_entry], "env": {}},
        "elevenlabs": {"type": "http", "url": "https://api.us.elevenlabs.io/v1/mcp"},
        "pexels": {"type": "stdio", "command": pexels_cmd, "args": [], "env": {}},
    }
}
with open(out, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2)
EOF
ok "Wrote $STUDIO/.mcp.json (git-ignored)"

if [ "$REGISTER_CLAUDE" = 1 ] && have claude; then
  claude mcp add -s user pexels -- "$TOOLS/pexels-mcp.sh" 2>/dev/null || true
  claude mcp add -s user flow -- "$NODE_CMD" "$FLOW_ENTRY" 2>/dev/null || true
  claude mcp add -s user --transport http elevenlabs https://api.us.elevenlabs.io/v1/mcp 2>/dev/null || true
  claude plugin marketplace add elevenlabs/plugin 2>/dev/null || true
  claude plugin install elevenlabs@elevenlabs 2>/dev/null || true
  ok "Registered flow, elevenlabs, pexels MCP + elevenlabs plugin in Claude Code user scope"
fi

printf '\nNext steps to sign in / add keys:\n'
printf '  1. Google Flow:    cd Tools/flow-mcp && npm run login\n'
printf '  2. ElevenLabs:     sign in via /mcp inside Claude Code (or paste ELEVENLABS_API_KEY in .env)\n'
printf '  3. Pexels & IG:    paste PEXELS_API_KEY and IG_ACCESS_TOKEN / IG_USER_ID into .env\n'
