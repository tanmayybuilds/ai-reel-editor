"""Upscayl v2 in style 04 (Dark UI Walkthrough), viral rewrite: "Ruko! Blurry photos delete mat karna."
Every time comes from analysis/words.json, so re-run after voice_beats.py.
Layout (ig-reel safe zone: nothing below y 1440): tag 190 · device 260-1130 · chips ~1150 · captions 1290.
Beats 1 and 12 share one composition so the replay loops; beats 4-5 and 9-10 hold the same device."""
import json
from pathlib import Path

from words import at, chunks, end, words

EDIT = Path(__file__).resolve().parents[1]
board = json.loads((EDIT / "storyboard.json").read_text(encoding="utf8"))
B = {b["id"]: b for b in board["beats"]}
SRC = {"forest-before.jpg": "COMPARISONS.MD on github.com/upscayl/upscayl: the 75 px input",
       "forest-after.jpg": "COMPARISONS.MD: the same image after Upscayl", "mountain.jpg": "COMPARISONS.MD (150 px image)",
       "site-top.jpg": "upscayl.org (mobile)", "repo-top.jpg": "github.com/upscayl/upscayl (mobile)",
       "compare.png": "COMPARISONS.MD, full page"}
TAGS = ["WAIT", "THE POWER", "THE TOOL", "BEFORE", "AFTER", "GITHUB", "BATCH", "NO CATCH", "SYSTEM", "SYSTEM", "LINK", "WAIT"]


def beat(i, graphics, overlays, note, files=(), tag=True):
    b = B[i]
    n = int(i.split("-")[1])
    head = [{"type": "s4tag", "in": 0, "out": end(i) + 1, "num": n, "label": TAGS[n - 1]}] if tag else []
    b.update(graphics=graphics, overlays=[*head, *overlays], cameraNote=note,
             assets=[{"label": SRC.get(f, f), "file": f"assets/{f}"} for f in files])


def dev(i, **o):
    return {"type": "device", "in": o.pop("in", 0), "out": end(i) + 1, "t0": B[i]["start"], **o}


HOOK_CARD = ["Ruko!", "Blurry", "photos", "delete", "mat", "karna."]  # on-screen hook, <= 6 words, same in beats 1 and 12


def headline(i, keys):
    """The hook card. Beat 12 shows the same words as beat 1 (the loop), each pulsing on its spoken time when it is said."""
    keys = {k.lower() for k in keys}
    spoken = {w[0].lower().strip("!?,."): round(w[1], 3) for w in words(i)}
    return {"type": "s4head", "in": 0, "out": end(i) + 1, "y": 262,
            "words": [[w, spoken.get(w.lower().strip("!?,."), 0.0)] + ([1] if w.lower().strip("!?,.") in keys else []) for w in HOOK_CARD]}


def hook_frame(i):
    """Beats 1 and 12: hook card from frame 1, the blurry 75 px photo, a Delete chip that gets struck out on 'mat'."""
    return [headline(i, ["ruko", "delete", "mat"]),
            dev(i, kind="dash", src="assets/forest-before.jpg", title="IMG_2014.jpg", y=540, w=620, h=690, rx=8, ry=-10),
            {"type": "s4chips", "in": at(i, "delete", lead=.25), "out": end(i) + 1, "y": 1250, "big": True, "items": [
                {"text": "Delete photo", "icon": "x", "tone": "red", "at": at(i, "delete", lead=.2), "strikeAt": at(i, "mat")}]}]


b = "beat-01"
beat(b, [["Ruko! Blurry photos delete mat karna.", "Hook card from frame 1"], ["delete mat", "Delete chip struck out"]],
     hook_frame(b), "Hook: a real 75 px photo about to be deleted. The words are on screen at frame 1.", ["forest-before.jpg"])

b = "beat-02"
beat(b, [["16 times", "Ring gauge counts to 16x over a real before/after"], ["HD", "Orange keyword"]],
     [dev(b, kind="dash", src="assets/mountain.jpg", title="150px → upscayl", y=280, w=940, h=600, rx=8, ry=10),
      {"type": "s4gauge", "in": at(b, "16", lead=.4), "out": end(b) + 1, "y": 905, "size": 300, "value": 16, "suffix": "x",
       "at": at(b, "16", lead=.1), "dur": .8, "label": "resolution", "fill": .9},
      *chunks(b, ["free", "AI", "16", "times", "HD"])],
     "The stake: sixteen times, on a real comparison.", ["mountain.jpg"])

b = "beat-03"
beat(b, [["Upscayl", "The real site in a phone"], ["free / open source", "Chips"]],
     [dev(b, kind="phone", src="assets/site-top.jpg", y=270, w=440, h=840, scroll={"at": at(b, "Completely"), "to": 620, "dur": 1.3}),
      {"type": "s4chips", "in": at(b, "free.", lead=.15), "out": end(b) + 1, "y": 1150, "items": [
          {"text": "₹0", "sub": "free", "hot": True, "at": at(b, "free.", lead=.1)},
          {"text": "Open source", "sub": "AGPL-3.0", "icon": "check", "at": at(b, "Open", lead=.1)}]},
      *chunks(b, ["Upscayl.", "free.", "Open", "source"])],
     "Name reveal on upscayl.org.", ["site-top.jpg"])

b = "beat-04"
beat(b, [["75 pixel", "The real 75 px input, blurry"]],
     [dev(b, kind="dash", src="assets/forest-before.jpg", title="input · 75 px", y=290, w=700, h=768, rx=8, ry=-10),
      {"type": "s4chips", "in": at(b, "75", lead=.15), "out": end(b) + 1, "y": 1120, "items": [
          {"text": "75 px", "sub": "original", "icon": "x", "tone": "red", "at": at(b, "75", lead=.1)}]},
      *chunks(b, ["75", "pixel"])],
     "Before.", ["forest-before.jpg"])

b = "beat-05"
beat(b, [["Aur ye?", "Wipe from blurry to sharp"], ["Upscayl ke baad", "After chip"]],
     [dev(b, kind="dash", src="assets/forest-before.jpg", src2="assets/forest-after.jpg", wipeAt=at(b, "ye?", lead=.05),
          title="output · upscayl", y=290, w=700, h=768, rx=8, ry=-10, enter=False),
      {"type": "s4chips", "in": at(b, "Upscayl", lead=.15), "out": end(b) + 1, "y": 1120, "items": [
          {"text": "After", "sub": "Upscayl", "icon": "check", "hot": True, "at": at(b, "Upscayl", lead=.1)}]},
      *chunks(b, ["ye?", "Upscayl"])],
     "The payoff of the hook: the same photo, sharp.", ["forest-before.jpg", "forest-after.jpg"])

b = "beat-06"
beat(b, [["GitHub", "Real repo, scroll to the stars row"], ["53 hazaar", "Stars row highlighted, 53.1k chip"]],
     [dev(b, kind="phone", src="assets/repo-top.jpg", y=270, w=440, h=850, rx=8, ry=12,
          scroll={"at": at(b, "GitHub"), "to": 1080, "dur": 1.1},
          marks=[{"x": 70, "y": 1735, "w": 340, "h": 100, "at": at(b, "53", lead=.1)}]),
      {"type": "s4chips", "in": at(b, "53", lead=.15), "out": end(b) + 1, "y": 1160, "items": [
          {"text": "★ 53.1k", "sub": "stars", "hot": True, "at": at(b, "53", lead=.1)}]},
      *chunks(b, ["GitHub", "53", "hazaar"])],
     "Social proof from the real repo.", ["repo-top.jpg"])

b = "beat-07"
beat(b, [["Poora folder", "Many real comparisons scrolling"], ["Batch mode", "Chip"]],
     [dev(b, kind="dash", src="assets/compare.png", title="batch · whole folder", y=280, w=940, h=760, rx=8, ry=10,
          scroll={"at": 0.1, "to": 3600, "dur": end(b)}),
      {"type": "s4chips", "in": at(b, "folder", lead=.15), "out": end(b) + 1, "y": 1110, "items": [
          {"text": "Poora folder", "icon": "check", "at": at(b, "folder", lead=.1)},
          {"text": "Batch mode", "icon": "dot", "hot": True, "at": at(b, "Batch", lead=.1)}]},
      *chunks(b, ["folder", "Batch", "mode", "HD"])],
     "Batch: the whole folder at once.", ["compare.png"])

b = "beat-08"
beat(b, [["Na subscription, na watermark", "Struck-out chips"], ["laptop pe", "Offline chip"]],
     [{"type": "s4chips", "in": at(b, "Na", lead=.2), "out": end(b) + 1, "y": 540, "stack": True, "big": True, "items": [
         {"text": "Subscription", "icon": "x", "tone": "red", "at": at(b, "Na", lead=.15), "strikeAt": at(b, "subscription,") + .15},
         {"text": "Watermark", "icon": "x", "tone": "red", "at": at(b, "na", nth=2, lead=.15), "strikeAt": at(b, "watermark.") + .15},
         {"text": "Aapke laptop pe", "sub": "offline", "icon": "check", "hot": True, "at": at(b, "laptop", lead=.2)}]},
      *chunks(b, ["subscription,", "watermark.", "laptop"])],
     "No catch: two struck out, one ticked.")

b = "beat-09"
beat(b, [["Windows, Mac, Linux", "Repo About line highlighted, OS chips"]],
     [dev(b, kind="phone", src="assets/repo-top.jpg", y=270, w=440, h=820, rx=8, ry=-12, top=650,
          marks=[{"x": 40, "y": 900, "w": 1090, "h": 160, "at": at(b, "Windows,", lead=.1)}]),
      {"type": "s4chips", "in": at(b, "Windows,", lead=.15), "out": end(b) + 1, "y": 1150, "items": [
          {"text": "Windows", "at": at(b, "Windows,", lead=.05)}, {"text": "Mac", "at": at(b, "Mac,", lead=.05)},
          {"text": "Linux", "at": at(b, "Linux,", lead=.05)}]},
      *chunks(b, ["Windows,", "Mac,", "Linux,"])],
     "Real About line: 'Upscaler for Linux, MacOS and Windows'.", ["repo-top.jpg"])

b = "beat-10"
beat(b, [["graphics card", "GPU chip"]],
     [dev(b, kind="phone", src="assets/repo-top.jpg", y=270, w=440, h=820, rx=8, ry=-12, top=650, enter=False,
          marks=[{"x": 40, "y": 900, "w": 1090, "h": 160, "at": 0}]),
      {"type": "s4chips", "in": at(b, "graphics", lead=.2), "out": end(b) + 1, "y": 1150, "items": [
          {"text": "Graphics card", "sub": "zaroori", "icon": "dot", "hot": True, "at": at(b, "graphics", lead=.15)}]},
      *chunks(b, ["graphics", "card"])],
     "The honest catch: it needs a decent GPU.", ["repo-top.jpg"])

b = "beat-11"
ws = words(b)
cut = next(k for k, w in enumerate(ws) if w[0].startswith("Comment"))
head = [[w[0], round(w[1], 3)] + ([1] if w[0].lower().strip("?,.") == "link" else []) for w in ws[:cut]]
beat(b, [["Link chahiye?", "Heading"], ["Comment karo HD", "Comment pill types HD, sends; DM arrives"]],
     [{"type": "s4cta", "in": 0, "out": end(b) + 1, "y": 460, "head": head, "keyword": "HD", "pillAt": at(b, "Comment", lead=.3),
       "typeAt": at(b, "HD,", lead=.05), "sendAt": at(b, "HD,") + .4, "dmAt": at(b, "DM", lead=.25),
       "dmTitle": "Upscayl download link", "dmNote": "aapke DM mein"},
      *chunks(b, ["HD,", "DM"], start="Comment")],
     "Keyword CTA.")

b = "beat-12"
beat(b, [["delete mat karna", "Same frame as the hook, so the replay loops"]],
     hook_frame(b), "Loop back to the hook.", ["forest-before.jpg"])

(EDIT / "storyboard.json").write_text(json.dumps(board, indent=2, ensure_ascii=False), encoding="utf8")
print(", ".join(f"{b['id']} {len(b['overlays'])}" for b in board["beats"]))
