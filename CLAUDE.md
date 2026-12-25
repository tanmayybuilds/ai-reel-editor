@AGENTS.md

## Claude Code notes

- All editing, Instagram, voice, and content-pipeline skills in `.claude/skills/` load automatically (and `.claude/settings.json` enables the ElevenLabs plugin):
  - `talking-head-reel` and `podcast-window-reel` for talking-head / camera edits
  - `faceless-reel` for zero-camera reels (5 animated styles `01, 02, 03, 05, 06` + `04 Dark UI Walkthrough`)
  - `content-hack-skill` for the linked end-to-end pipeline (research -> `ig-reel` / `ig-human` script -> voice -> visuals -> `faceless-reel` render -> `ig-caption` -> `ig-trial-post`)
  - `ig-*` (`ig-audit`, `ig-caption`, `ig-carousel`, `ig-comment`, `ig-dm`, `ig-human`, `ig-plan`, `ig-profile`, `ig-reel`, `ig-reply`, `ig-repurpose`, `ig-story`, `ig-trial-post`, `ig-viral`) + ElevenLabs skills for scripts, analytics, voiceover, and publishing
  - `property-tour-reel` for real-estate photo/clip walkthroughs (deliver the finished video only; don't show the editor UI)
  - `Tools/HyperFrames/` (`hyperframes` 0.9.4 + `compositions/reel-9x16.html`) for standalone GSAP HTML animations or custom animated beat clips for `faceless-reel`
  - Optional MCP pack via `setup\install_mcp.ps1` (Windows) / `bash setup/install_mcp.sh` (macOS/Linux): Google Flow MCP (`Tools/flow-mcp`), ElevenLabs MCP (`https://api.us.elevenlabs.io/v1/mcp`), and Pexels MCP (`Tools/pexels-mcp.*`)
- On first setup, run the interview in `setup/INTERVIEW.md` one question at a time, confirm branding/logo/personality + explicit reference approval, install tools via `setup\install.ps1` (Windows) or `setup/install.sh`, and run `apply_branding.py`.
- Open the storyboard dashboard at `http://127.0.0.1:<port>` (or tell the user to run `Start Storyboard.cmd` on Windows / `start-storyboard.sh` on macOS/Linux).
- Keep project facts (ports, take choices, open flags) in memory so later sessions can pick up a reel mid-review.
