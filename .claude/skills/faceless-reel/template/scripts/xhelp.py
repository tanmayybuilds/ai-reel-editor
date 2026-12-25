"""Shared storyboard helpers for every saved style (01-06), so a topic's build_storyboard.py is just its beats.

    from xhelp import S                      # S = Board(): reads storyboard.json, words.json and project.json
    S.beat("beat-03", [overlays...], "note", base=S.plate("x-01.jpg"))
    S.cap(b, ["key"]) · S.term(b, lines) · S.card(b, "img.png", marks=...) · S.lab(b, "text", x, y, at)
    S.dev(b, src, ...) (style 04) · S.mascot(b, "point") (01) · S.line(b, "browser", x, y, w, at) / S.hero(...) (05)
    S.save()
Times come from analysis/words.json, so run after voice_beats.py. Every number on screen must come from a real capture.
"""
import json
from pathlib import Path

from words import at, chunks, end, words

EDIT = Path(__file__).resolve().parents[1]
ASSETS = EDIT / "storyboard" / "assets"
HOLD = 2.0
POSES = {"point": "m-01", "facepalm": "m-02", "shrug": "m-03", "wow": "m-04", "think": "m-05", "thumbs": "m-06", "laptop": "m-07"}
CAP = {"01": dict(y=190, size=3), "02": dict(y=1290, size=3), "03": dict(y=1080, size=3), "05": dict(y=205, size=3), "06": dict(y=1300, size=2)}
LABEL = {"01": "tag", "02": "sign", "03": "callout", "05": "bubble", "06": "tag"}


class Board:
    def __init__(self):
        self.board = json.loads((EDIT / "storyboard.json").read_text(encoding="utf8"))
        self.B = {b["id"]: b for b in self.board["beats"]}
        self.style = json.loads((EDIT / "project.json").read_text(encoding="utf8"))["style"][:2]
        self.st = "s" + self.style[1]

    # ---- beats and bases ----
    def beat(self, i, overlays, note, base=None, files=()):
        n = int(i.split("-")[1])
        head = [{"type": "s4tag", "in": 0, "out": end(i) + HOLD, "num": n, "label": self.tags[n - 1]}] if self.style == "04" and getattr(self, "tags", None) else []
        self.B[i].update(base=base or {"kind": "backdrop"}, noBlur=True, graphics=[], overlays=[*head, *overlays], cameraNote=note,
                         assets=[{"label": f, "file": f"assets/{f}"} for f in files])

    def plate(self, name):
        """A Flow plate: a clip if it exists (x-09.mp4), else the still it came from."""
        if isinstance(name, tuple):
            clip, still = name
            if (ASSETS / clip).exists():
                return {"kind": "clip", "src": clip, "layout": "full", "y": 0, "h": 1920, "from": 0}
            name = still
        return {"kind": "image", "src": name, "layout": "full", "y": 0, "h": 1920}

    # ---- shared overlays ----
    def cap(self, i, keys, **o):
        if self.style == "04":
            return chunks(i, keys, **o)
        c = dict(CAP[self.style]); c.update(o)
        return chunks(i, keys, type="xcap", style=self.st, **c)

    def term(self, i, lines, y=980, x=70, w=940, title="terminal", **o):
        t = {"type": "s4term", "in": o.pop("in", 0), "out": end(i) + HOLD, "x": x, "y": y, "w": w, "title": title, "lines": lines, **o}
        if self.style != "04":
            t["skin"] = self.st
        return t

    def card(self, i, src, y=360, h=560, x=130, w=820, title=None, marks=(), **o):
        if self.style == "04":
            return self.dev(i, src, y=y, h=h, title=title, marks=marks, **o)
        return {"type": "xcard", "in": o.pop("in", 0), "out": end(i) + HOLD, "style": self.st, "src": f"assets/{src}", "x": x, "y": y,
                "w": w, "h": h, "title": title, "marks": list(marks), "t0": self.B[i]["start"], **o}

    def lab(self, i, text, x, y, at_, kind=None, **o):
        if self.style == "04":
            return {"type": "s4chips", "in": max(0, at_ - .05), "out": end(i) + HOLD, "y": y, "x": x,
                    "items": [{"text": text.replace("|", " "), "at": at_, **{k: v for k, v in o.items() if k in ("sub", "icon", "hot", "tone", "strikeAt")}}]}
        return {"type": "xlabel", "in": max(0, at_ - .05), "out": end(i) + HOLD, "style": self.st, "kind": kind or LABEL[self.style],
                "text": text, "x": x, "y": y, "at": at_, **o}

    def chips(self, i, items, y, **o):
        return {"type": "s4chips", "in": min(it["at"] for it in items) - .05, "out": end(i) + HOLD, "y": y, "items": items, **o}

    # ---- style 04 ----
    def dev(self, i, src, y=300, h=644, title=None, marks=(), kind="dash", **o):
        return {"type": "device", "kind": kind, "src": f"assets/{src}", "title": title, "in": o.pop("in", 0), "out": end(i) + HOLD,
                "t0": self.B[i]["start"], "x": o.pop("x", 70), "y": y, "w": o.pop("w", 940), "h": h, "rx": o.pop("rx", 7),
                "ry": o.pop("ry", -8), "marks": list(marks), **o}

    # ---- style 01 ----
    def mascot(self, i, pose, x=240, y=1060, w=600, h=560):
        src = POSES[pose] if (ASSETS / f"{POSES[pose]}.png").exists() else "m-01"
        return {"type": "mascot", "in": 0, "out": end(i) + HOLD, "src": f"assets/{src}.png", "x": x, "y": y, "w": w, "h": h, "at": 0.0}

    def icard(self, i, icon, label, x, y, at_, **o):
        return {"type": "icard", "in": max(0, at_ - .05), "out": end(i) + HOLD, "icon": icon, "label": label, "x": x, "y": y, "at": at_, **o}

    def connect(self, i, lines):
        return {"type": "xconnect", "in": 0, "out": end(i) + HOLD, "lines": lines}

    # ---- style 05 ----
    def line(self, i, art, x, y, w, at_, **o):
        return {"type": "xline", "in": max(0, at_ - .05), "out": end(i) + HOLD, "art": art, "x": x, "y": y, "w": w, "at": at_, **o}

    def hero(self, i, at_=0.0, x=120, y=1080, w=150, walk=0):
        return {"type": "xline", "in": at_, "out": end(i) + HOLD, "art": "hero", "x": x, "y": y, "w": w, "at": at_, "walk": walk}

    def save(self):
        (EDIT / "storyboard.json").write_text(json.dumps(self.board, indent=2, ensure_ascii=False), encoding="utf8")
        print(self.st, ", ".join(f"{b['id']} {b.get('base', {}).get('kind', '?')} {len(b['overlays'])}" for b in self.board["beats"]))


S = Board()
__all__ = ["S", "at", "end", "words"]
