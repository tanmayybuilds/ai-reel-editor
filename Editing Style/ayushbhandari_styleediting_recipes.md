# Ayush Bhandari Style: SFX, Meme & Technical Recipes (`ayushbhandari_styleediting_recipes`)

> **Checked again on 19 December 2026.** Use [the corrected guide](Challenge%20Style%20Kit/STYLE-GUIDE.md) where the two differ. Wrong in this file:
> - Section 1 lists moments to slice sounds from. Use the original sounds in the kit instead: the slices carry his music and voice, and can get a reel claimed or muted.
> - The `||` moment is not a freeze and has no red glow on the face.

Companion implementation guide to [ayushbhandari_styleediting.md](ayushbhandari_styleediting.md). Lists exact source moments in the reference studies for SFX/meme reuse and exact technical parameters for reproducing every visual effect in this studio.

---

## 1. Reusable SFX & Meme Source Index (in `References/`)

*(All verified from `dsp-report.json`, `scene-cuts.txt`, contact sheets, and 12-fps motion strips across the 6 reference videos. Always verify extracted SFX slices by ear before final delivery.)*

### Reference Video Map
- `REF_DRAW` = `References/Whatever you draw blindfolded i”ll Buy you! [JzKq2X6yxUE].mp4`
- `REF_SLEEP` = `References/Asking Strangers to Sleep in their House! [zvwmT4FwnvM].mp4`
- `REF_BALLOON` = `References/Balloon House [jenXmDuH604].mp4`
- `REF_BALANCE` = `References/Whatever you can balance, i’ll buy [22SKpVlnMPQ].mp4`
- `REF_GUN` = `References/I tried every type of Gun! [NqBKkMthEXQ].mp4`
- `REF_WINDOW` = `References/Can You Break an Airplane window？ [fP6MdtYgGO4].mp4`

### Exact SFX Source Moments (for clean slicing/layering)
| SFX Role | Source Video | Window (s) | Measured Signature / Context |
|---|---|---|---|
| **Freeze-gag hit + stop** | `REF_DRAW` | `2.60 – 3.30` | `||` pause meme whip-in + freeze + whip-out |
| **Whip-pan whoosh + bass thud** | `REF_DRAW` | `27.15 – 27.65` | Sub `-15.6 dBFS` + HF whoosh `-24.5 dBFS` (isolated transition) |
| **B&W comedic anticlimax thud** | `REF_DRAW` | `35.80 – 36.40` | Sub `-16.1 dBFS` comedic bass drop |
| **Smoke explosion blast boom** | `REF_DRAW` | `44.95 – 45.75` | Sub `-11.1 dBFS` + HF `-23.1 dBFS` (huge impact) |
| **Review card blur-flash pop** | `REF_DRAW` | `81.20 – 81.75` | Sub `-20.3 dBFS` + HF `-30.6 dBFS` |
| **Offer price flash impact** | `REF_DRAW` | `88.25 – 88.80` | Sub `-20.8 dBFS` + HF `-30.9 dBFS` |
| **Red fail / drop bass hit** | `REF_BALLOON` | `33.30 – 34.40` | Sub `-3.6 dBFS` + HF `-16.6 dBFS` |
| **POV walk-in whoosh+impact** | `REF_SLEEP` | `33.50 – 34.60` | Sub `-11.7 dBFS` + HF `-14.9 dBFS` |
| **Stack-scare / sharp whoosh** | `REF_BALANCE` | `40.90 – 41.55` | HF `-10.5 dBFS` whip/drop scare |
| **Glitch tear + car shatter** | `REF_WINDOW` | `33.80 – 35.10` | RGB glitch transition + shatter SFX |
| **Glass break / heavy hit** | `REF_WINDOW` | `58.00 – 59.20` | Sub `-9.5 dBFS` final impact |
| **Action punch / gun tier hit** | `REF_GUN` | `26.10 – 26.80` | Sub `-2.6 dBFS` heavy bass impact |

### Visual Meme & Graphic Archetypes to Reuse/Generate
1. **Pause Freeze Meme (`||`):** Freeze frame + zoom `1.12x` + red glowing `||` pause bars + subtle red radial glow on eyes/face.
2. **Shock / Alert Exclamation (`!!` / `!!!`):** Red `#FF1A1A` bold comic glyphs with thick black outline (`8px` @ 1080w), popping above head on `0.07s` spring scale (`0.4 -> 1.15 -> 1.0`).
3. **Laser-Eye / Reaction Pop-In:** Cutout meme character or reaction PNG rising behind shoulder with vertical blur + glowing red/orange eyes.
4. **Curved Cartoon Pointer Arrow:** `#FFE600` yellow fill + `#000000` `4px` stroke, flying in along direction vector with motion blur.
5. **Countdown Pill (`00:09`):** Rounded red gradient box (`#FF2A2A -> #B00000`), black border + drop shadow, bold italic white tabular digits, sliding in with horizontal blur.
6. **YouTube `▶ SUBSCRIBE` / `Subscribed` Pill:** Crisp red pill (`#FF0000`) or grey clicked pill with animated cursor click, entering horizontally motion-blurred in bottom-center safe area (`y ≈ 1380–1480`).

---

## 2. Safe Area & Typography (1080x1920)
- **Safe zone:** `x: 70–1010`, `y: 180–1560` (keep captions/badges out of top `180 px`, bottom `360 px` Reels/Shorts UI, and right `70 px` action column).
- **Dialogue Captions:** Centered `y ≈ 1050–1220` (chest level, below mouth), bold condensed/sans uppercase (`Archivo Black` / `Montserrat ExtraBold` / `Impact`-style), thick black stroke (`text-shadow` / `-webkit-text-stroke`) + soft drop shadow.
  - Primary speaker: `#FFFFFF`
  - Secondary speaker / guest: `#FFE600`
  - Money / numbers / positive deal: `#39FF14` (with green outer glow)
  - Danger / cost shock / alert: `#FF2424` (with red outer glow)
- **Keyword Callouts (Non-caption segments):** Centered `y ≈ 980–1200`, only 1–2 punchy words per key idea (`salicylic acid`, `7 DAYS`, `*BROKE*`, `₹125 EACH`).

---

## 3. FFmpeg / OpenCV / CSS-WAAPI Technical Recipes

1. **2-Frame Motion-Blurred Entrance (`~70ms`):**
   - Translate `y: +140px -> 0px` (or `x: -220px -> 0px`) over `0.08s` (`cubic-bezier(0.16, 1, 0.3, 1)`), with directional blur (`blur(0px 14px)` or OpenCV/SVG directional kernel) on frames 0–1, snapping to `blur(0px)` by frame 2.
2. **Anticipation Light Rays + White Exposure Flash + Echo Text:**
   - `-0.15s` before cut: additive radial light streaks (`red` or `green`) fading `0 -> 0.55` opacity.
   - `0.00s` at cut: full-frame white exposure bloom (`brightness(2.8)` / white screen overlay `opacity 0.92 -> 0` over `0.28s`) + 2–3 offset scaled echoes of hero text (`scale 1.0 -> 1.18`, `opacity 0.45 -> 0`) snapping crisp as flash decays.
3. **Mirrored-Edge Whip Slide (`0.20s`):**
   - Horizontal pan offset `dx` ramp with reflected border padding (`cv2.BORDER_REFLECT_101`) + directional horizontal blur kernel (`ksize = 31–45 px` at peak midpoint `0.10s`).
4. **RGB Block Glitch Tear (`0.24s`):**
   - Split frame into `8–14` horizontal strip slices (`slice_h` random `30–140 px`), apply alternating `±40–120 px` horizontal shifts + R/B channel `12 px` offset across `4–6` frames (`~0.16–0.20s`) before locking onto B-roll.
5. **Failure / Rejection Red Tint Wash:**
   - Ramp red color overlay (`rgba(215, 0, 0, 0.45)` blend / `colorbalance` red boost) over `0.15s`, hold for gag (`0.6–1.2s`), snap clean on recovery cut.
6. **Loudness & Mix Target:**
   - Dialogue centered, normalized near `-14` to `-11 LUFS` (hot punchy Shorts range), subtle compression + limiter (`true peak <= -1.0 dBFS`), SFX bursts ducked cleanly under spoken lines (`-10` to `-14 LU` under speech except dedicated hit/transition gaps where SFX can peak up to `-3 dBFS`).
