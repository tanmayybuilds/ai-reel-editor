"""Add the challenge style to one edit project. Run it after new_project.py:

  python "Editing Style/Challenge Style Kit/engine/apply.py" "Raw/<Video>/Edit"

It only ever touches that project copy, never the house template. Every file it changes is first saved as <file>.before-challenge.
Safe to run again: a second run refreshes the kit files and leaves the patches alone."""
import shutil, sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if len(sys.argv) != 2:
    raise SystemExit(__doc__)
edit = Path(sys.argv[1]).resolve()
if not (edit / "project.json").exists() or ".claude" in edit.parts:
    raise SystemExit(f"{edit} is not an edit project (no project.json)")

PATCHES = {
    "scripts/render_scene.py": [
        ("from project import CONFIG,", "import challenge_fx\nfrom project import CONFIG,"),
        ('SW, SH = CONFIG["sourceSize"]', 'SW, SH = CONFIG["sourceSize"]\nHDR = challenge_fx.hdr_filter(SOURCE)'),
        ('           "-frames:v", str(count), "-f", "rawvideo"', '           *HDR, "-frames:v", str(count), "-f", "rawvideo"'),
        ('([] if b.get("noBlur") else [0])', '([] if b.get("noBlur", True) else [0])'),  # this style cuts hard; no soft focus on a cut
        ("    track = load(\"analysis/face-track.json\")", "    effects = {b[\"id\"]: b.get(\"fx\", []) for b in board}\n    track = load(\"analysis/face-track.json\")"),
        ("        index = 0\n", "        index, fx_state = 0, {}\n"),
        ("                enc.stdin.write(img.tobytes())", "                img = challenge_fx.apply(img, t, effects[beat[\"id\"]], fx_state, w, h)\n                enc.stdin.write(img.tobytes())"),
    ],
    "scripts/make_sfx.py": [
        ("    if index:\n        add(\"cut whoosh\"", "    if beat.get(\"hardCut\", True):\n        pass  # challenge style: a cut only gets a sound when something happens on it\n    elif index:\n        add(\"cut whoosh\""),
        ("track = track[:int(total * SR)]\n", "import challenge_sound  # noqa: E402\nchallenge_sound.mix(track, board, SR, EDIT / \"media\", counts)\n\ntrack = track[:int(total * SR)]\n"),
    ],
    "scripts/assemble.py": [
        ('"sfx.wav", "dialogue-master.wav"', '"sfx.wav", "music.wav", "dialogue-master.wav"'),
        ('"-i", MEDIA / "sfx.wav", "-filter_complex",', '"-i", MEDIA / "sfx.wav", "-i", MEDIA / "music.wav", "-filter_complex",'),
        ("[0:a][s]amix=inputs=2:", "[0:a][s][2:a]amix=inputs=3:"),
    ],
    "storyboard/index.html": [('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css">\n<link rel="stylesheet" href="challenge.css">'),
                              ('<script src="motion.js"></script>', '<script src="motion.js"></script>\n<script src="challenge.js"></script>')],
    "storyboard/render.html": [('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="challenge.css">'),
                               ('<script src="motion.js"></script>', '<script src="motion.js"></script>\n<script src="challenge.js"></script>')],
}
# Work everything out first, so a project that does not match is left completely untouched.
ready = {}
for name, edits in PATCHES.items():
    text = (edit / name).read_text(encoding="utf8")
    if any(mark in text for mark in ("challenge_fx", "challenge_sound", "challenge.js", "music.wav")):
        continue  # patched on an earlier run
    for old, new in edits:
        if text.count(old) != 1:
            raise SystemExit(f"{name}: expected exactly one match for {old.strip()[:60]!r}, found {text.count(old)}. Nothing was changed.")
        text = text.replace(old, new)
    ready[name] = text
for name, text in ready.items():
    backup = edit / (name + ".before-challenge")
    if not backup.exists():
        shutil.copy2(edit / name, backup)
    (edit / name).write_text(text, encoding="utf8")
shutil.copy2(KIT / "engine/challenge_fx.py", edit / "scripts")
(edit / "scripts/challenge_sound.py").write_text((KIT / "engine/challenge_sound.py").read_text(encoding="utf8").replace("__KIT__", KIT.as_posix()), encoding="utf8")
for f in ("challenge.js", "challenge.css"):
    shutil.copy2(KIT / "engine" / f, edit / "storyboard")
dest = edit / "storyboard/assets/kit"
dest.mkdir(parents=True, exist_ok=True)
for f in [*(KIT / "graphics").glob("*.png"), *(KIT / "memes").glob("*.png")]:
    shutil.copy2(f, dest)
print("patched:", ", ".join(ready) or "nothing new", "| kit files refreshed in", edit)
