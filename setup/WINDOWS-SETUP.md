# Windows 10/11 Setup Guide

Complete guide for running **AI Reel Studio** locally on Windows with your own branding, personality, logo, and approved style references.

---

## 1. Requirements

- **OS:** Windows 10 or Windows 11 (x64)
- **RAM:** 8 GB minimum (16 GB recommended)
- **Disk:** ~2 GB for core tools (`Tools\`), plus ~4.5 GB if you add local voice cloning (`voice-venv`) and property-tour AI models (`Kokoro`, `Swin2SR`, `Depth Anything V2`), plus room for your footage
- **GPU:** Not required (everything runs locally on CPU; Whisper, MediaPipe, OpenCV, Chrome, and FFmpeg all run without a dedicated GPU)
- **Internet:** Required once for installing tools/models (or optional stock/cloud integrations)

---

## 2. Quick Start (Guided by Your AI Agent)

1. Open **PowerShell** (or your AI coding agent: Claude Code, Codex, Cursor, Gemini CLI, Antigravity) in your `Documents` folder.
2. Clone the repository and open the folder:
   ```powershell
   git clone https://github.com/tanmayybuilds/ai-reel-editor.git "$HOME\Documents\AI Reel Studio"
   cd "$HOME\Documents\AI Reel Studio"
   ```
3. Paste this prompt into your AI agent:
   ```text
   Read AGENTS.md first and follow Part A step by step:
   interview me one question at a time to customize my brand name, handle, personality,
   logo, colors, and style; ask me to approve whether to use a new reference I provide or
   the available references in the repo; install everything for Windows; apply my branding;
   run the smoke test; and show me how to make my first reel.
   ```

The agent will walk you through `setup\INTERVIEW.md`, install everything via `setup\install.ps1`, apply your branding (`apply_branding.py`), study any newly supplied reference (once approved), and verify all 4 core checks via `setup\smoke_test.py`.

---

## 3. Manual Windows Install (Step by Step)

If you want to run the installer yourself in Windows PowerShell:

### Step A — Core Studio Tools (~1.5–2 GB)
```powershell
powershell -ExecutionPolicy Bypass -File setup\install.ps1
```
This installs FFmpeg, Node.js, Python 3.11, Chrome, `whisper.cpp`, `yt-dlp`, `puppeteer-core`, **HyperFrames (`0.9.4`)**, and `Tools\vision-venv`.

Optional flags:
- `-SkipSystem`: skip installing FFmpeg, Node.js, Python 3.11, and Chrome via `winget` (use if you already installed them manually).
- `-WithRemotion`: also install Remotion in `Tools\Remotion`.
- `-BaseModel`: download `ggml-base.bin` (~148 MB, used by HyperFrames transcription).
- `-HyperFramesSkills`: install/refresh HyperFrames' standalone GSAP authoring skills (`/hyperframes`, `/hyperframes-cli`, `/hyperframes-registry`, `/media-use`) in `Tools\HyperFrames`.
- `-WithMCP`: also run `setup\install_mcp.ps1` (installs Google Flow MCP in `Tools\flow-mcp`, checks `uv`, checks `cloudflared`, creates `.env` from `.env.example`, and generates `.mcp.json` for Flow, ElevenLabs, and Pexels).

### Step B — Authoring Standalone GSAP Animations with HyperFrames
HyperFrames is installed automatically inside `Tools\HyperFrames` (with a `1080x1920` vertical starter in `Tools\HyperFrames\compositions\reel-9x16.html`):
```powershell
. .\Tools\Activate.ps1
cd Tools\HyperFrames
npm.cmd run dev                                 # live browser preview
npx.cmd hyperframes lint compositions\reel-9x16.html
npm.cmd run render                              # render MP4 (--workers 1 --low-memory-mode)
```
You can also drop rendered HyperFrames MP4 clips into a faceless reel's `storyboard\assets\` as beat backgrounds (`{"kind": "clip", "layout": "full"}`).

### Step C — Optional: Local Cloned Voice (for Faceless Reels)
Requires `uv` (`winget install --id=astral-sh.uv -e`):
```powershell
Tools\vision-venv\Scripts\python.exe .claude\skills\faceless-reel\scripts\install_voice.py
```
Drop a 1–2 minute clean voice recording into `Raw\Voice Sample\`, then test:
```powershell
Tools\vision-venv\Scripts\python.exe .claude\skills\faceless-reel\scripts\install_voice.py --test
```

### Step D — Optional: Property Tour AI Models (~275 MB)
Installs Kokoro TTS, Swin2SR 4x upscaler, and Depth Anything V2:
```powershell
Tools\vision-venv\Scripts\python.exe .claude\skills\property-tour-reel\scripts\install_models.py
```

### Step E — Optional: Google Flow, ElevenLabs & Pexels MCPs + Instagram Trial Publishing
Installs `GTAI-1/flow-mcp` into `Tools\flow-mcp`, checks `uv` (`pexels-mcp-server`) & optional `cloudflared`, and writes git-ignored `.mcp.json` + `.env`:
```powershell
powershell -ExecutionPolicy Bypass -File setup\install_mcp.ps1
```
Pass `-RegisterClaude` if you use Claude Code CLI and want the user-scoped MCP servers + `elevenlabs@elevenlabs` plugin registered automatically (project-level `.claude\settings.json` already enables the ElevenLabs plugin marketplace).

Then complete only the integrations you want to use:
- **Google Flow MCP:** `cd Tools\flow-mcp ; npm.cmd run login` (signs in with your own Google account in Chrome).
- **ElevenLabs MCP & skills:** run `/mcp` inside Claude Code to authenticate `https://api.us.elevenlabs.io/v1/mcp`, or paste `ELEVENLABS_API_KEY=` into `.env`.
- **Pexels / Pixabay / Freesound stock media & Pexels MCP:** paste your API keys into `.env` (`.env.example` links the signup pages).
- **Instagram Trial Posting (`ig-trial-post` / `Tools\post_trial_reel.py`):** add `IG_ACCESS_TOKEN=` and `IG_USER_ID=` to `.env`, copy `setup\templates\voice-profile.template.md` to `Brand Kit\instagram\voice.md`, and run `python Tools\post_trial_reel.py --check`. Install `cloudflared` (`winget install --id Cloudflare.cloudflared -e`) if publishing trial reels via URL tunnel.

### Step F — Verify Everything Passes
```powershell
Tools\vision-venv\Scripts\python.exe .claude\skills\talking-head-reel\scripts\check_setup.py
Tools\vision-venv\Scripts\python.exe setup\smoke_test.py
```
All four tests (`ffmpeg`, `whisper.cpp`, `mediapipe + opencv`, `puppeteer-core + Chrome`) must print `PASS`.

---

## 4. Customizing Your Branding, Personality & Logo

1. **Profile (`studio.json`):** copy `setup\templates\studio.template.json` to `studio.json` and fill in your creator/brand name, handle, personality/tone, spoken/caption language, accent color, and logo path.
2. **Logo:** drop `logo.png` or `logo.svg` into `Brand Kit\`.
3. **Custom Fonts (optional):** drop `.woff2`, `.ttf`, or `.otf` font files into `Brand Kit\fonts\`.
4. **Apply across templates:**
   ```powershell
   Tools\vision-venv\Scripts\python.exe .claude\skills\talking-head-reel\scripts\apply_branding.py
   ```
   Or override on the command line:
   ```powershell
   Tools\vision-venv\Scripts\python.exe .claude\skills\talking-head-reel\scripts\apply_branding.py --name "Your Brand" --handle "@yourhandle" --logo "Brand Kit\logo.png" --hex "#7C5CFF" --accent-name violet
   ```
5. **Brand Kit (`Brand Kit\brand-kit.md`):** fill from `setup\templates\brand-kit.template.md` based on your approved references.

---

## 5. Choosing & Approving Your Style References

This repo ships with pre-studied external reference analyses in `Editing Style\Reference Analysis\` (no personal videos included), plus `Editing Style\Challenge Style Kit\` and `.claude\skills\faceless-reel\styles\`:

| Reference / Kit | Style Look | Location |
| --- | --- | --- |
| House Talking-Head Reference | Wide italic hero captions, punch-ins, blur-in cuts, clean glass UI cards | `Editing Style\Reference Analysis\Ready to upgrade your edits\` |
| Podcast Window Reference | Black 9:16 canvas, top headline, behind-speaker serif stacks, fire light-leaks | `Editing Style\Reference Analysis\Ref 2026-11-07\` |
| Minimal Paper Editorial | Off-white paper cards, clean geometric grids & vector callouts | `Editing Style\Reference Analysis\Recording 2026-11-02 205203\` |
| High-Retention Challenge Shorts | 6 analyzed Shorts + `Creator-Style-Playbook.md` + ready FX/SFX/meme kit | `Editing Style\Reference Analysis\` + `Editing Style\Challenge Style Kit\` |
| 6 Faceless Styles (`01`–`06`) | 5 zero-camera animated styles (`01, 02, 03, 05, 06`) + `04 Dark UI Walkthrough` | `.claude\skills\faceless-reel\styles\` |

On any new setup, the AI agent will ask for your **explicit approval** to either:
- use one or more of the **available references in this repo**, or
- study a **new/latest reference video** you provide (`References\<file>.mp4` or URL via `yt-dlp`).

---

## 6. Daily Windows Workflow Tips

- **Terminal activation:** dot-source the helper in PowerShell to put `whisper-cli`, `yt-dlp`, `python`, and Node tools on your session `PATH`:
  ```powershell
  . .\Tools\Activate.ps1
  ```
- **PowerShell 5.1 syntax:** chain commands with `;` (not `&&`), use `npm.cmd` and `npx.cmd`, and always write JSON files via Python or an editor tool (avoid `Set-Content -Encoding utf8`, which writes a BOM).
- **Reopening a storyboard dashboard:** double-click `Start Storyboard.cmd` in the studio root (or inside `Raw\<Video>\Edit\`).
- **Always use venv Python** (`Tools\vision-venv\Scripts\python.exe`), because system Python does not have OpenCV, MediaPipe, or SciPy.
