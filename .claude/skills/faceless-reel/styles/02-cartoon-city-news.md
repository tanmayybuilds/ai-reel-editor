# 02 Cartoon City News

Reference: `References/Faceless Styles/02-cartoon-city-news/` (English, 52 s, 3.0 words/s). A news recap: what happened,
the numbers, the twist, the open question ("Tell me below").

## Look
- **World:** one stylised low-poly 3D cartoon city under a bright blue sky, toon-shaded, chunky colourful towers. The hero
  subject is a giant tower (a dark server-rack skyscraper) with a sign on top that updates ("NVIDIA CEO: BACK",
  "+$1 TRILLION"). Props tell the story: a soap bubble with a pin about to pop, money raining, a leather jacket on a chair.
- Interior beats: a simple stick figure with a round grey head in an office, doors with "National Security Committee".
- **Palette:** sky blue #4A90E2, building teals, purples and reds, money green #2ECC71, sign black with yellow/green text.

## Overlays (the "news" layer)
- **Source tag, top-left** (y ~180): small dark rounded chip with a red edge, "AP · LAST WEEK" and a tiny sub-line. Changes
  with each fact. Every number on screen gets a source tag. This is what makes it feel credible.
- **Headline sticker, top:** 2 lines, heavy condensed caps, white + yellow, a red underline bar ("AI BUBBLE / READY TO
  POP?"). Used for the hook, the turn and the question.
- **Signs on objects:** black rounded boxes attached to 3D objects ("DELL ···", "CHIP STOCKS +15%"), red stamp
  "REINSTATED", "NOW HIRING" yellow card, "INVESTIGATION: OPEN" red tag top-right.
- **Portrait card:** an illustrated headshot card with a name plate (use an illustration we make, never a real photo
  in this style), labelled "ILLUSTRATION".

## Captions
- Middle of frame (y ~1050), 2–3 words, white heavy rounded sans with dark outline, one keyword in yellow. Replaced per
  chunk.

## Motion and pacing
- One slow continuous camera move per beat (push-in, crane up the tower, orbit); dissolves between beats. Rings and
  sparkles pulse when a number lands.
- About one fact per 2 seconds. Ends on an open question → "Tell me below".

## How we build it
- Base: Flow video clips, one per beat, 4–8 s, all from one locked style prompt ("stylised low-poly 3D cartoon city,
  toon shading, bright blue sky, chunky colourful skyscrapers, soft shadows, vertical 9:16, slow push-in"). Generate the
  hero tower once as an image and use it as the ingredient for continuity. About 8–12 clips per reel.
- Overlays in motion.js: new `sourceTag`, `headline` sticker, `objectSign`, `stamp`; reuse `counter`, `nameCard`.
- Facts must be real and dated; the source tag shows the outlet and date we actually read.
