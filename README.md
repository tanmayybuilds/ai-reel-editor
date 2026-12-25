# AI Reel Studio

A complete, local-first, AI-operated video-editing studio for vertical reels (**1080x1920** for Instagram Reels, YouTube Shorts, and TikTok). Give an AI coding agent (Claude Code, Codex, Cursor, Gemini CLI, Antigravity) this repository: it walks you through a guided setup interview on Windows (or macOS/Linux), customizes everything around **your own brand name, handle, personality, colors, fonts, and logo**, lets you approve which style references to use, installs the local engine, and turns your raw clips, voiceovers, or topics into finished reels.

- **Best takes, automatically:** every retake of every line is transcribed with local `whisper.cpp` and compared so the best take wins.
- **1 ms voiceover sync:** separate phone/mic audio syncs to camera audio and cuts on exact integer frames.
- **Word-timed captions:** two-tier hero words, karaoke boxes, or minimal editorial subtitles in your language and script.
- **Camera moves & matting:** punch-in zooms, slow pushes, cut blur-ins, and MediaPipe `MatteV3` lightly blurred room backgrounds (no green screen).
- **Motion graphics on spoken words:** 30+ HTML/WAAPI builders rendered frame-by-frame in headless Chrome, plus optional Challenge Shorts FX/memes.
- **Four complete workflows + 5 zero-camera animated styles:** Talking-Head, Podcast-Window, Faceless (with local Chatterbox voice cloning + 5 animated styles + Dark UI), and Property Tour (with Kokoro TTS + Swin2SR 4x upscale + Depth Anything V2 WebGL2 parallax).
- **Runs locally on your PC:** zero cloud video editing fees, no GPU required.

For an interactive deep-dive into the architecture and what runs offline vs. cloud, open [how-it-works.html](how-it-works.html) in any browser.

---

## Windows Quick Start

See **[setup/WINDOWS-SETUP.md](setup/WINDOWS-SETUP.md)** for the full Windows 10/11 walkthrough.

### Option 1 — Guided Setup with Your AI Agent (Recommended)

Open an empty folder (or your `Documents` folder) in your AI agent and paste:

```text
Set up my AI reel editing studio from https://github.com/tanmayybuilds/ai-reel-editor
Read AGENTS.md first and follow Part A: clone the repo, interview me one question at a time
for my brand name, handle, personality, logo, colors, and style; ask me to approve whether to
use my latest reference or the available references in the repo; install everything for Windows;
apply my branding; run the smoke test; and show me how to edit my first video.
```

The agent will:
1. Clone the studio and check installed system tools (`setup/INTERVIEW.md`).
2. Interview you one question at a time to capture **your own personality, creator/brand name, handle, logo, fonts, accent colour, language, and editing style**.
3. Show you the **available reference studies in this repo** (`Editing Style/Reference Analysis/` and `Challenge Style Kit/`) and ask for **explicit approval** on whether to use those repo references, study a **new/latest reference video** you provide, blend both, or skip references.
4. Install FFmpeg, Node.js, Python 3.11, Google Chrome, `whisper.cpp` + models, `yt-dlp`, `puppeteer-core`, and the Python vision environment (`setup/install.ps1`), verifying every download via SHA-256.
5. Write `studio.json`, `Brand Kit/brand-kit.md`, and `Editing Style/New Reel Prompt.md`, and run `apply_branding.py` to propagate your logo, handle, fonts, and accent palette into the templates.
6. Run `setup/smoke_test.py` (FFmpeg, Whisper, MediaPipe, headless Chrome) and confirm all four checks print `PASS`.

### Option 2 — Manual Setup (PowerShell)

```powershell
# Windows 10/11 (PowerShell) from the studio folder
powershell -ExecutionPolicy Bypass -File setup\install.ps1
Tools\vision-venv\Scripts\python.exe setup\smoke_test.py
```

```bash
# macOS / Linux
bash setup/install.sh
Tools/vision-venv/bin/python setup/smoke_test.py
```

Then copy `setup\templates\studio.template.json` to `studio.json`, copy `setup\templates\brand-kit.template.md` to `Brand Kit\brand-kit.md`, drop your `logo.png` / `logo.svg` into `Brand Kit\`, and run:

```powershell
Tools\vision-venv\Scripts\python.exe .claude\skills\talking-head-reel\scripts\apply_branding.py
```

Optional installs for extra workflows:
- **Faceless local voice clone (`Chatterbox`):** `Tools\vision-venv\Scripts\python.exe .claude\skills\faceless-reel\scripts\install_voice.py` (requires `uv`)
- **Property Tour AI models (`Kokoro`, `Swin2SR`, `Depth Anything V2`):** `Tools\vision-venv\Scripts\python.exe .claude\skills\property-tour-reel\scripts\install_models.py`
- **Google Flow, ElevenLabs & Pexels MCP pack:** `powershell -ExecutionPolicy Bypass -File setup\install_mcp.ps1` (or pass `-WithMCP` / `--with-mcp` to the main installer)

---

## Editing Workflows Included

| Workflow / Kit | What It Does |
| --- | --- |
| **`talking-head-reel`** | Full-frame talking head with lightly blurred real room (or dark set cutout, or plain graded phone mode), two-tier or karaoke captions, punch-in zooms, 30+ motion builders, layered stereo SFX, and a local storyboard dashboard (`Start Storyboard.cmd`). |
| **`podcast-window-reel`** | Black 9:16 canvas, fixed top headline, video window, behind-speaker serif hero stacks, fire light-leak transitions, slow-push cards, and drone/SFX bed. |
| **`faceless-reel`** | Zero-camera reels from a topic, repo, or link using your locally cloned voice (or cross-platform placeholder/recorded audio). Includes **5 animated styles** (`01 Mascot Desk`, `02 Cartoon City News`, `03 Build-Up 3D`, `05 Line-Art Story`, `06 Toon World Saga`) plus `04 Dark UI Walkthrough`. |
| **`property-tour-reel`** | Real-estate walkthroughs from photos, clips, and listing facts: Swin2SR 4x upscaling, Depth Anything V2 3D parallax, Kokoro local TTS, WebGL2 beat-synced transitions, stats, and branded agent end card. |
| **Challenge Style Kit** | Optional high-retention Shorts add-on (`Editing Style\Challenge Style Kit\engine\apply.py`): hard cuts, 13 picture FX, HUDs, timers, price strikes, 35 SFX, 5 music beds, and 12 cartoon reactions. |
| **HyperFrames GSAP Studio** | Installed automatically in `Tools\HyperFrames\` (`hyperframes` 0.9.4 + `compositions\reel-9x16.html` vertical starter) for authoring GSAP/HTML motion videos or custom animated beat clips for `faceless-reel`. |
| **`content-hack-skill` + `ig-*` + ElevenLabs** | Linked content pipeline (`research -> hooks -> ig-human -> voice -> render -> ig-caption -> ig-trial-post`) with 14 Instagram agent skills, 12 ElevenLabs skills/plugin config (`.claude/settings.json`), and `Tools\post_trial_reel.py`. |
| **MCP Integrations** | One-command setup (`setup\install_mcp.ps1` / `setup/install_mcp.sh`) for **Google Flow MCP** (`Tools\flow-mcp`), **ElevenLabs MCP**, and **Pexels MCP** (`Tools\pexels-mcp.*`). |

---

## Included Reference Studies (Clean, No Personal Videos)

This starter repository intentionally excludes personal footage, personal approved videos, and personal voice samples, while keeping the studied third-party style references ready for you to inspect and approve:

- `Editing Style/Reference Analysis/Ready to upgrade your edits/` — House talking-head style study
- `Editing Style/Reference Analysis/Ref 2026-11-07/` — Podcast-window style study
- `Editing Style/Reference Analysis/Recording 2026-11-02 205203/` — Paper-grid minimal editorial study
- `Editing Style/Reference Analysis/Creator-Style-Playbook.md` + 6 Shorts studies + `Editing Style/style.md` — High-retention Challenge Shorts breakdowns
- `Editing Style/Challenge Style Kit/` — Original graphics, memes, SFX, and music kit
- `.claude/skills/faceless-reel/styles/` — 6 Faceless style blueprints (`01`–`06`)

---

## Repository Layout

```text
AGENTS.md            Instructions for AI agents (setup interview, reference approval gate, daily rules)
CLAUDE.md            Claude Code entry point (imports AGENTS.md)
how-it-works.html    Interactive architecture & offline-vs-cloud explainer (open locally in any browser)
setup/               Windows/macOS/Linux installers, WINDOWS-SETUP.md, INTERVIEW.md, templates, smoke_test.py
.claude/skills/      All 4 editing skills: workflows, scripts, dashboard & WebGL2 templates
Brand Kit/           Your brand-kit.md, logo.*, and custom fonts/ (customized during setup)
Editing Style/       External reference studies, Challenge Style Kit, and your New Reel Prompt.md
Raw/  Exports/  References/  Approved Videos/   Your local media (git-ignored except READMEs)
Tools/               Installed tools (git-ignored), Activate.ps1, activate.sh
```

## Third-party software

The installer downloads dependencies from their official sources under their own licences: [FFmpeg](https://ffmpeg.org/) (LGPL/GPL), [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and its models (MIT), [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense), [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache-2.0), [OpenCV](https://opencv.org/) (Apache-2.0), [Puppeteer](https://pptr.dev/) (Apache-2.0), [HyperFrames](https://hyperframes.app/), and optionally [Remotion](https://www.remotion.dev/), [Chatterbox](https://github.com/resemble-ai/chatterbox), [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx), Swin2SR, and Depth Anything V2. Bundled Archivo and Instrument Sans fonts are under the SIL Open Font License.

Only download reference videos you are allowed to use, and use them for private style study.
