# 05 Line-Art Story

Reference: `References/Faceless Styles/05-line-art-story/` (English, 90 s, 2.7 words/s, **landscape 16:9**; we make it
9:16). A founder/underdog story: "Lamborghini once hired a man to sweep their floors…" → rise → twist → lesson
("remember the janitor who built his own supercar company").

## Look
- **Stage:** pure black (first beats on light grey), white thin line-art drawings: buildings, cars, machines, maps.
  Diagonal spotlight beams and a few dust particles.
- **The hero** is the only colour: a simple hooded orange figure (#FF5A1F) with a soft glow. Important objects get an
  orange glow too (the car, the machine).
- Speech bubbles and labels in white outline boxes ("NO.", "TOO RISKY", "TRACTOR MAKER"), checklists with red X and a
  green tick, a price counter in mono ("$695,510").

## Captions
- Top (y ~200), ALL CAPS bold sans, 2–3 words, white with the keyword in orange.

## Motion and pacing
- Lines draw on (stroke animation), the hero walks or slides, the camera slowly pans across a wide drawing. Each beat
  dissolves to the next. Quiet, cinematic; a soft music bed is part of this style (the reference has one).

## How we build it
- Base: black `stage` backdrop with spotlights (new, render_base.py).
- Drawings: SVG line art drawn by us (stroke-dashoffset draw-on) for simple shapes; Flow images ("white line art on
  black, minimal, single stroke weight") for complex ones, traced or used as-is with a glow. The hero figure: one SVG we
  own, reused across reels.
- Overlays: new `bubble`, `checklist`; reuse `counter`, `stamp`.
- Music: Freesound CC0 cinematic/ambient bed at about -22 dB under the voice (stock.py music), plus soft hits.
