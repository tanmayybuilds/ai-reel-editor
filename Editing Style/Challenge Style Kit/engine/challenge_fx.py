"""Picture effects for the challenge style. Each beat in storyboard.json may carry "fx": [{"type", "at", "dur", ...}].

type         what it does                                             extra options (defaults)
freeze       snaps in close and holds one frame                       zoom 1.35, x 540, y 700 (the dialogue keeps running: place it in a pause)
whip_in      sideways whip pan that lands on the shot                 dir 1 or -1
glitch       torn strips plus red/blue split                          -
bw           hard black and white (awkward pause, deadpan)            -
red_wash     failure or "no". mode "pulse" hits and fades;            mode "pulse", peak .55
             mode "ramp" builds up INTO the next cut
green_wash   GO, money, success                                       peak .45
white_flash  bloom to white and back, on a cut or a reveal            peak 1
shake        impact shake, dies away                                  amp 14
radial       zoom blur from a point on a heavy hit                    x 540, y 900, peak 1
vignette     dark edges for pain, night or tension                    peak .75
punch        fast zoom in that holds until the end of dur             zoom 1.12, x 540, y 700
glow         object lights up (money, the chosen prize, a weapon)     x, y, rx 170, ry 170, color "green"
shine        a light streak crosses an object                         x, y, rx 220, ry 220
All x/y are on the 1080x1920 canvas."""
import subprocess

import cv2
import numpy as np

COLOR = {"green": (60, 255, 70), "yellow": (40, 225, 255), "gold": (60, 190, 255), "red": (40, 40, 255), "cyan": (255, 230, 60), "white": (255, 255, 255)}  # BGR
SIZE = dict(freeze=.7, whip_in=.2, glitch=.25, bw=1.2, red_wash=.45, green_wash=.5, white_flash=.25, shake=.35, radial=.3, vignette=1.5, punch=1., glow=.7, shine=.5)


def hdr_filter(source):
    """iPhone HDR clips need tone mapping; ordinary clips must be left alone. Returns ffmpeg arguments."""
    trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", str(source)],
                         capture_output=True, text=True).stdout
    if "arib-std-b67" not in trc and "smpte2084" not in trc:
        return []
    return ["-vf", "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,eq=saturation=0.95"]


def _zoom(img, z, cx, cy, flags=cv2.INTER_LINEAR):
    h, w = img.shape[:2]
    return cv2.warpAffine(img, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (w, h), flags=flags, borderMode=cv2.BORDER_REFLECT_101)


def _tint(img, mul, add, a):
    """Cheap per-channel tint through a lookup table, blended by a."""
    x = np.arange(256, dtype=np.float32)
    lut = np.stack([np.clip(x * (1 - a) + (x * m + b) * a, 0, 255) for m, b in zip(mul, add)], 1).astype(np.uint8).reshape(1, 256, 3)
    return cv2.LUT(img, lut)


def _spot(w, h, x, y, rx, ry):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2) * 1.2)[..., None]


def apply(img, t, effects, state, w, h):
    k = h / 1920
    for n, fx in enumerate(effects):
        kind = fx["type"]
        if kind not in SIZE:
            raise SystemExit(f"unknown fx type {kind!r}; choose from {', '.join(SIZE)}")
        at, dur = fx.get("at", 0.), fx.get("dur", SIZE[kind])
        if not at - 1e-6 <= t < at + dur - 1e-6:
            continue
        p = (t - at) / dur
        cx, cy = fx.get("x", 540) * k, fx.get("y", 900) * k
        if kind == "freeze":
            if (n, "frame") not in state:
                state[n, "frame"] = img.copy()
            z = 1 + (fx.get("zoom", 1.35) - 1) * (1 - (1 - min(1, (t - at) / .1)) ** 3)
            img = _zoom(state[n, "frame"], z, cx, fx.get("y", 700) * k, cv2.INTER_CUBIC)
        elif kind == "whip_in":
            dx = fx.get("dir", 1) * (1 - p) ** 2 * w * .55
            img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REFLECT_101)
            img = cv2.blur(img, (max(1, int((1 - p) * 90 * k)) | 1, 1))
        elif kind == "glitch":
            rng, out = np.random.default_rng(int(t * 30) + 41), img.copy()
            cuts = [0, *np.sort(rng.integers(0, h, 10)).tolist(), h]
            for a, b in zip(cuts[::2], cuts[1::2]):
                out[a:b] = np.roll(out[a:b], int(rng.integers(-int(w * .05), int(w * .05) + 1)), axis=1)
            c = max(3, int(w * .011))
            out[:, c:, 2], out[:, :-c, 0] = out[:, :-c, 2].copy(), out[:, c:, 0].copy()
            img = out
        elif kind == "bw":
            g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            img = cv2.cvtColor(cv2.convertScaleAbs(g, alpha=1.28, beta=-40), cv2.COLOR_GRAY2BGR)
        elif kind == "red_wash":
            shape = p ** 1.5 if fx.get("mode") == "ramp" else min(1, p / .15) * (1 - p) ** .8
            img = _tint(img, (.3, .28, 1.25), (0, 0, 50), shape * fx.get("peak", .55 if fx.get("mode") != "ramp" else .85))
        elif kind == "green_wash":
            img = _tint(img, (.4, 1.2, .4), (0, 45, 0), min(1, p / .15) * (1 - p) ** .8 * fx.get("peak", .45))
        elif kind == "white_flash":
            img = _tint(img, (1, 1, 1), (255, 255, 255), (1 - p) ** 1.7 * fx.get("peak", 1))
        elif kind == "shake":
            a = fx.get("amp", 14) * k * (1 - p)
            img = _zoom(img, 1 + 2 * a / w, w / 2, h / 2)
            img = cv2.warpAffine(img, np.float32([[1, 0, np.sin(t * 58) * a], [0, 1, np.cos(t * 47) * a * .8]]), (w, h), borderMode=cv2.BORDER_REFLECT_101)
        elif kind == "radial":
            s = (1 - p) * fx.get("peak", 1) * .14
            small = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
            acc = sum(_zoom(small, 1 + s * i / 7, cx / 2, cy / 2).astype(np.float32) for i in range(8)) / 8
            acc = cv2.resize(acc, (w, h))
            keep = _spot(w, h, cx, cy, 260 * k, 260 * k) * .8  # the point of impact stays sharp
            img = np.clip(img * keep + acc * (1 - keep), 0, 255).astype(np.uint8)
        elif kind == "vignette":
            edge = np.clip(_spot(w, h, w / 2, h * .42, w * .75, h * .55) * 1.15, 0, 1)
            a = fx.get("peak", .75) * min(1, p / .15, (1 - p) / .15 + .02)
            img = (img * (1 - a * (1 - edge))).astype(np.uint8)
        elif kind == "punch":
            z = 1 + (fx.get("zoom", 1.12) - 1) * (1 - (1 - min(1, (t - at) / .13)) ** 3)
            img = _zoom(img, z, cx, fx.get("y", 700) * k, cv2.INTER_CUBIC)
        elif kind in ("glow", "shine"):
            d = 170 if kind == "glow" else 220
            spot = _spot(w, h, cx, cy, fx.get("rx", d) * k, fx.get("ry", d) * k)
            if kind == "glow":
                power = np.sin(np.pi * min(1, p * 1.02)) ** .7 * .85
            else:
                xx, yy = np.arange(w, dtype=np.float32)[None, :, None], np.arange(h, dtype=np.float32)[:, None, None]
                rx = fx.get("rx", d) * k
                line = (xx - cx) + (yy - cy) * .5 - (p * 2 - 1) * rx * 1.6
                spot, power = spot * np.exp(-(line / (rx * .22)) ** 2), 1.
            light = spot * np.array(COLOR[fx.get("color", "green" if kind == "glow" else "white")], np.float32) * power
            img = (255 - (255 - img.astype(np.float32)) * (255 - light) / 255).astype(np.uint8)  # screen blend
    return img
