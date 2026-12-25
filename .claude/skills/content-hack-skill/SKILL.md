---
name: content-hack-skill
description: The complete faceless reel content machine, from a topic or GitHub repo to a finished and optionally posted Instagram trial reel. It writes a viral script in your own voice, speaks it in your locally cloned voice (or cross-platform/ElevenLabs voice), lets you pick one of the 6 saved reel styles (5 animated + 1 Dark UI), edits and renders the faceless reel, writes and lints the caption, mixes music/SFX, and optionally posts as a real Instagram trial reel. Use whenever the user says "make a reel", "next reel", "create content", "make a video on X", "viral reel about this repo/tool", "do the whole thing", "content hack", or gives a GitHub repo, AI tool or website to turn into a reel. Also use it for any change to a reel made this way ("make it more viral", "fix the voice", "different style", "add music", "post it").
---

# content-hack-skill

One reel, start to finish. This file is the map; the tools live inside AI Reel Studio, and each stage below names the file with details. Read each stage file when you reach it.

```
topic → 1 research → 2 STYLE (ask) → 3 viral script → 4 voice → 5 visuals → 6 storyboard + QA
      → 7 render → 8 caption → 9 approval → 10 music → 11 post as trial (ig-trial-post) → 12 after
```

Where things are:
- Studio (`$py` = `Tools\vision-venv\Scripts\python.exe` on Windows, `Tools/vision-venv/bin/python` on macOS/Linux). Run edit scripts from `Raw/<Video>/Edit/`.
- Pipeline skill and tools: `.claude/skills/faceless-reel/` (`SKILL.md` has every command).
- The 6 styles: `.claude/skills/faceless-reel/styles/` (`01`–`06`).
- Voice: `references/voice.md`. Script craft: `references/scripting.md`. Editing: `references/editing.md`. Music: `references/music.md`. Worked style-04 example: `references/example-upscayl/`.
- Posting: `.claude/skills/ig-trial-post/` and `Tools/post_trial_reel.py`.
- Brand & voice profile: `studio.json`, `Brand Kit/brand-kit.md`, and `Brand Kit/instagram/voice.md` (copy from `setup/templates/voice-profile.template.md` if missing). Read them before writing a single line.

## The approvals (the creator's rules)

The creator wants it fully automated, with themselves as the only approver:
1. **Style:** they pick one of the 6 for every reel, before the script (stage 2).
2. **The finished reel:** one approval of the final video + caption (stage 9).
3. **Posting:** an explicit yes for that exact reel (stage 11). Approving the edit or picking a track is not a yes to post.

Everything else runs without asking. Send progress in a line or two; don't send drafts unless asked.

## 1. Research (real facts only)

Open the real repo, site or docs (built-in browser, `gh`, or `capture.cjs`). Collect the numbers the
script may use: stars, licence, price of the paid tool it replaces, platforms, the real before/after.
Never invent a number, screen or claim. If a fact can't be checked, leave it out. A number on screen
gets a source.

## 2. Ask for the style

Ask the user which of the 6 saved styles in `.claude/skills/faceless-reel/styles/` fits this topic. Offer the 3–4 styles that suit the topic (recommended first with a one-line reason) and mention any Google Flow credit cost for 02, 03, and 06:

| # | Style | Best for | Cost |
|---|---|---|---|
| 01 | Mascot Desk | process / problem-solution explainers | low (mascot poses once) |
| 02 | Cartoon City News | AI/tech news, "what just happened" | high (Flow video) |
| 03 | Build-Up 3D | "let's fix that" escalation gags | very high |
| 04 | Dark UI Walkthrough | tools, repos, apps (real screens in tilted devices) | none, **built and proven** |
| 05 | Line-Art Story | founder stories, history | low |
| 06 | Toon World Saga | "You're X…" big-strategy epics | very high |

Only style 04 has its builders built so far (`references/editing.md`). Choosing another style means
building its parts first, as its style file lists; say so when offering it.

## 3. Write the viral script

Follow `references/scripting.md`. In short:
- **Three hooks, three different formulas** (ig-reel `hooks.json`), scored with `hookscore.py`. Pick the
  one that stops the scroll *and* gets shared. The proven one: a negative command with a fear of loss
  ("Ruko! Blurry photos delete mat karna.").
- **12-ish beats, 30–35 s**, one idea per beat, and the picture changes on every beat. `beats.py` with no
  beat over 4 s. A payoff the hook promised, shown on screen. One keyword CTA. The last line repeats
  the hook over the same frame so the replay loops.
- The creator's voice: big-brother Hinglish ("bhai", "dekho", "main DM kar dunga"), short punchy lines
  mixed with long ones. Run `/ig-human`. Its VOICE check only counts English pronouns, so ignore a low
  VOICE score on Hinglish, but fix BURSTINESS (vary line length).
- Each beat in `script.json` has `spoken` (Romanized, the caption text) and `tts` (Devanagari for the
  voice, stage 4).

## 4. Voice: the creator's clone

Follow `references/voice.md`. The approved sound (accent test "H"):
- Chatterbox Multilingual, `language hi`, `cfg 0.8`, `exaggeration 0.6`, `temperature 0.8`.
- `tts` fully in **Devanagari, English words spelled the Indian way** (गिटहब, कम्प्लीटली फ्री, एच डी).
  Latin letters sound foreign and get skipped.
- **Pronunciations** from `.claude/skills/faceless-reel/pronunciations.json` (for Hinglish Devanagari `tts`). `voice_beats.py` checks `tts` against the pronunciation list.
- **Pace:** pauses capped at 0.12 s, speed 1.15, matched to the creator's real delivery.
- **Gibberish:** the model sometimes murmurs for 1–4 s after a line. `voice_beats.py` cuts it
  automatically. Read every `cut … gibberish` and `heard:` line. A missing or garbled line gets reworded
  and re-spoken (`--only beat-08`).

```
$py -X utf8 scripts/voice_beats.py            # all lines (cached by text + settings)
$py -X utf8 scripts/voice_beats.py --only beat-08
```

## 5. Visuals

Per the chosen style file. Capture real screens with `capture.cjs` (`--mobile` captures suit phone
frames). Crop real before/after pairs from the tool's own comparisons. Stock (`stock.py`, needs keys in
`.env`) and Flow AI b-roll via the `flow` MCP (`Tools/flow-mcp`; say the credit cost and get a yes) are optional. Look at
every image before using it.

## 6. Storyboard and QA

Write `scripts/build_storyboard.py` with every time taken from `words.py` (`at`, `end`, `words`, `chunks`).
The Upscayl one is the template for style 04. Then:

```
$py -X utf8 scripts/render_base.py --height 1280
node storyboard/server.cjs     # background, keep running
$py -X utf8 scripts/qa_frames.py 0.12 0.5 0.92
```

Look at `analysis/qa/frames.jpg` (split it into 3 crops to read it). Check: text off the safe area,
overlaps (the hook card vs the section tag), empty or over-scrolled screens, captions over key text,
single orphaned caption words, keywords rendering in the right colour. Fix and re-run. `references/editing.md`
lists the bugs already found.

## 7. Render

```
$py -X utf8 scripts/render_base.py --height 1920 && node scripts/render_overlay.cjs && \
$py -X utf8 scripts/make_sfx.py && $py -X utf8 scripts/add_sounds.py && $py -X utf8 scripts/assemble.py
```

Run it in the background. Check the printout: 1080x1920, audio length = video length, **−14.0 LUFS**,
0 black segments, no decode errors. Look at `analysis/export-sheet.jpg`. Version every export (`-v2`),
never overwrite.

## 8. Caption

`/ig-caption`, Job A (the reel carries the hook). The first line is the keyword ask. Up to 5 hashtags. It
must match the **final** script: a stale caption from an earlier draft nearly went out once. Lint with
`caption.py` until READY.

## 9. Approval

Send the export (SendUserFile) with a short list of the hook, length, beats, on-screen facts and their
sources, and what you could not check (you can't hear the voice; Whisper is the only proxy). Wait.
Feedback means editing, re-speaking only the changed lines, re-rendering, and a new version.

## 10. Music

`references/music.md`. Three options: Instagram's own track attached when posting (licensed, but
**unproven together with trial**), royalty-free mixed into the file (needs the Freesound key), or the
creator adds it in the app. Never bake a downloaded trending song into the file. Prefer instrumentals
under a voiceover.

## 11. Post as a trial

Use the **`ig-trial-post`** skill: preflight, dry run, one explicit yes, publish through the route that
really makes trials, verify (`is_shared_to_feed=false`, grid count unchanged, music kept or dropped), and
ask the creator to confirm the Trial label.

## 12. After

- Copy the final export and SRT to `Approved Videos/<Video>/`. Add what this reel taught to
  `Brand Kit/creator-notes.md`, and add any new pronunciation to `pronunciations.json`.
- Report honestly. Anything that went wrong goes on the first line.

## Lessons that cost real time (don't relearn them)

- The API's "published" proves nothing: one post went out normal and silent. Verify, then report.
- On-screen text: at most 6 words per card, the hook card up at frame 1, nothing below y 1440 (the IG UI
  covers it). Captions at y 1290.
- English words written in English letters in `tts` sound foreign and get skipped. Devanagari only.
- The voice cache key includes `sayVoice`: copy voice settings exactly between projects, or every line re-speaks.
- A project made before a template change lacks the new scripts (`add_sounds.py` was missing once):
  copy them in from `faceless-reel/template/`.
- CSS class `key` already means the keyboard key in motion.js. Style keywords use `s4-key`.
- Optional HyperFrames GSAP animations: `Tools/HyperFrames/compositions/reel-9x16.html` -> render to MP4 and pass as a beat `clip` base.
- The posting script verifies the `trycloudflare.com` quick tunnel via `1.1.1.1` DNS when local DNS blocks it.
