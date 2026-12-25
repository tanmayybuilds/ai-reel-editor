"""One-time setup for the cloned voice: make Tools/voice-venv (Python 3.11) with Chatterbox Multilingual.

  Tools/vision-venv/Scripts/python.exe .claude/skills/faceless-reel/scripts/install_voice.py [--test]   (Windows)
  python3 .claude/skills/faceless-reel/scripts/install_voice.py [--test]                              (macOS/Linux)

Needs uv (Windows: winget install --id=astral-sh.uv -e ; macOS: brew install uv). About 1.5 GB of packages now;
the model itself (about 3 GB) downloads on first use.
--test speaks one Hinglish line in the newest sample from 'Raw/Voice Sample/' into Raw/Voice Sample/test-clone.wav.
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
STUDIO = SKILL.parents[2]
VENV = STUDIO / "Tools" / "voice-venv"
PY = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()
    uv = shutil.which("uv")
    if not uv:
        hint = "winget install --id=astral-sh.uv -e" if sys.platform == "win32" else "brew install uv (macOS)"
        raise SystemExit(f"uv not found: install it with '{hint}' or see https://docs.astral.sh/uv/")
    if not PY.exists():
        subprocess.run([uv, "venv", str(VENV), "--python", "3.11"], check=True)
    subprocess.run([uv, "pip", "install", "--python", str(PY), "chatterbox-tts", "soundfile", "setuptools<81"], check=True)
    subprocess.run([str(PY), "-c", "import chatterbox.mtl_tts, torchaudio; print('voice-venv ready')"], check=True)

    paths = STUDIO / "Tools" / "paths.json"
    data = json.loads(paths.read_text(encoding="utf-8-sig")) if paths.exists() else {}
    data["voicePython"] = PY.as_posix()
    paths.write_text(json.dumps(data, indent=2), encoding="utf8")

    if args.test:
        folder = STUDIO / "Raw" / "Voice Sample"
        audio = sorted((f for f in folder.glob("*") if f.suffix.lower() in {".wav", ".m4a", ".mp3", ".ogg", ".opus", ".aac", ".flac"}
                        and not f.name.startswith(("test-clone", "sample-ref"))), key=lambda f: f.stat().st_mtime)
        if not audio:
            raise SystemExit(f"put a voice sample in {folder} first")
        ref = folder / "sample-ref.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio[-1]), "-ac", "1", "-ar", "24000", "-t", "30",
                        "-af", "highpass=f=70,loudnorm=I=-18:TP=-2", str(ref)], check=True)
        jobs = folder / "test-jobs.json"
        jobs.write_text(json.dumps({"sample": str(ref), "language": "hi", "jobs": [
            {"text": "अभी भी हाथ से type कर रहे हो? तो ये सुनो। ये एक ऐसी GitHub repository है जो पूरी तरह से free है।",
             "out": str(folder / "test-clone.wav")}]}, ensure_ascii=False), encoding="utf8")
        subprocess.run([str(PY), str(SKILL / "scripts" / "voice_clone.py"), str(jobs)], check=True)
        print("listen to", folder / "test-clone.wav")


if __name__ == "__main__":
    main()
