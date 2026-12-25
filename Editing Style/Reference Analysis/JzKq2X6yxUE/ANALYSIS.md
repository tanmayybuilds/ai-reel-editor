# Reference Video Analysis: `JzKq2X6yxUE`

> **Checked again on 19 December 2026.** Use [the corrected guide](../../Challenge%20Style%20Kit/STYLE-GUIDE.md) where the two differ. Wrong in this file:
> - 2.6 to 3.3 s is a live close-up with a red `||`, not a frozen frame, and the face has no red glow.
> - 45.7 s is orange fire with grey smoke, not white smoke.
> - Round 1's timer shows every number from 10 to 01. Round 2 jumps 07 to 03, round 3 jumps 08 to 03.

- **Source:** `https://www.youtube.com/shorts/JzKq2X6yxUE` ("Whatever you draw blindfolded i”ll Buy you!")
- **File:** `References/Whatever you draw blindfolded i”ll Buy you! [JzKq2X6yxUE].mp4`
- **Format:** `2160x3840` (4K 9:16), `29.97 fps`, `93.55s`
- **Evidence inspected:** `sheet-01.jpg`–`sheet-08.jpg`, 24 motion strips (`mo-*.jpg`, `mo-hook-00.00.jpg`, `mo-whip-27.00.jpg`, `mo-boom-44.70.jpg`), 4K single frames (`f001`, `f008`, `f015`, `f022`, `f042`, `f045`, `f046`, `f072`, `f076`, `f083`, `f089`), `scene-cuts.txt`, `silence.txt`, `loudness.txt`, chunked Whisper transcripts, optical-flow motion metrics, and stereo/band audio DSP on `ref-stereo.wav`.

---

## 1. Story & Retention Structure (93.5s)
1. **0.0–6.5s — Visual + Verbal Hook & Rules:** Host walks backward holding a white drawing pad (with 6 tracked product swaps in 2.6s), pauses on a meme freeze gag (`2.6–3.2s`), states the 10-second blindfold rule, and starts Challenge 1.
2. **6.5–27.4s — Challenge 1 (Gold Chain, ₹60,000):** 10s timer speed-jumped (`00:09 -> 00:06 -> 00:04 -> 00:02`), chain gag around neck (`14.1s`), store visit (CaratLane), `₹60,000` shock flash (`21.4s`), payment, hug, whip-pan out (`27.4s`).
3. **27.4–45.5s — Challenge 2 (Nike Air Force 1, ₹8,000):** Fastest pacing (`1.10s` avg shot). Blindfold draw -> `00:00` snap to B&W comedic zoom on weird squiggle (`35.9s`) -> shoe PNG pop (`40.6s`) -> Nike store (`₹8000` + yellow arrow) -> rotoscoped smoke-explosion reaction (`45.0s`).
4. **45.5–62.7s — Challenge 3 (MK Bag -> Comedic Pivot to Sponsor):** Blindfold draw -> MK bag PNG pop (`53.7s`) -> "crush ko gift dena hai" -> glowing hearts + girl peek gag (`56s`) -> "paise ka toh theek hai par thoda personality ko bhi dekh lo" pivot (`58–62.7s`).
5. **62.7–81.4s — Native Sponsor Integration (Muuchstac Ocean Face Wash):** Seamless transition into bathroom demo + ingredient callouts (`salicylic acid`, `niacinamide`, `7 DAYS`) + `AFTER / BEFORE` split screen (`75–80s`).
6. **81.4–93.5s — Social Proof, Offer & CTA:** 3-stage blur-flash Flipkart review card (`15,97,567` ratings highlighted in cyan, `81.4s`) -> twin bottle pop (`86.0s`) -> green radial glow + white flash `₹125 EACH` (`88.4s`) -> "screen pe tag kar diya hai" CTA (`89–93.5s`).

---

## 2. Cuts, Pacing & Camera Movement
- **Cut count:** `72` raw scene triggers (`gt(scene,0.22)`), yielding `63` non-flash shots (`>0.06s`): **min `0.33s`, median `1.07s`, mean `1.48s`, p90 `2.68s`, max `6.24s`**.
- **Zero-dead-air rule:** Only **3** silence gaps `>= 0.12s` at `-32 dB` across `93.55s` (`51.18–51.39s`, `51.80–51.93s`, `84.23–84.42s`). Cuts remove every breath and awkward walk-up step (`15s -> 16s`, `41s -> 42s`, `62s -> 63s`).
- **Time compression during draws:** Instead of showing a full 10s drawing, jump cuts compress the countdown timer (`00:09 -> 00:07 -> 00:06 -> 00:04 -> 00:03 -> 00:02` and `00:10 -> 00:09 -> 00:03 -> 00:02`), cutting closer to the paper as tension rises (`mo-07.77.jpg`).
- **Camera moves & punch-ins (10 fps optical flow):**
  - `141` fast zoom-in bursts (`>+1.5%/0.1s`, up to `+8.75%` per 0.1s at `5.1s` and `+7.63%` at `3.4s`).
  - `72` fast zoom-out bursts (up to `-14.41%` at `13.0s`, `-8.52%` at `3.3s`, `-5.5%` at `2.8s` coming out of the freeze gag).
  - Active handheld wide-angle lens (2-person framing with slight motion energy) + deliberate push-ins onto the drawing pad (`07.8–08.6s`), B&W zoom-out pull (`35.9s`), and cut-matched punch-ins (`85.9s`).

---

## 3. Transitions
1. **White Exposure Flash + Zoom/Echo Blur (`21.4s`, `81.4s`, `88.4s`):** Frame exposure blooms to pure white while foreground/text gets radial/horizontal echo blur, snapping crisp as exposure settles (`f022.jpg`, `f089.jpg`).
2. **Anticipation Light-Ray Ramp (`21.3s`, `88.2s`):** Colored radial streaks (red at `21.3s`, green at `88.2s`) appear ~0.15s *before* the flash impact (`mo-20.60.jpg`, `mo-87.80.jpg`).
3. **Mirrored-Edge Whip Slide / Pull (`27.4s`):** ~0.20s horizontal/pull motion blur with reflected left/right edges (`mo-whip-27.00.jpg`).
4. **3-Stage Background Blur -> Zoom-Pop Card (`81.0–81.6s`):** Underlying footage blurs heavily -> card fades up -> white flash snaps the crisp white review card into place (`mo-80.80.jpg`).
5. **Freeze-Frame Meme Cut (`2.6–3.2s`):** Whip zoom onto face + flash -> frozen hold with red `||` pause icon & red eye glow -> whip zoom back out (`mo-02.30.jpg`, `mo-02.97.jpg`).
6. **Comedic Desaturation Cut (`35.9–37.5s`):** Instant snap to high-contrast B&W on the awkward shoe doodle (`mo-35.60.jpg`).

---

## 4. Motion Graphics, Typography & Compositing
- **3D Perspective-Tracked Pad Swaps (`0.0–2.6s`):** 6 rapid item graphics (PS5 -> iPhone -> card -> Jordan sneaker -> chain -> yellow Lamborghini, ~1 swap every `0.4s`) corner-pinned onto the tilted white pad behind his fingers (`f001.jpg`, `mo-hook-00.00.jpg`).
- **Motion-Blurred PNG Entrances & Exits:** Cutout objects (`NIKE AIRFORCE 1`, `MK` bag, `Muuchstac` bottles) enter/exit over ~2 frames (`~70ms`) with genuine **vertical directional motion blur** (`mo-40.30.jpg`, `mo-53.40.jpg`, `mo-87.80.jpg`).
- **Layered Rotoscoping (`14.1s`, `45.0s`):** Gold chain tucked behind collar curve with outer glow (`f015.jpg`); host rotoscoped cleanly in front of an expanding white smoke-blast cloud (`f046.jpg`).
- **No Full-Sentence Captions — Keyword Callouts Only:**
  - *Ingredient/Claim words:* clean bold sans, white fill, thick black stroke, centered at chest height (`salicylic acid`, `niacinamide`, `f072.jpg`).
  - *Hero shock numbers:* condensed bold display with black outline + colored outer glow (`₹60,000` red, `₹8000` red + yellow curved cartoon arrow, `₹125 EACH` neon green, `7 DAYS` chunky white outlined).
  - *Countdown badge:* red vertical-gradient rounded pill with black border/shadow, bold italic white tabular numerals (`00:09`), sliding in with horizontal motion blur (`mo-06.51.jpg`, `f008.jpg`).
  - *Proof UI:* real Flipkart review screenshot with **cyan highlighter box (`#3AF2FF`)** on `15,97,567` (`f083.jpg`), plus white-bordered horizontal split-screen `AFTER` / `BEFORE` (`f076.jpg`).

---

## 5. Sound Design & Voice Modulation (DSP-Measured)
*(Note: Audio cannot be listened to directly; observations below come from 48 kHz stereo waveform, band-filtered transients, LUFS, and F0 autocorrelation.)*
- **Loudness & Compression:** Integrated `-17.2 LUFS`, `LRA 5.9 LU`, True Peak `+0.7 dBFS`, Crest Factor `20.12 dB`, `77.9%` of 50ms blocks above `-30 dBFS` — an energetic, tightly leveled audio wall.
- **Cut-Synced SFX Layering:**
  - `80` sub-bass (`25–110 Hz`) impact spikes (`32` within `0.25s` of a cut) — largest at the smoke explosion (`-11.1 dBFS` at `45–48s`), whip pan (`-15.6 dBFS` at `27–30s`), B&W cut (`-16.1 dBFS` at `36–39s`), and flash impacts (`-20.3` / `-20.8 dBFS`).
  - `65` high-frequency (`4.5–16 kHz`) whoosh/sparkle transients (`34` within `0.25s` of a cut) — peaking at `-23.1 dBFS` (`45–48s`) and `-24.5 dBFS` (`27–30s`).
  - **Dynamic Mix Stripping during Pitch (`63–84s`):** Sub-bass drops to `-34.5 dBFS` and stereo side (`L-R`) drops down (`-56 to -107 dBFS`) while explaining ingredients/before-after, keeping speech crisp, then slams back with sub+HF bursts at `81.4s` (review card) and `88.4s` (`₹125 EACH`).
- **Voice Modulation (`F0` Pitch & Delivery):**
  - **Mic:** Wireless chest mic (DJI Mic transmitter visible on collar) keeping speech centered in mid-channel.
  - **Hook (`0–6.5s`):** Loudest vocal RMS (`-21.0 dB`), median `F0 = 186.8 Hz`, wide `152.7 Hz` pitch range (`124.7–277.5 Hz`) — strong upward hook inflection.
  - **Challenge 1 (`6.5–27.4s`):** Lower median (`168.4 Hz`, conversational participant back-and-forth), wide `156.3 Hz` spread.
  - **Challenge 2 (`27.4–45.5s`):** Elevated pitch (`193.5 Hz`) and widest vocal loudness dynamics (`std = 4.67 dB`).
  - **Sponsor Pitch (`62.7–81.4s`):** Highest median pitch (`198.3 Hz`) and tightest loudness consistency (`std = 3.79 dB`) — fast, bright, upbeat, zero-hesitation infomercial cadence.
