"""Make the voiceover, one line per group (intro, room-01.., outro), from the "vo" text in plan.json.

Engines (project.json "voiceEngine", or --engine):
  kokoro   free local neural TTS (Tools/models/kokoro). Voices: af_heart, af_bella, bf_emma, bf_isabella, bm_george,
           am_michael ... ; hf_alpha / hf_beta / hm_omega / hm_psi speak Hindi (write the line in Devanagari or Hinglish).
  say      macOS built-in voices (Aman, Tara, Rishi for Indian English; Lekha for Hindi). No download needed.
  recorded the user's own recordings: Raw/<Property>/Voice/intro.m4a, room-01.m4a, ..., outro.m4a (any audio type).

Writes media/vo/<key>.wav (trimmed, 48 kHz mono) and voiceover.json with each line's length.
Then run build_tour.py (or build_tour.py --retime after editing in the editor) so shots fit the voice.

  $py scripts/voiceover.py [--engine kokoro|say|recorded] [--voice af_heart] [--speed 1.0] [--only room-02]
  $py scripts/voiceover.py --list-voices
"""
import argparse, re, shutil, subprocess, sys
from pathlib import Path

import numpy as np

from tourlib import CONFIG, MEDIA, MODELS, PROJ, audio_duration, load, log, save

SR = 48000


def speech_text(text):
    """Write numbers and Indian real-estate shorthand the way a person reads them aloud."""
    t = text
    t = re.sub(r"₹\s?([\d.,]+)\s?(Cr|cr|crore)\b\.?", r"\1 crore rupees", t)
    t = re.sub(r"₹\s?([\d.,]+)\s?(L|Lac|lac|Lakh|lakh|lakhs)\b\.?", r"\1 lakh rupees", t)
    t = re.sub(r"₹\s?([\d,]+)", r"\1 rupees", t)
    t = re.sub(r"\b(\d)\s?BHK\b", r"\1 B H K", t, flags=re.I)
    t = re.sub(r"\bBHK\b", "B H K", t)
    t = re.sub(r"\bsq\.?\s?ft\.?", "square feet", t, flags=re.I)
    t = re.sub(r"\bsqft\b", "square feet", t, flags=re.I)
    t = re.sub(r"\bkm\b", "kilometres", t)
    t = re.sub(r"\bmins?\b", "minutes", t)
    t = re.sub(r"\bRERA\b", "Rera", t)
    t = t.replace("&", " and ").replace("·", ",")
    t = re.sub(r"\|(?![^⟦⟧]*⟧)", ",", t)   # keep the | inside ⟦Roman|देवनागरी⟧ name marks
    t = re.sub(r"(\d),(\d{2,3})", r"\1\2", t)  # 1,050 -> 1050 (spoken as a number)
    return re.sub(r"\s+", " ", t).strip()


def lines_from_plan():
    plan = load("plan.json")
    out = {}
    hook = plan.get("hook") or plan.get("intro") or {}
    if hook.get("vo"):
        out["intro"] = (hook["vo"], hook.get("voSay"))
    for i, sh in enumerate(plan.get("shots") or []):   # reference style: one line per shot
        if sh.get("vo"):
            out[f"shot-{i + 1:02d}"] = (sh["vo"], sh.get("voSay"))
    specs = plan.get("specs") or {}
    if specs.get("vo"):
        out["specs"] = (specs["vo"], specs.get("voSay"))
    for i, r in enumerate(plan.get("rooms") or []):
        if r.get("vo"):
            out[f"room-{i + 1:02d}"] = (r["vo"], r.get("voSay"))
    outro = plan.get("outro") or {}
    if outro.get("vo"):
        out["outro"] = (outro["vo"], outro.get("voSay"))
    return out


def trim_to_wav(src, dst, speed=1.0):
    """Trim leading/trailing silence, resample to 48 kHz mono, optional tempo change."""
    chain = ["silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05",
             "areverse", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08", "areverse"]
    if abs(speed - 1.0) > 0.01:
        chain.append(f"atempo={speed}")
    chain += ["afade=t=in:d=0.02", "areverse", "afade=t=in:d=0.06", "areverse"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", ",".join(chain), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(dst)], check=True)


_kokoro = None


NAME_RE = re.compile(r"⟦([^|⟧]+)\|([^⟧]+)⟧")


def plain(text):
    """⟦Roman|देवनागरी⟧ → Roman (for engines without a Hindi phonemizer)."""
    return NAME_RE.sub(lambda m: m.group(1), text)


def kokoro_say(text, voice, speed, dst):
    """English text with Indian names marked ⟦Roman|देवनागरी⟧. English parts use British-English phonemes for the
    Indian (h*) and British (b*) voices, US phonemes otherwise; marked names use the Hindi phonemizer."""
    global _kokoro
    import soundfile as sf
    from kokoro_onnx import Kokoro
    if _kokoro is None:
        _kokoro = Kokoro(str(MODELS / "kokoro" / "kokoro-v1.0.int8.onnx"), str(MODELS / "kokoro" / "voices-v1.0.bin"))
    en = "en-gb" if voice[0] in "hb" else "en-us"
    tok = _kokoro.tokenizer
    phon, pos = [], 0
    for m in NAME_RE.finditer(text):
        if text[pos:m.start()].strip():
            phon.append(tok.phonemize(text[pos:m.start()], en))
        phon.append(tok.phonemize(m.group(2), "hi"))
        pos = m.end()
    if text[pos:].strip():
        phon.append(tok.phonemize(text[pos:], en))
    phonemes = re.sub(r"\s+([,.:;!?])", r"\1", " ".join(p.strip() for p in phon if p.strip()))
    samples, sr = _kokoro.create(phonemes, voice=voice, speed=speed, is_phonemes=True)
    raw = dst.with_suffix(".raw.wav")
    sf.write(str(raw), samples, sr)
    trim_to_wav(raw, dst)
    raw.unlink(missing_ok=True)


def mac_say(text, voice, speed, dst):
    if sys.platform != "darwin":
        raise SystemExit("the 'say' engine needs macOS; use --engine kokoro")
    raw = dst.with_suffix(".aiff")
    rate = int(175 * speed)
    subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(raw), text], check=True)
    trim_to_wav(raw, dst)
    raw.unlink(missing_ok=True)


def system_say(text, voice, speed, dst):
    """The computer's own speech engine: macOS `say`, Windows SAPI, or espeak-ng on Linux. Offline, free, no model download."""
    raw = dst.with_suffix(".sys.wav")
    if sys.platform == "darwin":
        aiff = dst.with_suffix(".aiff")
        subprocess.run(["say", "-v", voice or "Samantha", "-r", str(int(180 * speed)), "-o", str(aiff), text], check=True)
        raw = aiff
    elif sys.platform == "win32":
        ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              + (f"try {{ $s.SelectVoice('{voice}') }} catch {{}}; " if voice and voice != "default" else "")
              + f"$s.Rate = {int(round((speed - 1) * 10))}; $s.SetOutputToWaveFile('{raw}'); $s.Speak([Console]::In.ReadToEnd()); $s.Dispose()")
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=text, text=True, encoding="utf-8", check=True)
    else:
        exe = shutil.which("espeak-ng") or shutil.which("espeak")
        if not exe:
            raise SystemExit("no built-in speech engine found (install espeak-ng)")
        subprocess.run([exe, "-v", voice or "en", "-s", str(int(165 * speed)), "-w", str(raw), text], check=True)
    trim_to_wav(raw, dst)
    raw.unlink(missing_ok=True)


def recorded(key, dst, speed):
    folder = Path(CONFIG["source"]) / "Voice"
    found = sorted(p for p in folder.glob(f"{key}.*") if p.suffix.lower() in {".wav", ".m4a", ".mp3", ".aac", ".flac", ".ogg", ".opus", ".mp4", ".mov"})
    if not found:
        raise SystemExit(f"no recording for {key} in {folder} (expected {key}.m4a or similar)")
    trim_to_wav(found[0], dst, speed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", choices=["kokoro", "system", "say", "recorded", "none"])
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float)
    ap.add_argument("--only", help="comma-separated line keys to redo")
    ap.add_argument("--list-voices", action="store_true")
    args = ap.parse_args()
    if args.list_voices:
        from kokoro_onnx import Kokoro
        k = Kokoro(str(MODELS / "kokoro" / "kokoro-v1.0.int8.onnx"), str(MODELS / "kokoro" / "voices-v1.0.bin"))
        log("kokoro:", ", ".join(k.get_voices()))
        if sys.platform == "darwin":
            out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
            log("say (Indian):", ", ".join(l.split("  ")[0].strip() for l in out.splitlines() if "_IN" in l))
        return

    engine = args.engine or CONFIG.get("voiceEngine", "kokoro")
    voice = args.voice or CONFIG.get("voice") or ("hf_alpha" if engine == "kokoro" else "Rishi")
    speed = args.speed or CONFIG.get("voiceSpeed", 1.0)
    CONFIG.update({"voiceEngine": engine, "voice": voice, "voiceSpeed": speed})
    save("project.json", CONFIG)

    if engine == "none":  # music-only video: no voice lines, shots get fixed lengths
        save("voiceover.json", {"engine": "none", "lines": {}})
        log("voiceover: off")
        return
    lines = lines_from_plan()
    if not lines:
        raise SystemExit("plan.json has no 'vo' lines")
    only = set(args.only.split(",")) if args.only else None
    (MEDIA / "vo").mkdir(parents=True, exist_ok=True)
    old = load("voiceover.json", {"lines": {}})
    result = {"engine": engine, "voice": voice, "speed": speed, "lines": {}}
    for key, (text, say_override) in lines.items():
        dst = MEDIA / "vo" / f"{key}.wav"
        spoken = speech_text(say_override or text)
        prev = old.get("lines", {}).get(key)
        same_voice = (old.get("engine"), old.get("voice"), old.get("speed")) == (engine, voice, speed)
        keep = prev and dst.exists() and ((only is not None and key not in only) or (only is None and same_voice and prev.get("spoken") == spoken))
        if keep:
            result["lines"][key] = prev
            continue
        if engine == "kokoro":
            kokoro_say(spoken, voice, speed, dst)
        elif engine == "system":
            system_say(plain(spoken), voice, speed, dst)
        elif engine == "say":
            mac_say(plain(spoken), voice, speed, dst)
        else:
            recorded(key, dst, speed)
        dur = round(audio_duration(dst), 3)
        result["lines"][key] = {"text": text, "spoken": spoken, "file": f"media/vo/{key}.wav", "dur": dur}
        log(f"{key:<8} {dur:5.2f}s  {spoken}")
    save("voiceover.json", result)
    total = sum(l["dur"] for l in result["lines"].values())
    log(f"voiceover.json: {len(result['lines'])} lines, {total:.1f}s of speech ({engine}, {voice}). Next: build_tour.py (or --retime)")


if __name__ == "__main__":
    main()
