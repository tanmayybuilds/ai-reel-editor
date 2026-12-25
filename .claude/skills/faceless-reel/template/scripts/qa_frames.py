"""QA sheet built from the real render path: the base scene frame plus the overlay exactly as render_overlay.cjs draws it.

Usage, from the edit folder, with the storyboard server running:
  <vision venv python> scripts/qa_frames.py [0.12 0.5 0.9] [--only beat-03]
Writes analysis/qa/frames.jpg: one row per beat, one column per fraction of the beat. Look at it before showing
anyone the reel: text collisions, captions off the safe area (x 70-1010, y 180-1560), empty-looking beats.
(The dashboard's qa_sheet.cjs can drift while its card videos play; this one cannot.)
"""
import argparse, shutil, subprocess

import cv2
import numpy as np

from project import ANALYSIS, EDIT, MEDIA, load

ap = argparse.ArgumentParser()
ap.add_argument("fractions", nargs="*", type=float, default=[0.12, 0.5, 0.9])
ap.add_argument("--only")
args = ap.parse_args()

beats = [b for b in load("storyboard.json")["beats"] if not args.only or b["id"] in args.only.split(",")]
stills = ANALYSIS / "qa" / "stills"
shutil.rmtree(stills, ignore_errors=True)
times = [round(b["start"] + f * b["duration"], 3) for b in beats for f in args.fractions]
subprocess.run(["node", str(EDIT / "scripts" / "render_overlay.cjs"), "--stills", str(stills), *map(str, times)], check=True,
               stdout=subprocess.DEVNULL)

TW, TH = 360, 640
rows = []
for b in beats:
    cells = []
    for f in args.fractions:
        t = round(b["start"] + f * b["duration"], 3)
        frame = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{f * b['duration']:.3f}", "-i", str(MEDIA / f"{b['id']}-scene.mp4"),
                                "-frames:v", "1", "-vf", f"scale={TW}:{TH}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                               capture_output=True, check=True).stdout
        base = np.frombuffer(frame, np.uint8).reshape(TH, TW, 3).astype(np.float32) if frame else np.zeros((TH, TW, 3), np.float32)
        over = cv2.imread(str(stills / f"o-{str(t).zfill(6)}.png"), cv2.IMREAD_UNCHANGED)
        if over is not None:
            over = cv2.resize(over, (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32)
            a = over[..., 3:4] / 255
            base = base * (1 - a) + over[..., :3] * a
        cell = base.astype(np.uint8)
        # Safe area guide, faint: x 70-1010, y 180-1560 on the 1080x1920 stage.
        cv2.rectangle(cell, (int(70 / 3), int(180 / 3)), (int(1010 / 3), int(1560 / 3)), (60, 60, 160), 1)
        cv2.putText(cell, f"{b['id']} {f:.2f}", (6, TH - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)
        cells.append(cell)
    rows.append(np.hstack(cells))
sheet = np.vstack(rows)
out = ANALYSIS / "qa" / "frames.jpg"
out.parent.mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(out), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
print("look at", out.relative_to(EDIT))
