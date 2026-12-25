# 01 Mascot Desk

Reference: `References/Faceless Styles/01-mascot-desk/` (Hinglish, 56 s, 2.6 words/s). A problem-solution explainer for a
business audience ("proof tha, phir bhi claim haath se nikal gaya…" → system → "Comment PROOF").

## Look
- **Background:** warm off-white paper with a faint grid, a soft peach/orange radial glow behind the mascot, tiny grey
  mono labels scattered around the edges ("TRAY 5", "DESK 2", "PORT 1") that drift slowly. Mood shifts for beats:
  a dark navy starfield for "adhoori", a beige spotlight with sunburst for the turn ("Toh karo kya?").
- **Mascot:** one 2D chibi character, bottom centre (about y 1250–1900), changing pose every line: pointing, hand on
  head, shrug, surprised, thinking. Thick outlines, flat colour. Ours must be an original design (not the reference boy):
  e.g. a builder character in the creator's colours.
- **Props:** flat UI icon cards floating in the upper middle: barcode label, invoice, phone, monitor, CCTV player,
  folder, hourglass, stopwatch, search bar. They pop in, connect with thin blue lines into a network when the system
  is explained, and get a red scanning ring or a red X.
- **Palette:** cream #F3EFE9, ink #1A1A1A, red-orange accent #E8452C, folder yellow #F2B33D, connector blue #3B6FE0.

## Captions
- **Top of frame** (y 180–300), 2–3 words, chunky rounded bold with a thick white outline and a soft shadow, keyword in
  red-orange, the rest white/ink. Each chunk replaces the last.
- In the solution half the caption sits on a **yellow folder tab** label instead.
- Small black pill stamps for asides ("SAB KUCH THA").

## Motion and pacing
- Continuous: props pop with overshoot, the mascot bobs, the whole scene slowly pushes in. No hard cuts; colour-mood
  changes crossfade.
- A pose or prop change on almost every caption chunk (about every 1–1.5 s).

## Sound
- Soft UI pops on every prop, a whoosh on mood changes, a tick for the stopwatch. No music under the voice.

## How we build it
- Base: `backdrop`-style HTML scene (paper grid + glow + drifting labels), one per mood. New: a `paperDesk` backdrop.
- Mascot: generate 6–8 poses once with Flow (image, transparent or plain background, same character sheet prompt), cut
  out, keep in `References/Faceless Styles/01-mascot-desk/mascot/`. Reuse across reels. Costs credits once.
- Props: `appCard`, `notify`, `counter`, `proof`, `timeline` from motion.js, restyled flat; new: `iconCard`, `folderTab`
  caption, `connect` lines.
- CTA: "Comment <KEYWORD>" with a comment-box graphic (`commentSheet`).
