# Writing a script that spreads

Tools: `.claude/skills/ig-reel/` (`hooks.json` with 26 formulas, `hookscore.py`, `beats.py`) and
`.claude/skills/ig-human/` (`humanize.py`, `detect.py`). Voice profile: `Brand Kit/instagram/voice.md`.
Check `Brand Kit/instagram/swipe.md` if you built a swipe file in your niche with `/ig-viral`.

## 1. Find the one true, shareable thing
Every reel needs one concrete thing a viewer can't unsee, taken from the real tool: a 75 px photo that turns
sharp, "16x", "53k stars", "₹0 vs $15/month". Then find the **share trigger**: who forwards this, and why?
(Upscayl: everyone has blurry old photos, and families forward that kind of thing.)

## 2. Three hooks, three formulas, scored
Write the spoken line and the on-screen line for each. Score with
`python .claude/skills/ig-reel/hookscore.py hooks.txt`. Note: it is an English heuristic (Hinglish loses ADDRESS points), so use LENGTH, SPECIFICITY, STAKES, and FRONTLOAD as the signal.
- Keep it short: a 17-word hook scored LENGTH 33. Split it into the hook (≤ 8 words) and a stake line.
- Add a number to the hook or the very next line.
- Winner on Upscayl (62.1): **Negative Command + fear of loss**, "Ruko! Blurry photos delete mat karna."
  It beat "Ye photo sirf 75 pixel ki thi. Ab dekho." (47.6, no stakes) and "Photo HD karne ke paise mat do…" (33.1, vague).
Formulas that suit tool reels: Negative Command, The Replacement, Cold Open Demo, Before And After On Screen,
Time Collapse, The Callout.

## 3. Beat shape (30–35 s, about 12 beats)
```
1  HOOK       the claim, with the hook card on screen at frame 1 (≤ 6 words)
2  STAKE      the number that makes it matter ("16 times tak HD")
3  NAME       "Naam hai X. Completely free. Open source bhi."
4–5 PROOF     the real before → after (split into two beats: "ye photo sirf 75 pixel ki thi." / "Aur ye? X ke baad.")
6  SOCIAL     stars / users, from the real page
7  FEATURE    the one feature that matters most to this audience
8  NO CATCH   "Na subscription, na watermark. Sab kuch aapke laptop pe."
9–10 HONEST   platforms + the real limitation (GPU, etc.); honesty buys trust
11 CTA        "Link chahiye? Comment karo <KEYWORD>, main DM kar dunga."
12 LOOP       repeat the hook over the same frame ("Aur haan, wo blurry photos delete mat karna.")
```
Run `python .claude/skills/ig-reel/beats.py script.txt --target 33`. Split any beat over 4 s, unless the
picture changes inside it (a scroll or a chip landing). Note that beats.py assumes 165 wpm; the clone
speaks about 180.

## 4. Sounds said, not written
- Big-brother Hinglish: bhai, dekho, bas, aur haan, main DM kar dunga. No "game-changer", "unlock", "dive in".
- Vary line length (BURSTINESS): a 2-word line next to a 12-word one.
- `python .claude/skills/ig-human/humanize.py script.txt -o clean.txt --report`, then `detect.py`. Fix
  every flag. Hinglish scores low on VOICE because no English pronouns are counted. That's expected; don't
  anglicise the voice to please it.

## 5. On-screen text is its own script
- ≤ 6 words per card, the hook card at frame 1, nothing below y 1440 and keep clear of the right rail.
- Burned-in captions carry the body (2–4 words per chunk, keywords coloured): most people watch muted first.

## 6. One keyword CTA
One word that's easy to type, said out loud and shown: "Comment karo HD". The DM delivers the link plus a
short setup guide.

## Honesty
No invented numbers, users or results. "53 hazaar se zyada stars" is fine (it's on the page); "lakhs of
people use it" is not (unknown). Nobody can promise millions of views. What raises the odds: a hook in under
2 s, a picture change every beat, a visible payoff, a loop, a share trigger and one easy CTA.
