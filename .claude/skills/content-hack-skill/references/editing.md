# Editing: the faceless pipeline and style 04

The full command reference is `.claude/skills/faceless-reel/SKILL.md`. This file covers what
matters for the styles and the bugs already found.

## Start a project
```
$py .claude/skills/faceless-reel/scripts/new_faceless.py "Raw/<Video>" --title "<title>" --style 04
```
This copies the talking-head template, then the faceless template on top (`styles.js`, `styles.css`,
`index.html`/`render.html` that load them, `voice_beats.py`, `render_base.py`, `assemble.py`, `words.py`,
`add_sounds.py`, `capture.cjs`, `qa_frames.py`). It writes `STYLE.md` into the edit folder, plus `project.json`
with `"style"` and the voice settings. To reuse an old project's voice lines, copy `media/vo/*.raw.wav` and
`*.key`, and keep the voice block identical (including `sayVoice`).

## The layers
- **Base** (`render_base.py`, Python/OpenCV): the backdrop per style (`"style"` starting with 04 gives `Ember`:
  near-black, drifting ember glow, bokeh, grain), or clips and images in cards.
- **Overlay** (HTML in `storyboard/`, rendered frame by frame by puppeteer into a transparent `overlay.mov`): every
  graphic and caption. Builders are in `motion.js` (the house builders) and `styles.js` (style builders).
  Overlay times are relative to the beat.
- **Sound:** `make_sfx.py` (synth SFX per overlay type, with cues for every s4 builder), then `add_sounds.py`
  (stock sounds and an optional music bed), then `assemble.py` (mix, then loudness-matched to −14 LUFS for faceless).

## Style 04 builders (`styles.js`)
| type | what | key fields |
|---|---|---|
| `s4tag` | "• 05 GITHUB" top-left + your handle | num, label |
| `s4cap` | 2–4 word captions, orange keywords (via `words.chunks(beat, keys, y=1290)`) | words [[w, at, 1?]] |
| `s4head` | big hook card, all words visible at `in`, keywords pulse when spoken | y (262), words |
| `device` | tilted phone or dash with a real screenshot | kind, src, x, y, w, h, rx, ry, top, scroll{at,to,dur}, marks[{x,y,w,h,at}], taps[{x,y,at}], url/typeAt/loadAt, src2+wipeAt (blurry→sharp wipe), enter:false (hold across beats), t0 (beat start, for seamless drift) |
| `s4chips` | dark glass chips; hot = orange | y, stack, big, items[{text, sub, icon check/dot/x, tone red, hot, at, strikeAt}] |
| `s4gauge` | orange ring counting to a value | y, size, value, suffix, label, at, dur |
| `s4install` | app card: tap Download → progress → done | y, icon, name, sub, tapAt, doneAt, done |
| `s4cta` | heading + comment pill types the keyword + DM arrives | y, head, keyword, pillAt, typeAt, sendAt, dmAt, dmTitle |
Marks and taps are in image pixels, so they scroll with the screenshot.

Layout (1080x1920): tag y 190 · hook card y 262 · device 260–1130 · chips ~1150–1250 · captions 1290 · nothing below 1440.

## Bugs already found (and fixed)
- Keyword spans shown as dark boxes: the `key` class clashed with motion.js's keyboard key. Use `s4-key`.
- One-word orphan captions ("karo,"): `chunks()` now lets a chunk take one more word when the next word ends in punctuation.
- Hook headline over the section tag: the card sits at y 262.
- Three-line hook card overlapping the device in the loop beat: reuse beat 1's 6-word card (`HOOK_CARD`).
- Cream band under short images in dash frames: size the dash height to the image (bar ~78 px + image).
- A phone over-scrolled into empty page space: check the scroll target against the screenshot.
- A device drift that jumped between held beats: pass `t0` (the beat start) and `enter: false`.
- New overlay types are silent until `make_sfx.py` has cues for them (the talking-head template has s4 cues now).
- A beat-start frame looks empty while things fade in: it's a 0.25 s entrance, which is fine.

## Building another style (01, 02, 03, 05, 06)
Read its style file (`references/styles/`). Add its backdrop class to `render_base.py` `BACKDROPS`, add its
builders to `styles.js`/`styles.css` (prefix them per style, e.g. `s1…`), add SFX cues to `make_sfx.py`,
then update that style file's "How we build it" with what now exists. Flow-generated plates (02, 03, 06) cost
credits: say the estimate and get a yes first.

## QA rhythm
Preview at 1280 → `qa_frames.py 0.12 0.5 0.92` → split the sheet into 3 crops (ffmpeg crop 1080x2560) and read
each → fix → final render at 1920 → `export-sheet.jpg`. Export checks: −14.0 LUFS, true peak under −1.5, A/V
lengths equal, 0 black segments, no decode errors.
