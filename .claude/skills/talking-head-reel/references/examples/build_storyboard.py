"""Example storyboard generator: copy it to the project's scripts/ folder and rewrite the beats for your video.

It reads the word times that cut_audio.py measured, so every caption and graphic lands on its spoken word.
After a re-cut, run it again and everything is re-timed. The example script is the speech sample in
setup/samples/jfk.wav: "And so, my fellow Americans, ask not what your country can do for you, ask what you
can do for your country."
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
board = json.loads((ROOT / "storyboard.json").read_text(encoding="utf8"))
plan = {b["id"]: b for b in json.loads((ROOT / "edit-plan.json").read_text(encoding="utf8"))["beats"]}


def words(beat):
    """[(word, start in beat seconds), ...] from the speech evidence."""
    f = ROOT / "analysis" / "speech-evidence" / f"{beat}.json"
    data = json.loads(f.read_text(encoding="utf8", errors="replace"))["transcription"]
    return [(w["text"].strip(), w["offsets"]["from"] / 1000) for w in data if w["text"].strip()]


def w(beat, word, nth=1):
    """Start time of the nth time `word` is spoken in `beat`. Stops if the word isn't in the evidence."""
    clean = lambda s: re.sub(r"[^\w']", "", s.lower())
    hits = [at for text, at in words(beat) if clean(text) == clean(word)]
    if len(hits) < nth:
        raise SystemExit(f"{beat}: '{word}' (#{nth}) not found in {[t for t, _ in words(beat)]}")
    return round(hits[nth - 1], 3)


def said(beat, *texts):
    """Caption words with their spoken times: said("beat-01", "ask", "not") -> [["ask", 0.1], ["not", 0.5]]."""
    return [[t, w(beat, t)] for t in texts]


accent = json.loads((ROOT / "storyboard" / "accent.json").read_text(encoding="utf8"))["name"]
end = lambda beat: plan[beat]["duration"]

beats = [
    {
        "id": "beat-01", "title": "Hook", "scene": "aroll",
        "spoken": "And so, my fellow Americans, ask not",
        "camera": [[0, 0.7, 0], [w("beat-01", "Americans"), 0.9, 0.22]],
        "cameraNote": "Punch in on 'Americans'.",
        "graphics": [["Americans", "Big accent word"]],
        "assets": [],
        "overlays": [
            {"type": "cap", "in": 0.04, "out": end("beat-01"), "y": 1270,
             "lead": said("beat-01", "my", "fellow"), "word": "AMERICANS", "wordAt": w("beat-01", "Americans"),
             "tone": accent, "oneLine": True},
        ],
    },
    {
        "id": "beat-02", "title": "The line", "scene": "aroll",
        "spoken": "ask what you can do for your country.",
        "camera": [[0, 0.64, 0], [0.1, 0.74, 2.0]],
        "cameraNote": "Slow push through the whole line.",
        "graphics": [["you", "Tile: YOU"], ["country", "Big green word"]],
        "assets": [],
        "overlays": [
            {"type": "cap", "in": 0.04, "out": end("beat-02"), "y": 1270,
             "lead": said("beat-02", "ask", "what", "you", "can", "do"), "word": "COUNTRY",
             "wordAt": w("beat-02", "country"), "tone": "green", "oneLine": True},
        ],
    },
]

for beat in beats:
    timing = plan[beat["id"]]
    beat.update({k: timing[k] for k in ("start", "end", "duration", "segments")}, syncOffset=timing.get("syncOffset", 0))
board.update(beats=beats, duration=beats[-1]["end"], styleLine="Example storyboard generated from speech evidence.")
(ROOT / "storyboard.json").write_text(json.dumps(board, indent=2, ensure_ascii=False), encoding="utf8")
print(len(beats), "beats,", board["duration"], "s")
