# Faceless reel styles

Six looks the creator saved as references on 2026-11-24. **Before writing the script for any topic, ask the creator which
style to use** (SKILL.md step 1b). Never pick one silently, even when one fits the topic clearly.

| # | Style | One line | Built mostly from | Flow credits | Fits |
|---|---|---|---|---|---|
| 01 | [Mascot Desk](01-mascot-desk.md) | 2D chibi mascot at the bottom, floating UI icon cards on a warm paper desk, big outlined captions on top | HTML motion graphics + 6–8 mascot poses | low (poses once) | process / problem-solution explainers, Hinglish |
| 02 | [Cartoon City News](02-cartoon-city-news.md) | stylised 3D cartoon city, news source tags, headline stickers, signs on buildings | Flow video plates + news overlays | high | tech/AI news, "what just happened" |
| 03 | [Build-Up 3D](03-build-up-3d.md) | one object keeps getting upgraded in a 3D street until it becomes absurd | Flow video plates, each step a clip | very high | "let's fix that" thought experiments, product ideas |
| 04 | [Dark UI Walkthrough](04-dark-ui-walkthrough.md) | dark ember background, tilted phone and dashboard mockups, numbered section tags | screenshots / captures in device frames | none | tool, app, repo and SaaS walkthroughs, Hinglish |
| 05 | [Line-Art Story](05-line-art-story.md) | black stage, white line drawings, one orange hero, spotlights | SVG / Flow line-art images, animated in HTML | low | founder stories, history, "the man who…" |
| 06 | [Toon World Saga](06-toon-world-saga.md) | second-person epic ("You're X…") flying through many 3D toon sets | Flow video plates | very high, long | big-picture strategy stories, 1–3 min |

Reference videos, frame sheets and transcripts: `References/Faceless Styles/<NN-name>/` (git-ignored, local only).
`References/Faceless Styles/style-board.jpg` shows one frame of each: send it when asking.

## How to ask

1. Send `style-board.jpg` to the creator.
2. Ask with AskUserQuestion. It takes at most 4 options, so offer the 3–4 that fit the topic, recommended one first, and say
   in the question that any of 01–06 can be typed under Other.
3. Record the answer: `new_faceless.py --style 04-dark-ui-walkthrough` writes `project.json` `"style"` and copies the
   style file into the edit folder as `STYLE.md`. Script and storyboard follow it.

## Rules for every style

- These are **styles to adapt, not videos to copy**. Use the format, pacing, composition and caption treatment. Never reuse
  another creator's mascot, characters, logos, brand names or exact layouts. Our mascot and props are our own designs.
- The voice is always the creator's clone (see voice settings in SKILL.md), in Hinglish unless the creator asks otherwise,
  even when the reference is in English.
- Kept from the brand kit in every style: the safe area (x 70–1010, y 180–1560), Romanized Hinglish captions, layered
  SFX, -14 LUFS, a single keyword CTA. The **palette and fonts come from the chosen style** and replace the cyan brand
  look for that reel.
- Flow credits: say the estimated cost and get a yes before generating (SKILL.md 4c). Styles 02, 03 and 06 need it.
- All references are 720x1280 at 30 fps, no hard cuts (motion is continuous: push-ins, pans, dissolves), about -14 LUFS,
  2.6–3.3 spoken words per second.
