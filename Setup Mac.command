#!/bin/bash
# Double-click to set up AI Reel Editor on a Mac. On Linux, run: bash "Setup Mac.command"
# Safe to run again: finished steps are skipped.
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

finish() { echo; [ -t 0 ] && read -n 1 -s -r -p "Press any key to close this window."; echo; exit "$1"; }

echo "AI Reel Editor setup. The first run downloads about 1.3 GB and can take 10 to 30 minutes."
if [ "$(uname -s)" = "Darwin" ] && ! command -v brew >/dev/null 2>&1; then
  echo
  echo "One thing is needed first: Homebrew, a free installer for Mac tools."
  echo "1. Open https://brew.sh and follow the one-line install there."
  echo "2. Then double-click this file again."
  finish 1
fi

if ! bash setup/install.sh "$@"; then
  echo; echo "Setup stopped. The message above says why. Fix that, then run this file again."
  echo "More help: setup/INSTALL.md"
  finish 1
fi
echo; echo "Testing the tools..."
if ! Tools/vision-venv/bin/python setup/smoke_test.py; then
  echo; echo "A test failed. See setup/INSTALL.md, then run this file again."
  finish 1
fi

cat <<TEXT

The tools are ready. If "studio.json" or "brand kit" shows as MISSING above, that is normal: your AI agent makes them next.

Last step: open your AI agent (such as Claude Code) in this folder:
  $PWD
and paste this:

  Read AGENTS.md and finish Part A. The tools are already installed.
  Ask me about my style one question at a time, then tell me how to edit my first video.
TEXT
finish 0
