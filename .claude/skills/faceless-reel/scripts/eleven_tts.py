"""ElevenLabs text-to-speech for the faceless-reel voice step, with a hard credit guard.

The key lives in the studio's git-ignored `.env.local` (made by `npx @elevenlabs/cli onboard init`); it is loaded, never
printed. Free plan (24 Nov 2026): 10,000 characters a month, premade voices only (Voice Library voices return 402).

    from eleven_tts import budget, synth
    left = budget()                                  # characters left this month (API call, free)
    synth(text, out_path, voice_id, model="eleven_v4", stability=0.4, similarity=0.8, language="hi")

CLI:
    python eleven_tts.py budget
    python eleven_tts.py say <voice_id> "<text>" <out.mp3> [--model eleven_v4]
"""
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[4]  # the studio folder (holds .env / .env.local)


def client():
    import os
    from dotenv import load_dotenv
    if (STUDIO / ".env").exists():
        load_dotenv(STUDIO / ".env", override=False)
    if (STUDIO / ".env.local").exists():
        load_dotenv(STUDIO / ".env.local", override=True)  # load BEFORE importing the SDK: it reads the key at import time
    from elevenlabs import ElevenLabs
    return ElevenLabs(api_key=os.environ.get("ELEVENLABS_API_KEY"))


def budget():
    """Characters left in this billing period."""
    s = client().user.subscription.get()
    return int(s.character_limit) - int(s.character_count)


def guard(chars, cap=None):
    """Refuse a request that would exceed what is left, or the per-run cap the creator set (voice.elevenCap)."""
    left = budget()
    if chars > left:
        raise SystemExit(f"ElevenLabs: this needs {chars} characters but only {left} are left this month. Nothing was sent.")
    if cap is not None and chars > cap:
        raise SystemExit(f"ElevenLabs: this needs {chars} characters, over the per-run cap of {cap} (voice.elevenCap). Nothing was sent.")
    return left


def synth(text, out, voice_id, model="eleven_v4", stability=0.4, similarity=0.8, language="hi", fmt="mp3_44100_128"):
    from elevenlabs import VoiceSettings
    kw = dict(text=text, voice_id=voice_id, model_id=model, output_format=fmt,
              voice_settings=VoiceSettings(stability=stability, similarity_boost=similarity))
    if language and model != "eleven_multilingual_v2":
        kw["language_code"] = language
    audio = client().text_to_speech.convert(**kw)
    with open(out, "wb") as f:
        for chunk in audio:
            f.write(chunk)
    return Path(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["budget"]:
        print(f"{budget()} characters left this month")
    elif sys.argv[1:2] == ["say"]:
        _, _, vid, text, out, *rest = sys.argv
        model = rest[rest.index("--model") + 1] if "--model" in rest else "eleven_v4"
        guard(len(text))
        synth(text, out, vid, model=model)
        print(f"wrote {out} ({len(text)} characters)")
    else:
        print(__doc__)
