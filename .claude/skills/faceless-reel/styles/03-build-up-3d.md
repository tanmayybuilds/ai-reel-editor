# 03 Build-Up 3D

Reference: `References/Faceless Styles/03-build-up-3d/` (English, 52 s, 3.3 words/s). An escalation gag: "Why are you
dragging your suitcase? Let's fix that." Each line upgrades one object until it is absurd (suitcase → robot → bed →
hotel), then a punchline loops back to the start ("And there's your actual suitcase… better start dragging").

## Look
- **World:** a realistic-leaning low-poly 3D city street (game-engine look): crossings, stairs, planters, dark glass
  towers with lit windows. One everyman character in a beige shirt.
- **The object** stays in frame and grows: add part → reveal → problem → add part. Small yellow callout labels with a
  leader line name each new part ("CAMERA", "SEAT").
- **Palette:** asphalt greys, dark navy towers, the object's own colour (teal suitcase), yellow #F5D90A for labels.

## Captions
- Lower middle (y ~1000), ALL CAPS condensed bold, white with black shadow, keyword in yellow, 2–3 words.

## Structure
1. Relatable annoyance (1 line). 2. "Let's fix that." 3. Loop: upgrade → new problem, 8–12 times, each faster.
4. Twist that undoes it all. Works for tech too: "Your laptop is slow? Let's fix that…" escalating into a data centre.

## How we build it
- Base: Flow video, one clip per upgrade, the same street and object described identically in every prompt; generate the
  hero object first as an image and use it as the ingredient. The most credit-hungry style (12+ clips) and the hardest
  to keep consistent. Budget re-rolls.
- Overlays: `cap` restyled (caps, yellow keyword), new `calloutLabel` with a leader line.
- Sound: a mechanical clunk/servo on each upgrade, footsteps, a "ding" for the punchline.
