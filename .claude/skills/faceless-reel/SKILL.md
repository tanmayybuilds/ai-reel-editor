---
name: faceless-reel
description: Make a complete faceless reel from just a topic, a repo or a link. It covers the script in the creator's Hinglish voice, the voiceover in the creator's own cloned voice (local, no API), real screen captures of the page or repo, the creator's own project clips, the studio's approved motion graphics, two-tier captions and layered SFX. It ends with a finished 1080x1920 video for one approval, then a trial-reel post on Instagram. Use it whenever the user says "make a reel about X", "faceless reel", "use my voice", "automate a reel", "no face / without me on camera", or gives a GitHub repo, AI tool or website to turn into a reel without footage. Also use it for feedback on a faceless reel ("change line 3", "faster", "different hook") and for "post it" or "approve" on one.
---

# Faceless reel

The creator doesn't appear on camera. Each reel is:
- **voice:** the creator's cloned voice (Chatterbox Multilingual, local, from their own sample),
- **style:** one of six saved reference styles in `styles/`, chosen by the creator for each reel (step 1b),
- **base picture:** an animated backdrop, real screens and clips, or Flow-generated plates, per the style, behind the studio's motion graphics,
- **captions:** two-tier Romanized Hinglish captions,
- **sound:** layered SFX.

It reuses the talking-head template for the graphics, captions, SFX and assembly. Only the dialogue (`voice_beats.py`) and the base picture (`render_base.py`) are new.

**One approval gate, by default.** The user asked for full automation with only themselves approving (24 Nov 2026). Build the whole reel and run your own QA, then send the finished video plus its Instagram caption and wait. Show the storyboard dashboard only if they ask for it. Nothing goes to `Approved Videos/`, and nothing is posted, until they say so for **this** reel.

## Read first, every time

- `studio.json`, `Brand Kit/brand-kit.md`, and `Brand Kit/creator-notes.md` (if present): the house style, language, personality and handle override any default here.
- `Approved Videos/*/`: any finished reels you approved as style/voice examples.
- `.claude/skills/talking-head-reel/references/storyboard.md` sections 2, 5 and 6: the overlay catalogue and design rules (fields for `cap`, `typer`, `price`, `repoScroll`, `browser`, `duo`, `tiles`, `commentSheet`, `tokenMeter`, `stepRail`, `brandLogo` and more).

## One-time setup

1. `Tools\vision-venv\Scripts\python.exe .claude\skills\faceless-reel\scripts\install_voice.py` (Windows) or `python3 .claude/skills/faceless-reel/scripts/install_voice.py` (macOS/Linux) creates `Tools/voice-venv` (requires `uv`).
2. **Voice sample.** The creator records 1 to 2 minutes of natural speech in their target language, in a quiet room, no music, no SFX, and puts it in `Raw/Voice Sample/`. Then:
   ```
   <vision python> .claude/skills/faceless-reel/scripts/install_voice.py --test
   ```
   It writes `Raw/Voice Sample/test-clone.wav` for the creator to listen to. You can't hear, so ask them. The first run downloads the model (about 3 GB).

## Workflow

`$py` is `Tools\vision-venv\Scripts\python.exe` on Windows and `Tools/vision-venv/bin/python` on macOS/Linux. Run scripts from the edit folder unless noted.

### 1. Research the topic (real facts only)

Open the real repo or page. Use the built-in browser, `gh`, or `capture.cjs` (step 4). Collect what the script may claim:
- what it does, stars, license, price of the paid tool it replaces, install steps, links.

Never invent a number, feature or screen. If a fact is uncertain, leave it out or flag it in the delivery message.

### 1b. Ask the creator for the style (always, before the script)

There are six saved reference styles in `styles/`. Never pick silently.
1. Read `styles/README.md`. Summarize the six styles (or open `References/Faceless Styles/style-board.jpg` if present).
2. Ask the creator which style suits this topic (recommend 3–4 options first with a one-line reason, and note any generative-video credit cost for 02, 03 and 06).
3. Wait for the answer. Then read that style's file in full: it sets the look, palette, caption treatment, pacing,
   structure and which builders to use. It overrides the studio accent for this reel (see the README's rules).

### 2. Write the script

Use the creator's `studio.json` personality, language and hook style: write three hook options, and pick the strongest.
- **Length:** 30 to 45 s, 6 to 10 beats. One beat is one line or sentence pair, about 3 to 6 s.
- **Shape:** hook → name reveal → the one big benefit → proof stack (free, open source, local, no API key) → quick steps → keyword CTA ("Comment kar do X").
- **Each beat in `script.json`:**

```json
{"id": "beat-03", "title": "Name reveal",
 "spoken": "To is repository ka naam hai Handy.",
 "tts": "तो इस रिपॉज़िटरी का नाम है हैंडी।",
 "base": {"kind": "image", "src": "handy-readme.png", "layout": "window", "y": 210, "h": 1000, "from": 0, "to": 2400},
 "noBlur": false, "speed": 1.0, "seed": 1}
```

- **`spoken`:** Romanized Hinglish, exactly as captioned. This is the caption text and the SRT.
- **`tts`:** what the voice model reads.
  - Write **everything** in Devanagari, English words too, spelled the way an Indian speaker says them: गिटहब रिपॉज़िटरी, ओपन सोर्स, कम्प्लीटली फ्री, डाउनलोड, लैपटॉप, विस्पर फ्लो. The creator approved this (accent test H): Latin letters come out with a foreign accent, and the model sometimes skips them. `voice_beats.py` refuses Latin letters in `tts` for the clone (`voice.indianEnglish`).
  - Spell acronyms letter by letter: HD -> एच डी, DM -> डी एम, .org -> डॉट ओ आर जी.
  - Write numbers as words ("fifteen dollar").
  - Commas and full stops make pauses.
  - Leave it out and `spoken` is used, which sounds anglicised.
- **`base`:** see `render_base.py` for the fields.
  - `backdrop`: the animated cyan set.
  - `clip`: a screen recording or the creator's project clip. `layout: window` puts it in a rounded card; `full` makes it full-bleed over a blurred fill.
  - `image`: a screenshot. Tall pages scroll from `from` to `to` px.
- **Optional per-beat fields:**
  - `speed`: up to 1.12. Use it to tighten a slow line.
  - `seed`: change it to re-roll a badly spoken line.
  - `maxSeconds`: squeezes a line, up to `voice.maxSpeed`.
  - `gap`: the pause after the line.

Write the Instagram caption too: `/ig-caption` (first 125 characters carry the hook, keyword CTA, 3 to 5 on-niche hashtags; never #gucci-style off-niche tags), then `/ig-human` to strip AI tells. Save it as `Raw/<Video>/caption.txt`.

### 3. Start the project

From the studio folder:

```
$py .claude/skills/faceless-reel/scripts/new_faceless.py "Raw/<Video>" --title "<Reel title>" --style <chosen, e.g. 04>
```

- `--style` is required: it records the creator's choice in `project.json` and copies the style file to `STYLE.md` in
  the edit folder. Follow `STYLE.md` for every beat.

- It uses the newest file in `Raw/Voice Sample/` with engine `clone`.
- `--engine say` gives a macOS placeholder voice (Rishi), for testing before a sample exists. Say so if you use it.
- Put the creator's own clips and screen recordings in `Raw/<Video>/Assets/` first.

### 4. Capture the real screens

```
node scripts/capture.cjs shot   https://github.com/owner/repo repo.png --mobile --full
node scripts/capture.cjs shot   https://site.com site.png --mobile
node scripts/capture.cjs scroll https://github.com/owner/repo repo-scroll.mp4 --mobile --secs 6 --to 2600
node scripts/capture.cjs shot   https://github.com/owner/repo readme.png --el "article.markdown-body" --width 900
```

- `--mobile` gives big, sharp text that reads on a phone. A full desktop screenshot is too small.
- Look at every capture before using it (open the image). Crop with ffmpeg if needed.
- Public pages only. Never log in, and never capture private data.

### 4b. Stock media, sound effects and music (optional)

The house style is **real screens first**: `studio.json` and the brand kit list "stock footage" under avoid. Use stock only for:
- a cutaway where no real screen exists (hands typing, a blurry old photo, a server room),
- an extra sound the synthesized SFX don't cover,
- a music bed when the user asks for one.

Keys go in the studio's `.env`; copy `.env.example`. The file is git-ignored, so never commit, print or share it. Check the keys with:

`$py ../../../.claude/skills/faceless-reel/scripts/stock.py check`


Run these from the edit folder (`$py` = `Tools\vision-venv\Scripts\python.exe` on Windows, `Tools/vision-venv/bin/python` on macOS/Linux):

```
$py ../../../.claude/skills/faceless-reel/scripts/stock.py video "typing on laptop" --n 2 --orientation portrait   # Pexels + Pixabay
$py ../../../.claude/skills/faceless-reel/scripts/stock.py photo "old blurry family photo" --n 2
$py ../../../.claude/skills/faceless-reel/scripts/stock.py sfx "camera shutter" --n 2 --max-dur 2                 # Freesound, CC0
$py ../../../.claude/skills/faceless-reel/scripts/stock.py music "lofi chill beat" --n 1 --min-dur 40 --license by
```

Add `--list` to look at results first. Every download is logged in `credits.json`: author, licence and page. Look at each file before using it: open a frame or the image.

- **Video or photo:** use it as a beat base, `{"kind": "clip", "src": "stock/<file>.mp4", "layout": "full"}`.
- **A stock sound:** add `"sounds": [{"src": "sfx/<file>.mp3", "at": <words.at(...)>, "gain": -6}]` to the beat in `build_storyboard.py`. Put it on a spoken trigger word, like the graphics.
- **A music bed:** add top-level `"music": {"src": "music/<file>.mp3", "gain": -20}`.
- Then run `$py -X utf8 scripts/add_sounds.py` after `make_sfx.py`.

Freesound sounds are CC0 by default. `--license by` adds CC-BY, which **requires credit**. NonCommercial sounds are never fetched. Pexels asks for photographer credit where possible. Put any required credits from `credits.json` at the end of the caption, and say so in the delivery message.

### 4c. AI-generated b-roll with Google Flow (optional)

If the `flow` MCP server (`Tools/flow-mcp`, configured with `setup\install_mcp.ps1` / `setup/install_mcp.sh`) is connected in your AI client, it drives Google Flow (Veo) through your signed-in Google account and daily Flow credits.

- **When to use it:** for cutaways that can't be captured, such as a stylised scene or an abstract "AI" visual.
- **Rules:**
  - Never for product screens, numbers or results. Those must be real.
  - It spends the user's Flow credits, so say how many shots you will make before you start.
  - Let the user handle Google sign-in themselves; never ask for or type their Google password.
- **Export:** download the finished clips into `storyboard/assets/stock/`, use them as `clip` bases, and flag them as AI-generated in the delivery message.

### 4d. Custom GSAP animations with HyperFrames (optional)

`Tools/HyperFrames/` ships **HyperFrames (`0.9.4`)** + bundled `gsap.min.js` and a 1080x1920 vertical starter (`Tools/HyperFrames/compositions/reel-9x16.html`) for bespoke GSAP/HTML animations:
- Author deterministic GSAP timelines in `Tools/HyperFrames/compositions/`, check with `Tools/node_modules/.bin/hyperframes lint` (or `npm.cmd run check`), and render with `npm.cmd run render` (add `--base-model` in setup if using HyperFrames transcription).
- Copy the rendered `.mp4` into `storyboard/assets/hyperframes/` and use it as a beat's `clip` base (`{"kind": "clip", "src": "hyperframes/<clip>.mp4", "layout": "full"}`) under your captions and stereo SFX.

### 5. Voice and word timing

```
$py -X utf8 scripts/voice_beats.py                 # all lines
$py -X utf8 scripts/voice_beats.py --only beat-04  # re-speak one line after an edit
```

**Read the `heard:` line for every beat.** Whisper hears Hindi in Devanagari, so read it by sound. If a word is missing, doubled or wrong, fix the beat's `tts` or change its `seed`, then re-run with `--only`.

The clone takes roughly 1 to 3× real time on CPU/GPU. Run long jobs in the background.

### 6. Build the storyboard

Write `scripts/build_storyboard.py`. `.claude/skills/content-hack-skill/references/example-upscayl/build_storyboard.py` is a worked style-04 example. The `words.py` helpers:

- `at(beat, "word", lead=0.1)`: when a word is spoken.
- `caps(beat, ["HERO", "WORD"], y=1130, start="To")`: two-tier captions covering every spoken word, one per hero word.
- `end(beat)`.

Faceless design rules, on top of the talking-head ones (graphics only on spoken trigger words, one accent per caption, safe area x 70–1010 and y 180–1560):

- **Every beat needs a visual, not just a caption.** With no face, a backdrop plus a caption reads as empty; the test reel proved it. Each beat carries a card, page, clip or full graphic.
- **Reuse approved builders:**
  - `typer` for typing or question hooks.
  - `price` for paid-tool strikes.
  - `repoScroll` or `browser` for a repo or link.
  - `duo` for open source plus free.
  - `tiles` or `stepRail` for steps.
  - `tokenMeter` or `counter` for big numbers.
  - `commentSheet` for the CTA.
- **Layout:** when the base is a window at y 210 to 1210, put captions at y 1250 to 1290. On a backdrop beat, cards sit at y 800 to 1000 and captions at y 1130.
- **Vary the layout on every beat.** Two neighbours never share the same base and layout.
- **Hook motion in the first 0.3 s.** The hook, the name reveal, the link and the CTA get the richest graphics.

### 7. Preview and QA

```
$py -X utf8 scripts/render_base.py --height 1280
node storyboard/server.cjs            # background; keep it running for the overlay render
$py -X utf8 scripts/qa_frames.py 0.12 0.5 0.9
```

Look at `analysis/qa/frames.jpg`. It is drawn by the real render path. Check for:
- collisions,
- text off the safe area,
- empty beats,
- unreadable screenshots,
- captions over a card's key text.

Fix, and run it again.

### 8. Final render

```
$py -X utf8 scripts/render_base.py --height 1920
node scripts/render_overlay.cjs
$py -X utf8 scripts/make_sfx.py
$py -X utf8 scripts/add_sounds.py     # stock sounds and music from 4b; harmless when there are none
$py -X utf8 scripts/assemble.py
```

Run these in the background. Read `assemble.py`'s checks and look at `analysis/export-sheet.jpg`.

### 9. The approval

Send the export (SendUserFile, `display: render`) and `caption.txt`. Include:
- the length,
- the beats in one line each,
- every on-screen fact and where it came from,
- anything you couldn't verify. You can't hear the clone, the pronunciation or the SFX balance. The whisper evidence is your only proxy, so say that.

Then stop and wait.

- **Feedback:** edit `script.json` and `build_storyboard.py`, re-speak only the changed lines (`--only`), and re-render. Version the export (`-v2`), never overwrite.
- **Approval** ("approved"):
  1. Copy the export and SRT to `Approved Videos/<Video>/<slug>-final.mp4`, and add any style notes to `Brand Kit/creator-notes.md`.
  2. Only post externally (e.g. via the `ig-trial-post` skill and `Tools/post_trial_reel.py`) if the user explicitly configures `.env` and gives a direct yes for that exact reel.

## Hard-won rules

- **Captions are Romanized and the voice reads Devanagari.** Keep `spoken` and `tts` saying the same words, or the captions drift from the voice.
- **Word times are estimates.** They are spread across the voiced audio by syllable weight. They land within about 0.15 s, which is fine for lead words. For a hero word or graphic that must hit exactly, check the evidence or the QA frames.
- **The dashboard's `qa_sheet.cjs` can show the wrong moment** while card videos play. Use `qa_frames.py`.
- **Re-runs are cheap.** `voice_beats.py` reuses every line whose text and voice settings didn't change, `render_base.py --only` re-renders only some beats, and `build_storyboard.py` re-times everything from `words.json`.
- **The voice is the creator's identity.** Use the clone only for the creator's own reels, never for client work or for anyone else's words, and never to say something the creator hasn't approved.
- **Never delete or overwrite the user's material.** Version exports, and keep old projects.

## Bundled files

- `scripts/new_faceless.py`: creates `Raw/<Video>/Edit` (talking-head template minus the camera scripts, plus the faceless scripts).
- `scripts/install_voice.py`, `scripts/voice_clone.py`: the voice venv and the clone engine (`Tools/voice-venv`).
- `scripts/stock.py`: Freesound, Pexels and Pixabay search and download, with `credits.json`. It uses only the Python standard library, and the keys live in `.env`.
- `template/scripts/add_sounds.py`: layers stock sounds and a music bed onto `media/sfx.wav` (safe to re-run).
- `template/scripts/`:
  - `voice_beats.py`: the voice, word times, evidence and timing.
  - `render_base.py`: the backdrop, clips and screenshots, with the blur-in.
  - `capture.cjs`: page shots and scroll recordings.
  - `words.py`: storyboard helpers.
  - `qa_frames.py`: the true QA sheet.
