"""Render the base picture of every beat for a faceless reel (it replaces render_scene.py's camera A-roll).

Usage, from the edit folder:  <vision venv python> scripts/render_base.py [--height 1280|1920] [--only beat-03,beat-05]
Preview at 1280 (720x1280) for the dashboard; the final render needs --height 1920 for every beat.
Writes media/<beat>-scene.mp4 (the same contract as render_scene.py, so assemble.py and the dashboard work unchanged)
and rebuilds media/rough-cut.mp4. Captions and motion graphics stay in the HTML overlay layer.

A beat's `base` (in script.json, copied into storyboard.json by voice_beats.py) is one of:
  {"kind": "backdrop"}                                   the animated backdrop (default): the brand one, or the chosen
                                                         style's (project.json "style", e.g. 04 = ember)
  {"kind": "clip", "src": "rec.mp4", "from": 3.0, "speed": 1.0, "layout": "window"|"full", "y": 300, "h": 900}
      a real screen recording or one of your project clips; window = rounded card on the backdrop,
      full = sharp copy across the width over a blurred, darkened fill. A short clip holds its last frame.
  {"kind": "image", "src": "readme.png", "layout": "window"|"full", "y": 300, "h": 1000, "from": 0, "to": 2400}
      a screenshot; tall images scroll from `from` to `to` px (default: the whole page), others push in slowly.
src is looked up in storyboard/assets/, then the edit folder, then the project's Assets folder.
A beat with "noBlur": true skips the 0.28 s blur-in at its cut.
"""
import argparse, json, subprocess
from pathlib import Path

import cv2
import numpy as np

from project import CONFIG, EDIT, FPS, MEDIA, concat_scenes, load

W0, H0 = 1080, 1920
PAL = json.loads((EDIT / "storyboard" / "accent.json").read_text(encoding="utf8"))["palette"]


def hex_bgr(h):
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)


def rgb_bgr(s):
    r, g, b = (float(v) for v in s.split(","))
    return np.array([b, g, r], np.float32)


class Backdrop:
    """Deep cyan-black set: vertical gradient, two slow drifting glows, a faint grid fading out, vignette, fine grain.
    Driven by absolute reel time, so it flows continuously across cuts."""

    def __init__(self, w, h):
        self.w, self.h, self.s = w, h, w / W0
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        top, bottom = hex_bgr(PAL["dark2"]) * 0.9, np.array([8, 6, 5], np.float32)
        self.base = np.broadcast_to(top * (1 - y) + bottom * y, (h, w, 3)).copy()
        grid = np.zeros((h, w), np.float32)
        step = max(8, int(60 * self.s))
        grid[::step, :] = 1
        grid[:, ::step] = 1
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w * 0.75)) ** 2 + ((yy - h * 0.38) / (h * 0.45)) ** 2)
        self.grid = (grid * np.clip(1 - r, 0, 1) * 10)[..., None]
        self.vig = np.clip(1.15 - 0.55 * np.sqrt(((xx - w / 2) / (w / 2)) ** 2 * 0.6 + ((yy - h / 2) / (h / 2)) ** 2), 0.45, 1)[..., None]
        self.lw, self.lh = w // 6, h // 6
        ly, lx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        self.lx, self.ly = lx / self.lw, ly / self.lh
        self.main, self.deep = rgb_bgr(PAL["mainRgb"]), rgb_bgr(PAL["deepRgb"])
        self.rng = np.random.default_rng(11)
        self.grain = [self.rng.normal(0, 3.2, (h // 2, w // 2)).astype(np.float32) for _ in range(6)]

    def frame(self, t):
        cx1, cy1 = 0.5 + 0.22 * np.sin(t / 5.1), 0.24 + 0.08 * np.sin(t / 3.7)
        cx2, cy2 = 0.5 + 0.3 * np.cos(t / 6.3), 0.78 + 0.06 * np.cos(t / 4.4)
        g1 = np.exp(-(((self.lx - cx1) / 0.42) ** 2 + ((self.ly - cy1) / 0.2) ** 2))
        g2 = np.exp(-(((self.lx - cx2) / 0.5) ** 2 + ((self.ly - cy2) / 0.18) ** 2))
        glow = g1[..., None] * self.main * 0.16 + g2[..., None] * self.deep * 0.12
        glow = cv2.resize(glow, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        img = (self.base + glow + self.grid) * self.vig
        grain = cv2.resize(self.grain[int(t * FPS) % len(self.grain)], (self.w, self.h), interpolation=cv2.INTER_NEAREST)
        img += grain[..., None]
        return img


class Ember:
    """Style 04 (Dark UI Walkthrough): near-black, a slow ember-orange glow that drifts, floating bokeh dust, vignette and
    grain. No grid. Driven by absolute reel time, so it flows across cuts."""

    def __init__(self, w, h):
        self.w, self.h, self.s = w, h, w / W0
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.base = np.zeros((h, w, 3), np.float32) + np.array([9, 9, 11], np.float32)
        self.vig = np.clip(1.2 - 0.7 * np.sqrt(((xx - w / 2) / (w / 2)) ** 2 * 0.5 + ((yy - h / 2) / (h / 2)) ** 2), 0.35, 1)[..., None]
        self.lw, self.lh = w // 6, h // 6
        ly, lx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        self.lx, self.ly = lx / self.lw, ly / self.lh
        self.ember = np.array([31, 90, 255], np.float32)  # BGR of #ff5a1f
        self.warm = np.array([20, 40, 120], np.float32)
        rng = np.random.default_rng(4)
        n = 26
        self.dots = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(4, 16), rng.uniform(.02, .06), rng.uniform(0, 6.3), rng.uniform(.25, 1))
                     for _ in range(n)]
        self.grain = [rng.normal(0, 3.0, (h // 2, w // 2)).astype(np.float32) for _ in range(6)]

    def frame(self, t):
        cx1, cy1 = 0.42 + 0.18 * np.sin(t / 6.1), 0.36 + 0.07 * np.sin(t / 4.3)
        cx2, cy2 = 0.62 + 0.2 * np.cos(t / 7.7), 0.72 + 0.05 * np.cos(t / 5.2)
        g1 = np.exp(-(((self.lx - cx1) / 0.5) ** 2 + ((self.ly - cy1) / 0.26) ** 2))
        g2 = np.exp(-(((self.lx - cx2) / 0.45) ** 2 + ((self.ly - cy2) / 0.2) ** 2))
        pulse = 1 + 0.08 * np.sin(t * 0.9)
        glow = g1[..., None] * self.ember * 0.2 * pulse + g2[..., None] * self.warm * 0.22
        img = self.base + cv2.resize(glow, (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        dots = np.zeros((self.lh, self.lw), np.float32)
        for x0, y0, r, v, ph, a in self.dots:
            x = (x0 + 0.015 * np.sin(t * 0.4 + ph)) % 1 * self.lw
            y = (y0 - v * t) % 1 * self.lh
            cv2.circle(dots, (int(x), int(y)), max(1, int(r / 6)), a * (0.6 + 0.4 * np.sin(t * 1.3 + ph)), -1, cv2.LINE_AA)
        dots = cv2.GaussianBlur(cv2.resize(dots, (self.w, self.h), interpolation=cv2.INTER_LINEAR), (0, 0), 6 * self.s)
        img += dots[..., None] * np.array([90, 140, 255], np.float32) * 0.5
        img *= self.vig
        img += cv2.resize(self.grain[int(t * FPS) % len(self.grain)], (self.w, self.h), interpolation=cv2.INTER_NEAREST)[..., None]
        return img


class Paper:
    """Style 01 (Mascot Desk): warm off-white paper, a faint grid, a soft peach/orange glow behind the mascot area,
    slowly breathing. Driven by absolute reel time."""

    def __init__(self, w, h):
        self.w, self.h, self.s = w, h, w / W0
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.base = np.zeros((h, w, 3), np.float32) + np.array([233, 239, 243], np.float32)  # BGR of #F3EFE9
        grid = np.zeros((h, w), np.float32)
        step = max(8, int(54 * self.s))
        grid[::step, :] = 1
        grid[:, ::step] = 1
        self.grid = (grid * 9)[..., None]
        self.lw, self.lh = w // 6, h // 6
        ly, lx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        self.lx, self.ly = lx / self.lw, ly / self.lh
        self.peach = np.array([-40, -18, 8], np.float32)  # pushes toward a warm peach
        rng = np.random.default_rng(7)
        self.grain = [rng.normal(0, 2.0, (h // 2, w // 2)).astype(np.float32) for _ in range(6)]

    def frame(self, t):
        cx, cy = 0.5 + 0.04 * np.sin(t / 5.3), 0.74 + 0.02 * np.sin(t / 3.9)
        g = np.exp(-(((self.lx - cx) / 0.55) ** 2 + ((self.ly - cy) / 0.28) ** 2)) * (1 + 0.06 * np.sin(t * .8))
        glow = cv2.resize(g, (self.w, self.h), interpolation=cv2.INTER_LINEAR)[..., None] * self.peach * 1.6
        img = self.base - self.grid + glow
        img += cv2.resize(self.grain[int(t * FPS) % len(self.grain)], (self.w, self.h), interpolation=cv2.INTER_NEAREST)[..., None]
        return img


class Stage:
    """Style 05 (Line-Art Story): pure black stage, two soft diagonal spotlight beams that sway slowly, a few dust motes,
    grain. Driven by absolute reel time."""

    def __init__(self, w, h):
        self.w, self.h, self.s = w, h, w / W0
        self.lw, self.lh = w // 6, h // 6
        ly, lx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        self.lx, self.ly = lx / self.lw, ly / self.lh
        rng = np.random.default_rng(5)
        self.dots = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.01, .03), rng.uniform(0, 6.3)) for _ in range(18)]
        self.grain = [rng.normal(0, 2.6, (h // 2, w // 2)).astype(np.float32) for _ in range(6)]

    def beam(self, x0, ang, width):
        # distance from a line through (x0, -0.1) at angle ang (radians from vertical)
        dx, dy = self.lx - x0, self.ly + 0.1
        d = np.abs(dx * np.cos(ang) - dy * np.sin(ang))
        fall = np.clip(1.15 - self.ly, 0, 1)
        return np.exp(-(d / width) ** 2) * fall

    def frame(self, t):
        b = self.beam(0.18, -0.38 + 0.04 * np.sin(t / 4.1), 0.11) + 0.8 * self.beam(0.86, 0.42 + 0.04 * np.cos(t / 5.3), 0.09)
        light = cv2.resize(b.astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        img = np.zeros((self.h, self.w, 3), np.float32) + 4 + light[..., None] * np.array([52, 56, 60], np.float32)
        dots = np.zeros((self.lh, self.lw), np.float32)
        for x0, y0, v, ph in self.dots:
            x = (x0 + 0.02 * np.sin(t * .3 + ph)) % 1 * self.lw
            y = (y0 - v * t) % 1 * self.lh
            cv2.circle(dots, (int(x), int(y)), 1, 0.7, -1, cv2.LINE_AA)
        dots = cv2.GaussianBlur(cv2.resize(dots, (self.w, self.h), interpolation=cv2.INTER_LINEAR), (0, 0), 3 * self.s)
        img += dots[..., None] * 160 * light[..., None].clip(0.15, 1)
        img += cv2.resize(self.grain[int(t * FPS) % len(self.grain)], (self.w, self.h), interpolation=cv2.INTER_NEAREST)[..., None]
        return img


BACKDROPS = {"04": Ember, "01": Paper, "05": Stage}


def find(src):
    assets = CONFIG.get("assets")
    for base in [EDIT / "storyboard" / "assets", EDIT, Path(assets) if assets else None, EDIT.parent]:
        if base is not None and (base / src).exists():
            return base / src
    p = Path(src)
    if p.exists():
        return p
    raise SystemExit(f"asset not found: {src}")


def rounded_mask(w, h, r):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1)
    cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx, cy), r, 255, -1, lineType=cv2.LINE_AA)
    return (m.astype(np.float32) / 255)[..., None]


def clip_frames(path, start, speed, n, w, h, mode):
    """n frames of a video at w x h. mode cover crops to fill; fit keeps the whole frame (pads nothing: h follows)."""
    vf = f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},"
    vf += f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}" if mode == "cover" else f"scale={w}:{h}"
    vf += f",tpad=stop_mode=clone:stop_duration={n / FPS + 1:.2f}"
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", str(path), "-vf", vf, "-frames:v", str(n),
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    data = subprocess.run(cmd, capture_output=True, check=True).stdout
    size = w * h * 3
    frames = [np.frombuffer(data[i * size:(i + 1) * size], np.uint8).reshape(h, w, 3) for i in range(len(data) // size)]
    while len(frames) < n:
        frames.append(frames[-1] if frames else np.zeros((h, w, 3), np.uint8))
    return frames


def media_size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


class Card:
    """Places a w x h picture as a rounded card with a soft shadow and a thin glass rim."""

    def __init__(self, x, y, w, h, s):
        self.x, self.y, self.w, self.h = x, y, w, h
        r = max(6, int(28 * s))
        self.mask = rounded_mask(w, h, r)
        pad = int(60 * s)
        shadow = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
        shadow[pad:pad + h, pad:pad + w] = self.mask[..., 0]
        self.shadow = cv2.GaussianBlur(shadow, (0, 0), 28 * s)[..., None] * 0.75
        self.pad = pad
        rim = np.zeros((h, w), np.uint8)
        m8 = (self.mask[..., 0] * 255).astype(np.uint8)
        cv2.drawContours(rim, cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], -1, 255, max(1, int(2 * s)), cv2.LINE_AA)
        self.rim = (rim.astype(np.float32) / 255)[..., None]

    def paste(self, img, pic):
        H, W = img.shape[:2]
        p, x, y = self.pad, self.x, self.y
        y0, y1, x0, x1 = max(0, y - p), min(H, y + self.h + p), max(0, x - p), min(W, x + self.w + p)
        sh = self.shadow[y0 - (y - p):y1 - (y - p), x0 - (x - p):x1 - (x - p)]
        img[y0:y1, x0:x1] *= 1 - sh
        ys, xs = slice(y, y + self.h), slice(x, x + self.w)
        img[ys, xs] = img[ys, xs] * (1 - self.mask) + pic.astype(np.float32) * self.mask
        img[ys, xs] += self.rim * 55


def render_beat(beat, start_t, height, bg):
    s = height / H0
    w, h = int(W0 * s) // 2 * 2, int(height) // 2 * 2
    n = max(1, round(beat["duration"] * FPS))
    base = beat.get("base") or {"kind": "backdrop"}
    kind, layout = base.get("kind", "backdrop"), base.get("layout", "window")
    frames_fg, card, full_bg = None, None, None

    if kind in ("clip", "image"):
        path = find(base["src"])
        sw, sh_ = media_size(path) if kind == "clip" else cv2.imread(str(path)).shape[1::-1]
        if layout == "full":
            cw = w
            ch = int(round(cw * sh_ / sw)) // 2 * 2
            ch = min(ch, int(base.get("h", 1500) * s)) // 2 * 2
            cx, cy = 0, int(base.get("y", (H0 - ch / s) / 2) * s)
        else:
            cw = int(base.get("w", 940) * s) // 2 * 2
            ch = int(base.get("h", min(1000, 940 * sh_ / sw)) * s) // 2 * 2
            cx, cy = (w - cw) // 2, int(base.get("y", 300) * s)
        card = Card(cx, cy, cw, ch, s)
        if kind == "clip":
            frames_fg = clip_frames(path, base.get("from", 0), base.get("speed", 1.0), n, cw, ch, "cover")
            if layout == "full":
                full_bg = clip_frames(path, base.get("from", 0), base.get("speed", 1.0), n, w // 4, h // 4, "cover")
        else:
            pic = cv2.imread(str(path))
            scaled = cv2.resize(pic, (cw, int(round(pic.shape[0] * cw / pic.shape[1]))), interpolation=cv2.INTER_AREA)
            frames_fg = []
            if scaled.shape[0] > ch * 1.15:
                top, end = int(base.get("from", 0) * cw / pic.shape[1]), int(base.get("to", 10 ** 9) * cw / pic.shape[1])
                end = min(end, scaled.shape[0] - ch)
                for i in range(n):
                    p = i / max(1, n - 1)
                    e = p * p * (3 - 2 * p)  # ease in-out
                    off = int(top + (end - top) * e)
                    frames_fg.append(scaled[off:off + ch])
            else:
                # Cover the card (never pad with a band), then push in slowly from the centre.
                cover = max(cw / pic.shape[1], ch / pic.shape[0])
                fitted = cv2.resize(pic, (max(cw, round(pic.shape[1] * cover)), max(ch, round(pic.shape[0] * cover))), interpolation=cv2.INTER_AREA)
                for i in range(n):
                    z = 1 + 0.05 * i / max(1, n - 1)
                    big = cv2.resize(fitted, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR)
                    oy, ox = (big.shape[0] - ch) // 2, (big.shape[1] - cw) // 2
                    frames_fg.append(big[oy:oy + ch, ox:ox + cw])
            if layout == "full":
                small = cv2.resize(pic, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
                full_bg = [small] * n

    out = MEDIA / f"{beat['id']}-scene.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
    blur_frames = 0 if beat.get("noBlur") else round(0.28 * FPS)
    for i in range(n):
        t = start_t + i / FPS
        if full_bg is not None:
            img = cv2.resize(cv2.GaussianBlur(full_bg[i], (0, 0), 6), (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) * 0.35
            img += bg.frame(t) * 0.35
        else:
            img = bg.frame(t)
        if card is not None:
            card.paste(img, frames_fg[i])
        if i < blur_frames:
            sigma = 14 * s * (1 - i / blur_frames) ** 2
            if sigma > 0.3:
                img = cv2.GaussianBlur(img, (0, 0), sigma)
        ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--only")
    args = ap.parse_args()
    board = load("storyboard.json")
    only = set(args.only.split(",")) if args.only else None
    s = args.height / H0
    style = str(CONFIG.get("style") or "")[:2]
    bg = BACKDROPS.get(style, Backdrop)(int(W0 * s) // 2 * 2, args.height // 2 * 2)  # the chosen style's backdrop, else the brand one
    for beat in board["beats"]:
        if only and beat["id"] not in only:
            continue
        out = render_beat(beat, beat["start"], args.height, bg)
        kind = (beat.get("base") or {}).get("kind", "backdrop")
        print(f"{beat['id']}  {beat['duration']:.2f}s  {kind}  -> {out.name}")
    rough = concat_scenes()
    if rough:
        print("rough cut", rough)


if __name__ == "__main__":
    main()
