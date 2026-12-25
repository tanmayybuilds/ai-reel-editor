# Ayush Bhandari Editing Style Spec (`style.md`)

> **Checked again on 19 December 2026.** Use [the corrected guide](Challenge%20Style%20Kit/STYLE-GUIDE.md) where the two differ. Wrong in this file:
> - The `||` gag is a live close-up with a small red icon and the music cut, not a frozen, red-tinted frame.
> - Section 6 points to sounds cut out of the reference videos. Use the original ones in the kit instead.
> - For a new project, use the kit's add-on (`Challenge Style Kit/engine/apply.py`).

> Master style reference distilled from the 6 analyzed YouTube Shorts in `Reference Analysis/`, prepared for fast, consistent reel production in AI Reel Studio.

## Companion Documentation Files
- **[ayushbhandari_styleediting.md](ayushbhandari_styleediting.md)** — Complete 10-factor editing bible (hooks, pacing, zooms, transitions, semantic colors, graphics, memes, SFX, voice modulation, narrative arc).
- **[ayushbhandari_styleediting_recipes.md](ayushbhandari_styleediting_recipes.md)** — Exact reference SFX source timestamps, visual meme archetypes, 9:16 safe-zone coordinates, and FFmpeg / OpenCV / CSS-WAAPI recipes.
- **[Creator-Style-Playbook.md](Reference%20Analysis/Creator-Style-Playbook.md)** — Cross-video summary and video-by-video breakdown across `JzKq2X6yxUE`, `zvwmT4FwnvM`, `jenXmDuH604`, `22SKpVlnMPQ`, `NqBKkMthEXQ`, and `fP6MdtYgGO4`.
- **[JzKq2X6yxUE/ANALYSIS.md](Reference%20Analysis/JzKq2X6yxUE/ANALYSIS.md)** — Frame-by-frame audit and audio DSP deep dive of *"Whatever you draw blindfolded i”ll Buy you!"* (`93.55s`).

---

## 1. Non-Negotiable Editing Rules

1. **Zero Dead Air:** Strip every walk-up, hesitation breath, and wait. Target `0–5` silence gaps `>= 0.12s` across an entire reel (`77.9%–94.6%` of 50ms audio blocks `>-30 dBFS`).
2. **Visual-First Storytelling:** A viewer watching on mute must immediately grasp the rule, score/count, tier, failure, cash payoff, and CTA from HUD counters, color washes, curved yellow arrows, and short keyword callouts.
3. **Never Open on a Static Talking Head (`0–3s` Hook):** Open with rapid tracked prop swaps (`~0.4s` each), escalating match-cuts, a CGI/action hit, or an immediate cold-open payoff + `||` pause freeze gag.
4. **Relentless Cut & Zoom Rhythm:** Target `1.03s–1.67s` median shot length (`23–72` cuts per reel). Contrast scales across every cut (`1.00x ↔ 1.15x ↔ 1.32x`) with snappy `0.10–0.20s` punch-ins on reveals and fast pull-outs for wide reactions / CTAs.
5. **Real 2-Frame Directional Motion Blur (`~70ms`):** Every cutout PNG sticker, timer pill, curved pointer arrow, meme reaction, and subscribe pill enters/exits with directional motion blur (`blur(14px) -> blur(0px)`), never slow linear fades.

---

## 2. Strict Semantic Color Coding

| Meaning / Role | Exact Palette | Usage Rules |
|---|---|---|
| **Primary Speaker (Host)** | `#FFFFFF` (`White`) + thick `#000000` outline | Street banter, questions, narration |
| **Secondary Speaker (Guest / Vendor)** | `#FFE600` (`Yellow`) + `#000000` outline | Guest replies, active top-HUD tile, hand-drawn curved pointer arrows |
| **Money / Positive Deal / Record Win** | `#39FF14`–`#2BFF2B` (`Neon Green` + glow) | Prices won (`₹10`, `₹500`, `₹1,110`), cash notes, `"GO"` start flash, green glow aura |
| **Failure / Rejection / Shock Cost** | `#FF1A1A`–`#E60000` (`Crimson Red` + glow) | Full-frame failure/panic wash, rejection tint, `!!`/`!!!` alerts, high-cost shock, `▶ SUBSCRIBE` CTA |
| **Proof Highlight / Secondary Accent** | `#2CE6FF`–`#3AF2FF` (`Cyan`) | Review-number highlight box, secondary tool callouts, Level-6 tier accent |
| **Awkward / Comedic Anticlimax** | High-contrast **B&W Desaturation** | Deadpan pauses, absurd reveals, punchline freezes |
| **Tier Escalation (`NqBKkMthEXQ` style)** | Yellow → Orange → Amber → Red → Cyan → Neon Purple | Staggered letter-by-letter scaling headings (`LEVEL 2` → `LEVEL 7`) |

---

## 3. Typography & 9:16 Safe Zones (`1080x1920`)

- **Safe Zone:** Keep all captions, HUDs, meme stickers, and CTA pills strictly inside `x: 70–1010 px` and `y: 180–1560 px`. Keep top HUD banners (`scoreHud` / 4-tile progress bars) near `y ≈ 185–295 px` so faces (`y ≈ 520–720 px`) stay completely unobstructed.
- **Two Caption Modes:**
  - *Street / Dialogue Mode:* Uppercase bold condensed sans (`Archivo` 900 italic), thick black stroke (`8–11 px`, `paint-order: stroke fill`), heavy drop shadow, placed at lower-chest/safe level (`y ≈ 1180–1340 px` below hand action / faces or centered `y ≈ 54%` in medium shots), showing `2–4 words` at a time with generous word gap (`.45–.50 em`) so active-word scale pops (`1.07x`) never crowd outlines.
  - *Action / Challenge Mode:* Suppress continuous sentences; pop only `1–2` high-impact keywords, prices, or reactions (`31 RECORD!!`, `1 BAG EMPTY`, `₹1,110`, `7 DAYS`).

---

## 4. Signature Video Effects, Memes & Transitions

- **Freeze-Frame `||` Pause Gag (`JzKq2X6yxUE` `2.6s`):** Snap zoom (`1.14x`), hold frozen frame (`~0.7–0.95s`), add glowing red `||` pause bars + subtle crimson warm tint + record-scratch SFX.
- **Anticipation Rays + White Exposure Flash + Echo Text (`JzKq2X6yxUE` `21.4s`, `88.4s`):** Ramp colored radial streaks `-0.14s` before the cut, then trigger full-frame white exposure bloom (`0.25s`) + scaled ghost echoes snapping onto crisp hero text.
- **Mirrored-Edge Whip Slide (`0.20s`):** Horizontal pan (`BORDER_REFLECT_101`) + 1D horizontal blur peaking at cut midpoint.
- **Horizontal RGB Block Glitch Tear (`0.22s`, `fP6MdtYgGO4` `33.87s`):** Alternating horizontal slice strips (`±4%` width shifts) + R/B channel offset (`~1%` width) bridging abrupt escalation jumps.
- **Failure / Panic Red Wash:** Ramp `rgba(215, 0, 0)` crimson tint over `0.12s` + subtle impact tremor (`shake`) on setback lines.
- **Laser-Eye / Reaction Cutouts (`zvwmT4FwnvM` `11s`):** Keyed comic/reaction cutout sticker popping with `2-frame` blur over open canopy/margin away from subject faces.

---

## 5. Audio Mix & Voice Modulation Targets

- **Loudness:** Normalized to `-10` to `-14 LUFS` (`-12 LUFS` sweet spot for energetic outdoor Hindi street Shorts; `-8.5` to `-12.7 LUFS` across action refs; true peak limited cleanly below clips).
- **Cut-Synced SFX Wall:** Anchor every hard cut, sticker pop, timer tick, flash impact, red panic wash, and B&W comedy gag with layered sub-bass hits (`25–110 Hz`) + high-frequency whooshes/risers/pops (`4.5–16 kHz`) aligned within `±0.25s`. Strip/duck music & sub-bass cleanly under rapid dialogue explanations so chest-mic speech stays crystal clear.
- **Voice `F0` Arc:**
  1. **Hook (`0–5s`):** Bright, elevated pitch (`186.8–224.3 Hz`), loud RMS.
  2. **Banter / Rules:** Natural conversational drop (`147–195 Hz`).
  3. **POV / Story Beat:** Lower, calmer storytelling tone (`~137.9 Hz`).
  4. **Climax / Payoff / CTA:** Steep pitch & energy climb (`198.3–268.2 Hz`, tight compression).

---

## 6. Reference Assets & Studio Implementation

- **Challenge Style Kit Integration (`Editing Style/Challenge Style Kit/`):**
  - Apply to any project with `python "Editing Style/Challenge Style Kit/engine/apply.py" "Raw/<Video>/Edit"` (patches `render_scene.py`, `make_sfx.py`, `assemble.py`, `motion` & `challenge.js`/`challenge.css`).
