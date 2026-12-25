# First-run interview

Ask these **one at a time, in order**. Wait for each answer before you ask the next. Keep it conversational: one short question, then the options with the default marked. If the user says "you decide" or "default", use the default and say what you picked.

Questions marked **[always]** are asked on every branch. The rest are skipped only if `studio.json` already exists and the user says nothing changed.

**Detect, don't ask:** the OS and version, CPU, RAM, GPU, free disk space, and which of git, FFmpeg, Node.js, Python 3.10–3.12, and Chrome are already installed. Report what you found in one line before Q1.

Each answer goes to the field shown as `→ studio.json: field`, or into the brand kit section named.

---

## Part 1: The workstation

**Q1 [always]. Install folder.**
"Where should the studio live? It needs about 2 GB for core tools (up to ~6.5 GB if you add optional local voice cloning and property-tour AI models), plus room for your footage."
Default: `<Documents>\AI Reel Studio` (Windows) or `<Documents>/AI Reel Studio` (macOS/Linux). Skip if already cloned and the user is happy with the folder.

**Q2 [always]. Permission to install system software.**
"Can I install missing system tools (FFmpeg, Node.js, Python 3.11, Chrome) with winget / Homebrew / apt? You may see an admin or password prompt."
Options: yes (default) / no, I'll install them myself (use `-SkipSystem` on Windows / `--skip-system` on macOS/Linux, then give the user `setup/WINDOWS-SETUP.md` or `setup/INSTALL.md`).

**Q3 [always]. Optional extras & extra workflow models.**
"HyperFrames (`0.9.4`) is included in the core install (`Tools\HyperFrames`). Do you also want any of these optional extras?
(a) **HyperFrames GSAP agent skills + Whisper base model** (`-HyperFramesSkills -BaseModel`, ~148 MB) for authoring custom standalone GSAP HTML animations;
(b) **Faceless local voice clone** (`Chatterbox` via `install_voice.py`, ~4.5 GB packages + model, requires `uv`);
(c) **Property Tour AI models** (`Kokoro TTS`, `Swin2SR 4x`, `Depth Anything V2`, ~275 MB);
(d) **Remotion studio** (React video framework, ~300 MB);
(e) **MCP & Publishing Pack** (`-WithMCP` / `setup\install_mcp.ps1`): installs Google Flow MCP (`Tools\flow-mcp` for Veo b-roll), configures ElevenLabs MCP/plugin and Pexels MCP into `.mcp.json`, and sets up `.env` for the Instagram/linked content pipeline (`content-hack-skill`, `ig-*`, `ig-trial-post`)."
Default: none of these (core studio + HyperFrames CLI only). → `studio.json: optional`

---

## Part 2: Creator, personality, branding & logo

**Q4. Name and handle.**
"What is your creator name or brand name, and your main social handle (for example `@yourbrand`)? This replaces all template defaults."
→ `studio.json: creator, handle`; brand kit title.

**Q5. Personality, voice & audience.**
"In one or two lines: what are your videos about, who are they for, and what is your on-camera/script personality? (For example: direct & energetic tech creator, calm educational mentor, witty fast-paced explainer, polished agency voice.)"
→ `studio.json: niche, audience, personality`; brand kit "The look in one line" & "Personality & voice".

**Q6. Platforms and format.**
"Where do you post? Instagram Reels, YouTube Shorts, TikTok, LinkedIn, or several?"
Default: Reels plus Shorts, at 1080x1920, 30 or 25 fps as recorded, -14 LUFS.
→ `studio.json: platforms`; brand kit "Safe area".

**Q7. Spoken language.**
"What language do you speak in your videos? English, Hindi, Hinglish (Hindi plus English mixed), Spanish, or another?"
Set the Whisper code: English `en`, Hindi or Hinglish `hi`, Spanish `es`, and so on, or `auto` for a mix.
→ `studio.json: spokenLanguage, whisperLanguage`

**Q8. Caption language and script.**
"How should captions be written?" Offer options matching Q7:
- the same language in its own script (English; हिंदी in Devanagari),
- **Romanized** (Hindi/Hinglish written in Latin letters, e.g. `"kya aap jaante ho"`, keeping English words in English spelling),
- translated into English.
Default: spoken language in its usual script (Romanized for Hinglish).
→ `studio.json: captionLanguage`; brand kit "Captions".

**Q9. Caption style.**
"Which caption style?
(a) **Two-tier** (default, talking-head look): a small lead line revealing word by word, plus one big gradient hero word per line;
(b) **Karaoke**: the line sits in a frosted pill, each word pops in as spoken, the current word is boxed in your accent colour, and keywords stay coloured, plus a hero word;
(c) **Minimal** (podcast-window look): 2 or 3 small lowercase words at a time, plus serif hero words."
→ `studio.json: captionStyle`; brand kit "Captions".

**Q10. Accent colour.**
"Pick your brand accent colour for hero words, UI highlights, and graphics: **cyan** (`#2EE6FF`), **amber** (`#FFB52E`), **lime** (`#C6FF3A`), your own `#RRGGBB` hex code, or 'derive from my logo'."
Rules to explain: red is reserved for danger/warning/final CTA and green for positive proof/success, so the accent cannot be pure red or green. Text on accent fills is dark. Apply with `apply_branding.py` / `set_accent.py`.
→ `studio.json: accent`; brand kit "Colour".

**Q11. Logo & brand fonts.**
"Do you have a **logo file** (`.png` or `.svg`) and/or **custom brand fonts** (`.woff2`, `.ttf`, `.otf`)?
- If yes, drop your logo as `Brand Kit\logo.png` (or `.svg`) and fonts in `Brand Kit\fonts\`, and choose how to use the logo: (1) end-card / brand badge (`brandLogo`), (2) corner watermark on key beats, or (3) none / monogram badge only.
- If not, I'll generate your brand badge from your initials/handle and use the built-in open-licence pair (**Archivo Black Italic** wide + **Instrument Sans**)."
→ `studio.json: logo, fonts`; brand kit "Logo & Brand Mark" and "Type".

---

## Part 3: Look, feel & reference approval

**Q12. House style.**
"Which reel workflow will you use most?
(a) **Talking head** (default): full-frame you, punch-in camera, motion graphics on spoken words;
(b) **Podcast window**: black canvas, fixed top headline, video window, serif hero words behind you, fire light leaks;
(c) **Faceless / Animated**: no camera needed—your voiceover with animated styles (`01 Mascot Desk`, `02 Cartoon City News`, `03 Build-Up 3D`, `05 Line-Art Story`, `06 Toon World Saga`) or `04 Dark UI Walkthrough`;
(d) **Property tour**: real-estate photo/clip walkthroughs;
(e) Mixed — pick per project."
→ `studio.json: defaultSkill`

**Q13. Background (talking head only).**
"For talking-head backgrounds:
(a) **Your real room, lightly blurred** like a video call (default, natural, hides matte edges);
(b) **Cut out onto a dark studio set** (requires a few seconds of empty frame per recording);
(c) **Plain**: full graded frame with no cutout (best for vertical phone selfies)."
→ `studio.json: background` (`room`, `set`, or `plain`), `bgBlur` (default 5).

**Q14 [always]. Reference videos & explicit approval.**
Before writing `Brand Kit/brand-kit.md`, summarize the **built-in external reference studies already included in this repo**:
- `Editing Style/Reference Analysis/Ready to upgrade your edits/` (talking-head house reference)
- `Editing Style/Reference Analysis/Ref 2026-11-07/` (podcast-window reference)
- `Editing Style/Reference Analysis/Recording 2026-11-02 205203/` (paper-grid editorial reference)
- `Editing Style/Reference Analysis/Creator-Style-Playbook.md` + 6 Shorts studies & `Editing Style/Challenge Style Kit/` (high-retention Challenge Shorts kit)
- `.claude/skills/faceless-reel/styles/` (6 faceless style specs: 5 animated + 1 Dark UI)

Then ask clearly and wait for explicit approval:
"Which reference source do you approve for building your brand kit?
(a) **Use a new / latest reference you provide** — share 1 to 3 reel links or put `.mp4` files in `References\`, and I'll study them fresh with `study_reference.py`;
(b) **Use specific available reference(s) from this repo** — tell me which ones above you want to adopt;
(c) **Blend both** — combine a repo reference baseline with your latest reference;
(d) **None** — build purely from your interview answers and the studio defaults."
*(Only download videos the user has the right to study privately.)*
→ `studio.json: approvedReferences`; `References/` + `Editing Style/Reference Analysis/` + `Brand Kit/brand-kit.md`.

**Q15. Pacing and energy.**
"How fast should edits feel? (a) **Fast and punchy** (default: cut or graphic every 1.5 to 3.5 s, pauses trimmed); (b) **Calm and clean** (longer holds, fewer graphics)."
→ `studio.json: pacing`; brand kit "Pacing".

**Q16. Hard nos.**
"Anything you never want to see? (For example: stock footage, emojis, shaky zooms, specific colours, background music.)"
→ `studio.json: avoid`; brand kit "Avoid".

---

## Part 4: Recording and review

**Q17. How you record.**
"How do you usually record?
- Camera only, or camera plus a **separate voiceover** (phone mic / lav recording, synced automatically)?
- Do you **retake lines**? (I'll compare every take and pick the best.)
- Do you record a few seconds of **empty frame**? (Helpful for room/set matting.)"
→ `studio.json: recording`

**Q18. Sound.**
"Sound effects:
(a) **Layered SFX** on every cut, hero word, card, and tap, mixed under your voice (default);
(b) Subtle, on cuts only;
(c) None.
Music: none unless you supply a track (default), or a generated low drone bed (podcast-window style)."
→ `studio.json: sfx, music`; brand kit "Audio".

**Q19. Review process.**
"I'll open a local storyboard dashboard (`Start Storyboard.cmd` on Windows) for talking-head edits with Approve, Reject, and Feedback on each beat, and render only after you say 'start render'. Keep both approval gates (storyboard before render, and final approval before moving to `Approved Videos`)?"
Default: yes to both.
→ `studio.json: approvals`

**Q20 [always]. Anything else.**
"Anything else I should know? Your standard CTA (for example `'Comment GUIDE'`), words to spell a specific way, or client styles you edit for?"
→ `studio.json: notes`

---

## After the interview

Show the compact confirmation summary (**install folder, tools/optional models, brand/personality/logo choices, and the explicitly approved reference choice**), ask for confirmation (`"Shall I go ahead?"`), then continue with `AGENTS.md` step A4 (install) and step A5 (write profile, run `apply_branding.py`, study any approved new reference, write `Brand Kit/brand-kit.md`).
