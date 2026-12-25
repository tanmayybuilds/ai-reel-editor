# Voice: the creator's local clone

Engine: Chatterbox Multilingual (`chatterbox-tts`) in `Tools/voice-venv` (Python 3.11, runs locally on Apple Silicon MPS, CUDA, or CPU). The model (~3 GB) downloads once into the Hugging Face cache. Only ever use a voice sample you own or have explicit permission to clone.

## Install / repair
```
<vision python> .claude/skills/faceless-reel/scripts/install_voice.py          # makes the venv (requires uv)
<vision python> .claude/skills/faceless-reel/scripts/install_voice.py --test   # one test line into Raw/Voice Sample/test-clone.wav
```
- "PerthImplicitWatermarker is None" means `setuptools` is missing (perth imports `pkg_resources`). The installer pins `setuptools<81`.

## The sample
- `Raw/Voice Sample/`: the newest audio file there is used (`test-clone*` and `sample-ref*` are skipped).
- Record 30 s to 2 min of natural speech in a quiet room, no music, no SFX. Chatterbox conditions on the first ~6–10 s.

## Approved settings (project.json `voice`, defaults in new_faceless.py)
| key | value | why |
|---|---|---|
| engine | clone | |
| language | hi | |
| cfg | 0.8 | holds the cloned accent close to the voice sample |
| exaggeration | 0.6 | |
| temperature | 0.8 | |
| speed | 1.15 | the raw clone is ~14% slower than the creator |
| maxPause | 0.12 | the raw clone pauses ~0.8 s; the creator barely pauses |
| maxSpeed | 1.25 | |
| indianEnglish | true | voice_beats refuses Latin letters in tts |

Measured: the creator's real line ran 10.48 s; the tuned clone ran 10.52 s.

## Writing `tts`
- Everything in Devanagari. English words are spelled how an Indian speaker says them:
  गिटहब रिपॉज़िटरी, ओपन सोर्स, कम्प्लीटली फ्री, डाउनलोड, लैपटॉप, फोटोज़, सब्सक्रिप्शन, वॉटरमार्क.
- Acronyms letter by letter: HD → एच डी, DM → डी एम, AI → ए आई, .org → डॉट ओ आर जी.
- Numbers as words: 16 → सिक्सटीन, 53 हज़ार → तिरेपन हज़ार, 75 → पचहत्तर.
- Brand names from `pronunciations.json`. Use a halant (्) or hyphen to stop the extra vowel: अप्-स्केल, not अपस्केल.
  Test a new name once (2–3 spellings, check with Whisper in English mode `-l en`: it should hear the English word),
  then add it to the list.
- Keep `spoken` and `tts` saying the same words, or the captions drift from the voice.
- Fewer question marks in a row read better: "Na subscription, na watermark" beat "Subscription? Nahi. Watermark? Nahi."

## Checking every line (voice_beats.py prints these)
- `beat-xx: cut N s of gibberish after the line (at T s)`: the automatic cut. It uses Whisper's word end plus
  the first pause after it, and a long pause followed by quiet murmur. Expect it on about a third of lines.
- `heard:` is Whisper's Devanagari transcript of the final line. Read it by sound. Missing words, doubled words
  ("एक एक") or extra words mean: reword, or change `seed`, and re-run `--only beat-xx`.
- The cache key is the text plus every voice setting (including `sayVoice`). An unchanged line is reused.

## Fallback if the accent is ever not good enough
IndicF5 (ai4bharat, MIT licence, trained on Indian speech). It's gated on Hugging Face, so the creator has
to log in and accept the terms. It needs a 3–10 s reference plus its transcript, and has been reported to skip words.
