# 04 Dark UI Walkthrough

Reference: `References/Faceless Styles/04-dark-ui-walkthrough/` (Hinglish, 93 s, 2.6 words/s). A product walkthrough told
as one scenario ("Misaal ke taur par, do customers table 5 par baithte hain…"), stepping through the app screen by screen,
ending on a brand card and "Details chahiye? Comment SOFTWARE".

## Look
- **Background:** near-black #0B0909 with a slow, soft ember-orange glow and floating bokeh dust. No grid.
- **Devices:** phone, tablet and dashboard mockups, slightly tilted in 3D (perspective rotateX/Y 8–15°), soft shadow,
  gliding in and settling; the screen content animates (list scrolls, a button presses, a counter ticks).
  Floor-plan views as dark isometric planes with glowing nodes.
- **Section tag, top-left:** "• 02 SCAN", red dot + tiny letter-spaced mono caps; the creator's logo top-right.
- **Palette:** black, white text, orange accent #FF5A1F, muted greys; UI screens light cream #F4EFE8 inside dark frames.

## Captions
- Lower middle (y ~1050), 2–4 words, clean geometric sans (medium weight), white with **orange keywords**, no outline.
  Words fade in as they are spoken.

## Motion and pacing
- Continuous camera drift; devices slide between steps; a highlight ring on the button being described.
- One app step per sentence, about 6–8 s each. End: logo lock-up with a 3-node diagram (FLOOR / GUESTS / KITCHEN style)
  → CTA card with a comment-box pill.

## Fit for tech & tool creators
The closest to software walkthroughs (repos, tools, apps) and costs no credits: real screenshots and screen recordings of the
tool go inside the device frames. A strong default for tool/repo reels.

## How we build it (built 24 Nov 2026)
- **Base:** every beat `{"kind": "backdrop"}` with `"noBlur": true`. `render_base.py` draws the `Ember` backdrop when
  `project.json` `"style"` starts with 04 (near-black, drifting ember glow, bokeh, grain).
- **Overlays** (`template/storyboard/styles.js` + `styles.css`, loaded after motion.js):
  - `s4tag` `{num, label}`: "• 05 GITHUB" top-left plus your brand handle from `studio.json` top-right. Put one in every beat.
  - `s4cap` via `words.chunks(beat, keys=[...], y=1440)`: 2-4 word chunks, keywords orange. Use instead of `cap`.
  - `device` `{kind: phone|dash, src, x, y, w, h, rx, ry, top, scroll: {at, to, dur}, marks: [{x,y,w,h,at}],
    taps: [{x,y,at}], url, typeAt, loadAt, title}`: tilted device with a real screenshot; marks/taps in image pixels.
    Phone-width captures (`capture.cjs shot --mobile`, 1170 px wide) suit `phone`; desktop pages suit `dash`.
  - `s4chips` `{y, items: [{text, sub, icon: check|dot, hot, at}]}`, `s4gauge` `{y, size, value, suffix, label, at, dur}`,
    `s4install` `{y, icon, name, sub, button, tapAt, doneAt, done}`, `s4cta` `{y, head: [[w, at, 1?]], keyword,
    pillAt, typeAt, sendAt, dmAt, dmTitle, dmNote}`.
- **Layout:** tag y 190 · device 270–1250 · chips ~1150–1300 · captions 1440.
- **Sound:** `make_sfx.py` has cues for every s4 builder (device whoosh and land, keys, load chime, taps, chip pops,
  gauge ticks, install click and chime, CTA keys, send and DM chime).
- Not built yet: `nodeDiagram` end card (logo with 3 linked nodes). Add it when a reel needs it.
