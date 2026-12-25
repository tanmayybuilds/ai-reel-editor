"""Start a faceless reel: copy the talking-head template (graphics, captions, SFX, assembly) plus the faceless
scripts into Raw/<Video>/Edit, and write project.json. No camera file is needed.

Usage, from the studio folder:
  <venv python> .claude/skills/faceless-reel/scripts/new_faceless.py "Raw/<Video>" [--title "My Reel"]
      [--engine clone|say|recorded] [--sample FILE] [--language hi] [--port N]

Raw/<Video>/ may hold Assets/ (screenshots, screen recordings, your own project clips) and, for --engine recorded,
Voice/<beat-id>.m4a files. Never overwrites: Edit, Edit-v2, Edit-v3 ...
"""
import argparse, json, re, shutil, socket, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL.parent
sys.path.insert(0, str(SKILLS / "talking-head-reel" / "scripts"))
from studio_paths import WINDOWS, chrome, venv_python  # noqa: E402

# Camera-only scripts from the talking-head template that a faceless reel never uses.
SKIP = {"prepare.py", "list_takes.py", "cut_audio.py", "render_scene.py", "__pycache__"}


def free_port(start, studio=None):
    """A port that is free now AND not already given to another project (projects made back to back all got 4320,
    so two storyboard servers fought over one port and a QA run read the wrong reel, 24 Nov 2026)."""
    taken = set()
    if studio is not None:
        # Check one level for creator reels (Raw/<reel>/Edit) and two levels for brand folders (Raw/<Brand>/<reel>/Edit)
        for f in [*(studio / "Raw").glob("*/Edit*/project.json"), *(studio / "Raw").glob("*/*/Edit*/project.json")]:
            try:
                taken.add(int(json.loads(f.read_text(encoding="utf-8-sig")).get("port", 0)))
            except Exception:
                pass
    for port in range(start, start + 400):
        if port in taken:
            continue
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)):
                return port
    raise SystemExit("no free port found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("--title")
    ap.add_argument("--engine", choices=["clone", "say", "recorded"], help="clone = local clone of the creator's voice (default when a sample exists)")
    ap.add_argument("--sample", help="clean 30 s to 2 min recording of the creator's voice (default: Raw/Voice Sample/<newest audio>)")
    ap.add_argument("--language", help="voice model language id (default hi for Hinglish)")
    ap.add_argument("--port", type=int)
    ap.add_argument("--style", required=True, help="the style the creator chose, e.g. 04-dark-ui-walkthrough (see styles/README.md)")
    args = ap.parse_args()
    styles = SKILL / "styles"
    match = sorted(f for f in styles.glob("[0-9][0-9]-*.md") if f.stem == args.style or f.stem.startswith(args.style + "-")
                   or f.stem.split("-", 1)[0] == args.style)
    if len(match) != 1:
        raise SystemExit(f"unknown style {args.style!r}; ask the creator to pick one of: "
                         + ", ".join(f.stem for f in sorted(styles.glob('[0-9][0-9]-*.md'))))
    style = match[0]

    video_dir = Path(args.video_dir).resolve()
    video_dir.mkdir(parents=True, exist_ok=True)
    studio = next((p for p in [Path.cwd(), *video_dir.parents] if (p / "Tools").is_dir() and (p / "Raw").is_dir()), None)
    if studio is None:
        raise SystemExit("run this from the studio folder (the one with Tools and Raw)")
    profile = json.loads((studio / "studio.json").read_text(encoding="utf-8-sig")) if (studio / "studio.json").exists() else {}

    sample = Path(args.sample).resolve() if args.sample else None
    if sample is None:
        folder = studio / "Raw" / "Voice Sample"
        audio = [f for f in folder.glob("*") if f.suffix.lower() in {".wav", ".m4a", ".mp3", ".ogg", ".opus", ".aac", ".flac"}
                 and not f.name.startswith(("test-clone", "sample-ref"))] if folder.is_dir() else []
        sample = max(audio, key=lambda f: f.stat().st_mtime) if audio else None
    engine = args.engine or ("recorded" if (video_dir / "Voice").is_dir() else "clone" if sample else "say")
    if engine == "clone" and not sample:
        raise SystemExit("no voice sample: put one in 'Raw/Voice Sample/' or pass --sample, or use --engine say for a placeholder")

    edit, n = video_dir / "Edit", 1
    while edit.exists() and any(edit.iterdir()):
        n += 1
        edit = video_dir / f"Edit-v{n}"

    title = args.title or video_dir.name
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    shutil.copytree(SKILLS / "talking-head-reel" / "template", edit, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*SKIP))
    shutil.copytree(SKILL / "template", edit, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    browser = chrome(studio)
    config = {
        "title": title,
        "faceless": True,
        "studio": studio.as_posix(),
        "source": None,
        "voiceover": None,
        "assets": (video_dir / "Assets").as_posix() if (video_dir / "Assets").is_dir() else None,
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "language": profile.get("whisperLanguage", "hi"),
        "loudness": profile.get("loudness", -14),
        "voice": {
            "engine": engine,
            "sample": sample.as_posix() if sample else None,
            "language": args.language or "hi",
            # Chatterbox knobs: exaggeration 0.5 is neutral, higher is more animated; cfg lower is slower and steadier.
            "exaggeration": 0.6,
            "cfg": 0.8 if engine == "clone" else 0.5,  # 0.8 holds the creator's accent closest (accent test H, 2026-11-24)
            "indianEnglish": True,  # tts must spell English words in Devanagari; voice_beats.py refuses Latin letters
            "temperature": 0.8,
            "sayVoice": "Rishi",
            "gap": 0.12,
            # Tuned on 2026-11-24 against the creator's VoiceStudio line: the clone talks ~14% slower and pauses ~0.8 s
            # longer, so pauses are capped and the clone runs at 1.15x (10.52 s vs the real 10.48 s).
            "speed": 1.15 if engine == "clone" else 1.0,
            "maxPause": 0.12 if engine == "clone" else None,
            "maxSpeed": 1.25,
        },
        "port": args.port or free_port(4320, studio),
        "chrome": browser.as_posix() if browser else None,
        "whisperModel": profile.get("whisperModel", "ggml-small-q5_1.bin"),
        "export": (studio / "Exports" / video_dir.name / f"{slug}-v1.mp4").as_posix(),
    }
    config["style"] = style.stem
    (edit / "project.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf8")
    shutil.copy2(style, edit / "STYLE.md")
    (edit / "script.json").write_text(json.dumps({"title": title, "beats": []}, indent=2), encoding="utf8")
    board = {"title": title, "creator": profile.get("creator") or "", "handle": profile.get("handle") or "",
             "creatorInitial": ((profile.get("creator") or "").strip()[:1] or (profile.get("handle") or "").lstrip("@").strip()[:1] or "A").upper(),
             "brandLogo": None, "video": "media/rough-cut.mp4", "styleLine": "Faceless: cloned voice, motion graphics, real screens.",
             "note": "voice: " + engine, "duration": 0, "captionLang": "hi-Latn", "beats": []}
    for folder in ("analysis", "media", "media/vo", "storyboard/assets"):
        (edit / folder).mkdir(parents=True, exist_ok=True)
    assets_dir = edit / "storyboard" / "assets"
    for existing in assets_dir.glob("brand-logo.*"):
        board["brandLogo"] = f"assets/{existing.name}"
        break
    if not board["brandLogo"]:
        logo_cfg = profile.get("logo")
        logo_hint = logo_cfg.get("file") if isinstance(logo_cfg, dict) else logo_cfg
        brand_dir = studio / "Brand Kit"
        candidates = ([Path(logo_hint) if Path(logo_hint).is_absolute() else studio / logo_hint] if logo_hint else []) + [
            f for pat in ("logo.*", "brand-logo.*", "logo/*", "brand/*") for f in sorted(brand_dir.glob(pat))
        ]
        for cand in candidates:
            if cand.is_file() and cand.suffix.lower() in {".png", ".svg", ".jpg", ".jpeg", ".webp"}:
                dst_logo = assets_dir / f"brand-logo{cand.suffix.lower()}"
                shutil.copy2(cand, dst_logo)
                board["brandLogo"] = f"assets/{dst_logo.name}"
                break
    (edit / "storyboard.json").write_text(json.dumps(board, indent=2), encoding="utf8")

    name, launcher = ("Start Storyboard.cmd", f'@echo off\r\ncd /d "{edit}"\r\nnode storyboard\\server.cjs\r\npause\r\n') if WINDOWS \
        else ("start-storyboard.sh", f'#!/bin/sh\ncd "{edit}" && exec node storyboard/server.cjs\n')
    for target in (edit / name, studio / name):
        target.write_text(launcher, encoding="utf8", newline="")
        if not WINDOWS:
            target.chmod(0o755)

    print(f"edit folder  {edit}")
    print(f"style        {style.stem} (edit/STYLE.md)")
    print(f"voice        {engine}" + (f" from {sample.name}" if engine == 'clone' else ""))
    print(f"assets       {config['assets'] or 'none (capture.cjs fills storyboard/assets)'}")
    print(f"dashboard    http://127.0.0.1:{config['port']}")
    print(f"export       {config['export']}")
    print(f"next: write script.json, then {venv_python(studio)} -X utf8 scripts/voice_beats.py (from the edit folder)")


if __name__ == "__main__":
    main()
