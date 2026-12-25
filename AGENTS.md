# AI Reel Studio: instructions for AI agents

This repository is a complete local video-editing studio that an AI agent operates. It turns raw talking-head clips, screen captures, voiceovers, or property photos into finished vertical reels (1080x1920 for Instagram Reels, YouTube Shorts, and TikTok). The agent selects the best takes, syncs separate voiceovers, cuts on whole frames, writes word-timed captions, adds camera moves, motion graphics, and layered sound effects, and presents a storyboard dashboard for approval before final rendering.

Everything core runs locally on the user's own computer. No API keys or paid subscriptions are needed.

**If the user gave you only the link to this repo, read this whole file first, then follow Part A.**

---

## Which part to follow

| Situation | Do this |
| --- | --- |
| The repo is not on this computer yet | Part A, from step A1 |
| The repo is here, but `studio.json` or `Tools/paths.json` is missing | Part A, from step A2 |
| Both exist and `check_setup.py` prints `ready` | Part B (daily use) |

Check setup status with:

```powershell
# Windows (PowerShell)
Tools\vision-venv\Scripts\python.exe .claude\skills\talking-head-reel\scripts\check_setup.py
```

```bash
# macOS / Linux (or system python before the venv exists)
python .claude/skills/talking-head-reel/scripts/check_setup.py
```

---

## Part A: First-run setup

Work through A1 to A7 in order. **Ask the interview questions one at a time** and wait for each answer. Do not dump the whole list on the user. Keep a running summary as you go, and confirm both their **branding choices** and **approved reference source** before you install or write anything.

### A1. Get the repo onto the computer

1. Ask: *"Where should I put the studio? I suggest `<Documents>\AI Reel Studio`."* Use their answer.
2. Make sure `git` exists (`git --version`). If it doesn't, install it (Windows: `winget install Git.Git`; macOS: `xcode-select --install`; Linux: `sudo apt install git`), or ask the user to.
3. Clone the repository:
   ```
   git clone https://github.com/tanmayybuilds/ai-reel-editor.git "<folder>"
   ```
   (Or clone a specific branch with `git clone -b <branch> ...` if given one.)
4. From now on, run every command from that folder (the *studio folder*).

### A2. Interview the user (Personality, Branding, Logo & Reference Approval)

Open `setup/INTERVIEW.md` and ask its questions **one at a time, in order**. Each question says why it matters, what the options are, the default, and where the answer is saved. Detect what you can yourself (OS, CPU, RAM, GPU, free disk, installed tools) instead of asking.

Pay special attention to:
- **Complete Personality, Branding & Logo Setup:** collect the creator's **name**, **handle**, **personality/voice tone**, **accent colour**, **custom fonts** (if any in `Brand Kit/fonts/`), and **logo file** (ask them to drop `logo.png` or `logo.svg` in `Brand Kit/`, or specify whether to use a monogram/no logo).
- **Mandatory Reference Approval Gate (Q14):** this repo includes studied external references in `Editing Style/Reference Analysis/` (plus `Editing Style/Challenge Style Kit/` and `.claude/skills/faceless-reel/styles/`). Present those available references **and** ask if they have a **new/latest reference video**. **Never silently apply any reference.** Ask for explicit approval on whether to:
  1. Study and use a **new/latest reference** they provide (URL or file in `References/`),
  2. Use **specific available reference(s) from this repo**,
  3. Blend both, or
  4. Build purely from their interview answers without a reference.

If this branch already has a filled-in `studio.json`, skip the brand questions and ask only **[always]** questions plus confirm whether anything (branding, logo, or approved references) has changed.

### A3. Confirm the plan (Approval Gate)

Show the user a clear confirmation summary before installing or writing any files:
- Install folder and OS tools to be installed (core ~1.5–2 GB, plus any optional extras they selected: Remotion, Whisper base model, Faceless local voice clone, Property Tour AI models)
- Brand profile: creator name, handle, personality/tone, language, caption style, accent colour, fonts, and logo file
- **Approved Reference Choice:** explicitly state which reference(s) they approved (their new/latest reference, specific repo references, or none)

Ask: *"Shall I install the tools and apply this brand profile and reference setup?"* Install and write nothing before they say yes.

### A4. Install the tools

Read `setup/WINDOWS-SETUP.md` (on Windows) or `setup/INSTALL.md` if anything below fails.

- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File setup\install.ps1
  ```
  (This installs core tools plus **HyperFrames `0.9.4`** in `Tools\node_modules`. Optional flags: `-SkipSystem`, `-WithRemotion`, `-BaseModel`, `-HyperFramesSkills`, `-WithMCP`.)
- **macOS / Linux:**
  ```bash
  bash setup/install.sh
  ```
  (Optional flags: `--skip-system`, `--with-remotion`, `--base-model`, `--hyperframes-skills`, `--with-mcp`.)

Optional workflow models & MCPs (only install if the user opted in during Q3):
- **Faceless local voice clone (Chatterbox):** `<vision python> .claude/skills/faceless-reel/scripts/install_voice.py` (requires `uv`; on Windows `winget install --id=astral-sh.uv -e`).
- **Property Tour AI models (Kokoro, Swin2SR, Depth Anything V2):** `<vision python> .claude/skills/property-tour-reel/scripts/install_models.py`.
- **MCP & Publishing Pack (Google Flow MCP, ElevenLabs MCP, Pexels MCP, `.mcp.json` / `.env`):** `setup\install_mcp.ps1` (Windows) or `bash setup/install_mcp.sh` (macOS/Linux).

The installer is safe to re-run, checks every download against SHA-256, and ends with `check_setup.py`. Installs through `winget`, Homebrew, or `apt` may open an admin/password prompt; tell the user to expect it.

### A5. Write the studio profile, apply branding & study approved references

1. **`studio.json`**: copy `setup/templates/studio.template.json` to `studio.json` at the repo root and fill in every field from the interview (`creator`, `handle`, `personality`, `logo`, `approvedReferences`, languages, `accent`, `fonts`, `defaultSkill`, `background`, `pacing`, `sfx`, `approvals`, `optional`, `notes`).
2. **Place custom brand assets:** ensure any user-supplied logo is saved in `Brand Kit/` (e.g., `Brand Kit/logo.png` or `Brand Kit/logo.svg`) and any custom fonts are in `Brand Kit/fonts/`.
3. **Apply branding, accent colour, logo & fonts to the templates:**
   ```powershell
   Tools\vision-venv\Scripts\python.exe .claude\skills\talking-head-reel\scripts\apply_branding.py
   ```
   (On macOS/Linux use `Tools/vision-venv/bin/python`.) This sets the accent palette across CSS/JS (`set_accent.py`), syncs `Brand Kit/logo.*` and `Brand Kit/fonts/`, and writes `storyboard/brand.json` so every new edit project inherits the user's own identity instead of any default.
4. **Study only approved references:**
   - If the user approved studying a **new/latest reference link or file**, download links with `yt-dlp -P References "<url>"` (after `. .\Tools\Activate.ps1` or `source Tools/activate.sh`, only for videos they have the right to study privately), then run:
     ```
     <venv python> .claude/skills/talking-head-reel/scripts/study_reference.py "References/<file>.mp4" --language <code>
     ```
     **Look at** the generated sheets and `mo-*.jpg` motion runs in `Editing Style/Reference Analysis/<name>/`.
   - If the user approved **available repo references**, open and inspect the specific approved studies under `Editing Style/Reference Analysis/` (and/or `Editing Style/Challenge Style Kit/STYLE-GUIDE.md` or `.claude/skills/faceless-reel/styles/`).
5. **`Brand Kit/brand-kit.md`**: copy `setup/templates/brand-kit.template.md` and fill in every `{{...}}` placeholder using the interview answers, the colour palette printed by `set_accent.py`/`apply_branding.py`, logo rules, and only facts directly observed from the approved reference(s). Delete sections that don't apply.
6. **`Editing Style/New Reel Prompt.md`**: copy `setup/templates/new-reel-prompt.template.md` and fill it in with their language, branding, and approved style preferences.

### A6. Smoke test

```powershell
# Windows
Tools\vision-venv\Scripts\python.exe setup\smoke_test.py
```

```bash
# macOS / Linux
Tools/vision-venv/bin/python setup/smoke_test.py
```

It encodes a test video with FFmpeg, transcribes a speech sample with `whisper.cpp`, runs MediaPipe face detection, and renders a page in headless Chrome through `puppeteer-core`. All four must print `PASS`. Fix anything that fails before reporting success.

### A7. Report

Tell the user, briefly:

- What was installed and where, what passed and what didn't.
- Their profile: creator/brand, handle, personality, language, captions, accent, logo, house style, and which reference(s) were approved and applied.
- **How to start a video:** put the footage in `Raw\<video name>\` (camera file, optional voiceover, and an `Assets\` folder of screenshots and screen recordings), then paste the prompt from `Editing Style\New Reel Prompt.md` into a new chat opened on the studio folder.
- Anything you could not do or verify.

---

## Part B: Daily use

### The skills

The workflows live under `.claude/skills/`. Claude Code loads them automatically. **Other agents (Codex, Cursor, Gemini CLI, Copilot, Antigravity, etc.): before an editing task, open the matching `SKILL.md` and follow it step by step,** reading each `references/*.md` file when the skill says to.

| Skill / Kit | Use it for |
| --- | --- |
| `.claude/skills/talking-head-reel/SKILL.md` | The house style: full-frame talking head with the real room lightly blurred (or a cutout on a dark set, or plain graded phone mode), two-tier or karaoke word-timed captions, punch-in camera, motion graphics on spoken words, layered SFX. Includes a storyboard dashboard with Approve, Reject, and Feedback on every beat. |
| `.claude/skills/podcast-window-reel/SKILL.md` | The "podcast window" look: a black 9:16 canvas, fixed headline, one video window, small lowercase subtitles, serif hero words behind the speaker, fire light-leak transitions, slow-push cards. |
| `.claude/skills/faceless-reel/SKILL.md` | Reels with no camera footage: scripts in your voice, local cloned voiceover (Chatterbox in `Tools/voice-venv`, or cross-platform system/recorded fallback), real page captures (`capture.cjs`), and 6 saved style blueprints (5 completely animated styles `01, 02, 03, 05, 06` + `04 Dark UI Walkthrough`). |
| `.claude/skills/property-tour-reel/SKILL.md` | Property walkthroughs from photos and clips plus listing facts. Beat-cut collage/motion hook + slow narrated tour with 4x AI upscaling (`Swin2SR`), depth parallax (`Depth Anything V2`), local TTS (`Kokoro`), labels, stats, and an agent card with your logo. |
| `Editing Style/Challenge Style Kit/README.md` | Optional high-energy Shorts add-on (`engine/apply.py` on a project): hard cuts, 13 picture FX (`freeze`, `whip_in`, `glitch`, `red_wash`, `bw`, etc.), timers, price cards, HUDs, 35 SFX, 5 music beds, and 12 cartoon reactions. |
| `Tools/HyperFrames/AGENTS.md` | **HyperFrames (`0.9.4`) GSAP/HTML animation studio** (installed with base setup; 9:16 starter at `Tools/HyperFrames/compositions/reel-9x16.html`). Use for standalone GSAP motion videos or to render animated beat clips for `faceless-reel`. |
| `.claude/skills/content-hack-skill/SKILL.md` | End-to-end linked content pipeline connecting topic/repo research → style selection → `ig-reel` + `ig-human` scripting → local clone / ElevenLabs voice → capture / stock / Flow visuals → `faceless-reel` QA/render → `ig-caption` → `ig-trial-post`. |
| `.claude/skills/ig-*/SKILL.md` | Complete Instagram growth & publishing suite (`ig-reel`, `ig-caption`, `ig-human`, `ig-viral`, `ig-plan`, `ig-audit`, `ig-profile`, `ig-carousel`, `ig-story`, `ig-comment`, `ig-dm`, `ig-reply`, `ig-repurpose`, `ig-trial-post` -> `Tools/post_trial_reel.py`), plus bundled ElevenLabs plugin skills. |

### Rules that apply to every edit

1. **Two approval gates.** Show the storyboard before any final render, and render only after the user says so (note: `faceless-reel` and `property-tour-reel` default to one final approval unless the user asks for the storyboard dashboard). Nothing goes into `Approved Videos/` until the user approves the final, because approved videos become style examples for later edits.
2. **Graphics only for spoken words.** Every motion graphic has a trigger word in the dialogue.
3. **Best takes, complete sentences.** Check every take of every line, choose the best one (usually a later take), and never cut mid-sentence.
4. **Real over invented.** Product screens, numbers, and links come from the user's assets or the real page. Flag any on-screen fact that nobody said.
5. **Never delete or overwrite the user's material.** Version every output (`-v1`, `-v2`). Old brand kits are archived, never deleted.
6. **Say what you could not check.** You can't hear the audio, so lip sync, SFX balance, pronunciation, and audio joins need the user's ears.
7. **Follow the profile.** Read `studio.json`, `Brand Kit/brand-kit.md`, and (if present) `Brand Kit/creator-notes.md` at the start of every edit. They override any default in the skills.

### Folder layout

| Path | What it holds | In git? |
| --- | --- | --- |
| `Raw/<Video>/` | Footage, optional voiceover, `Assets/`; each edit project in `Raw/<Video>/Edit*/` | No (only `README.md`) |
| `Exports/<Video>/` | Every render, versioned (`-v1`, `-v2`) plus SRTs | No (only `README.md`) |
| `Approved Videos/<Video>/` | User-approved finals plus their SRTs (local style examples) | No on starter branch (only `README.md`) |
| `References/` | Videos whose style the user wants to study | No (only `README.md`) |
| `Editing Style/` | Reference studies (`Reference Analysis/`), `Challenge Style Kit/`, and `New Reel Prompt.md` | Yes |
| `Brand Kit/` | Your `brand-kit.md`, `logo.*`, `fonts/`, and git-ignored `instagram/` (`voice.md`, `swipe.md`, `log.md`, `plan.md`) | Yes (`README.md` + active kit) |
| `Tools/` | Installed tools (`vision-venv`, `whisper.cpp`, `HyperFrames`, optional `flow-mcp`) plus `post_trial_reel.py`, `pexels-mcp.*`, `Activate.ps1` | Partly |
| `.env` / `.mcp.json` | Local API keys (`PEXELS_API_KEY`, `ELEVENLABS_API_KEY`, `IG_ACCESS_TOKEN`, etc.) and MCP wiring (`flow`, `elevenlabs`, `pexels`) | No (use `.env.example`, `install_mcp`) |
| `setup/` | Installers (`install.ps1`, `install.sh`), `WINDOWS-SETUP.md`, `INTERVIEW.md`, templates, smoke test | Yes |
| `studio.json` | Your studio profile written by the first-run interview | Generated at setup |

### Shell notes

- **Windows PowerShell 5.1:** chain commands with `;` (not `&&`), use `npm.cmd` and `npx.cmd`, and pass multi-line text in single-quoted here-strings. `Set-Content -Encoding utf8` writes a BOM that breaks `json.loads`, so use the Edit tool or Python to write JSON.
- **Python:** always use the venv Python (`Tools\vision-venv\Scripts\python.exe` on Windows, `Tools/vision-venv/bin/python` on macOS/Linux). System Python lacks OpenCV, MediaPipe, and SciPy.
- Run long renders in the background, and watch RAM on 8 GB machines (close other apps; renders use one worker).

### Keeping the studio healthy

- If a script misbehaves on new footage, fix it in the skill's `template/`, not only in the project copy, so the next video benefits.
- After a style change the user approves (a new accent, logo, font, or graphic builder), update `Brand Kit/brand-kit.md` and run `apply_branding.py` / `set_accent.py` on the template.
- To change only the accent later, run `set_accent.py` on the template (or pass `--target "Raw/<Video>/Edit"` for an active project).
