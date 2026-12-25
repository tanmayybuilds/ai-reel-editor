"""Sounds and music for the challenge style, read from storyboard.json. make_sfx.py calls mix(); it also writes media/music.wav.

Sounds follow the picture by themselves: every fx and ch* overlay has its own sound (tables below).
  overlay/fx option  "sfx": "name" picks another kit sound, "sfx": false keeps it silent
  beat option        "cues": [[time, "boom_big", 0.6], ...] adds any extra kit sound
Music: storyboard.json "music": [{"bed": "challenge", "from": "beat-01"}, {"bed": "story", "from": "beat-05"}, ...]
  from/to accept a beat id or seconds; a bed plays until the next one starts.
  The music stops by itself under freeze, bw, ch pause and red "pulse" washes (the fail is the joke, so it lands in silence).
  beat option        "musicOut": [[a, b]] more silence, "musicSwell": [[a, b]] music up for a wordless payoff
"""
from pathlib import Path

import numpy as np
import soundfile as sf

KIT = Path("__KIT__")
FX = dict(freeze=("freeze_stop", .85), whip_in=("whip_pan", .55), glitch=("glitch", .6), bw=("boom", .6), red_wash=("fail_buzzer", .75), green_wash=("price_green", .5),
          white_flash=("reverse_suck", .0), shake=("boom", .6), radial=("boom_big", .55), vignette=(None, 0), punch=("hit", .5), glow=("glow_pulse", .45), shine=("shine", .45))
OVERLAY = dict(chCap=("pop", .16), chSticker=("pop", .5), chLevel=("level_up", .6), chTool=("level_up", .4), chShock=("shock_sting", .6),
               chEyes=("laser_eyes", .5), chCrack=("glass_crack", .7), chHearts=("hearts", .45))
VOICE_GAP, SWELL = 17., 7.  # dB: music sits this far under the voice; wordless payoffs rise by this much


def _load(sr, folder, name, cache={}):
    if (folder, name) not in cache:
        f = KIT / folder / f"{name}.wav"
        if not f.exists():
            raise SystemExit(f"no {folder} called {name!r}; choose from " + ", ".join(sorted(p.stem for p in f.parent.glob('*.wav'))))
        x, rate = sf.read(f, dtype="float32", always_2d=True)
        if rate != sr:
            raise SystemExit(f"{f} is {rate} Hz, expected {sr}")
        cache[folder, name] = x
    return cache[folder, name]


def mix(track, board, sr, media, counts):
    total = board["duration"]
    quiet, loud = [], []

    def put(name, at, gain, length=None):
        if not name or not gain:
            return
        x = _load(sr, "sfx", name)
        if length:
            x = x[:int(length * sr)].copy()
            m = min(len(x), int(.03 * sr))
            x[-m:] *= np.linspace(1, 0, m)[:, None]
        i = int(at * sr)
        if i < 0:
            x, i = x[-i:], 0
        e = min(len(track), i + len(x))
        if e > i:
            track[i:e] += x[:e - i] * gain
            counts["kit " + name] = counts.get("kit " + name, 0) + 1

    def auto(item, table, at):
        if item.get("sfx") is False:
            return
        name, gain = table.get(item["type"], (None, 0))
        put(item.get("sfx") or name, at, gain or (.5 if item.get("sfx") else 0))

    for b in board["beats"]:
        s = b["start"]
        for f in b.get("fx", []):
            at, kind = s + f.get("at", 0), f["type"]
            if kind == "red_wash" and f.get("mode") == "ramp":  # builds into the cut: riser first, buzzer on the cut itself
                end = at + f.get("dur", .45)
                if f.get("sfx") is not False:
                    put("riser_1s", end - 1, .3, 1)
                    put(f.get("sfx") or "fail_buzzer", end, .7)
                continue
            if kind == "white_flash":
                if f.get("sfx") is not False:
                    put("reverse_suck", at - .72, .35)
                    put(f.get("sfx") or "boom", at, .5)
                continue
            auto(f, FX, at)
            d = f.get("dur", .7)
            if kind in ("freeze", "bw"):
                quiet.append((at, at + d))
                if kind == "freeze" and f.get("sfx") is not False:
                    put("unfreeze", at + d - .28, .4)
            elif kind == "red_wash":
                quiet.append((at, at + max(d, .7)))
        for o in b["overlays"]:
            at, kind = s + o["in"], o["type"]
            if kind == "chCap":
                for word in o["words"]:
                    if o.get("sfx") is not False and len(word) > 2 and word[2] not in ("white", None):  # only coloured keywords make a sound
                        put(o.get("sfx") or "pop", s + word[1], .16)
                continue
            if kind == "chPrice":
                tone = o.get("tone", "green")
                if o.get("sfx") is not False:
                    put(o.get("sfx") or ("price_red" if tone == "red" else "price_green"), s + o.get("at", o["in"]), .6)
                    if o.get("strikeAt") is not None:
                        put("whoosh_in", s + o["strikeAt"] - .12, .4)
                        put("punch", s + o["strikeAt"], .55)
                continue
            if kind == "chTimer":
                if o.get("sfx") is not False:
                    put("pop_low", at, .4)
                    for k, (tick_at, value) in enumerate(o["steps"]):
                        put("timer_end" if value == 0 else "letter_tick", s + tick_at, .55 if value == 0 else (.8 if value <= 3 else .55))
                continue
            if kind == "chCount":
                for tick_at, value in o["steps"]:
                    if o.get("sfx") is not False:
                        put("hit", s + tick_at, .55)
                continue
            if kind == "chHud":
                for k, item in enumerate(o["items"]):
                    if o.get("enter", True) and o.get("sfx") is not False:
                        put("pop", at + .07 * k, .3)
                    for change_at, state in item.get("changes", []):
                        if o.get("sfx") is not False:
                            put({"failed": "metal_clank", "active": "glow_pulse"}.get(state, "pop"), s + change_at, .35)
                continue
            if kind == "chGauge":
                if o.get("sfx") is not False:
                    put("whoosh_in", at - .1, .35)
                    put("price_green" if o["to"] > .6 else "sad_womp" if o["to"] < .3 else "hit", s + o.get("at", o["in"]) + o.get("dur", .6), .45)
                continue
            if kind == "chCta":
                if o.get("sfx") is not False:
                    put("whoosh_in", at - .05, .4)
                    if o.get("clickAt") is not None:
                        put("subscribe_click", s + o["clickAt"], .6)
                continue
            if kind != "chPause":
                auto(o, OVERLAY, at)
            else:
                quiet.append((at, s + o["out"]))
                frozen = any(f["type"] == "freeze" and abs(f.get("at", 0) - o["in"]) < .4 for f in b.get("fx", []))
                if o.get("sfx") is not False and not frozen:  # a freeze effect already brings these two sounds
                    put(o.get("sfx") or "freeze_stop", at, .85)
                    put("unfreeze", s + o["out"] - .28, .4)
        for cue in b.get("cues", []):
            put(cue[1], s + cue[0], cue[2] if len(cue) > 2 else .6)
        quiet += [(s + a, s + c) for a, c in b.get("musicOut", [])]
        loud += [(s + a, s + c) for a, c in b.get("musicSwell", [])]

    _music(board, sr, media, total, quiet, loud)


def _music(board, sr, media, total, quiet, loud):
    n = int(total * sr)
    out = np.zeros((n, 2), np.float32)
    start = {b["id"]: b["start"] for b in board["beats"]}
    sec = lambda v: float(start[v]) if isinstance(v, str) else float(v)
    beds = sorted(board.get("music", []), key=lambda m: sec(m.get("from", 0)))
    for i, m in enumerate(beds):
        a = sec(m.get("from", 0))
        z = sec(m["to"]) if "to" in m else sec(beds[i + 1].get("from", 0)) if i + 1 < len(beds) else total
        a, z = int(a * sr), min(n, int(z * sr))
        if z <= a:
            continue
        loop = _load(sr, "music", m["bed"])
        loop = loop / np.sqrt((loop ** 2).mean())  # every bed at the same loudness
        x = loop[(np.arange(z - a) + int(m.get("offset", 0) * sr)) % len(loop)] * 10 ** (m.get("gain", 0) / 20)
        edge = min(len(x) // 2, int(.04 * sr))
        x[:edge] *= np.linspace(0, 1, edge)[:, None]
        x[-edge:] *= np.linspace(1, 0, edge)[:, None]
        out[a:z] += x
    # Level: measured against the voice itself, so it sits right whatever the recording.
    voice = .12
    f = Path(media) / "dialogue-master.wav"
    if f.exists():
        v, r = sf.read(f, dtype="float32", always_2d=True)
        v = v.mean(1)
        step = int(.05 * r)
        rms = np.sqrt((v[:len(v) // step * step].reshape(-1, step) ** 2).mean(1)) if len(v) >= step else np.array([0.])
        if rms.max() > 1e-4:
            voice = float(np.sqrt((rms[rms > rms.max() * .1] ** 2).mean()))
    gain = np.full(n, voice * 10 ** (-VOICE_GAP / 20), np.float32)
    for a, b in loud:
        gain[int(a * sr):int(b * sr)] = voice * 10 ** ((SWELL - VOICE_GAP) / 20)
    for a, b in quiet:  # silence wins over a swell
        gain[max(0, int(a * sr)):int(b * sr)] = 0
    m = int(.03 * sr)  # 30 ms edges: the stop feels like a cut, without a click
    c = np.cumsum(np.concatenate([np.full(m, gain[0]), gain, np.full(m, gain[-1])]).astype(np.float64))
    gain = ((c[2 * m:] - c[:-2 * m]) / (2 * m))[:n].astype(np.float32)
    out[:len(gain)] *= gain[:, None]
    sf.write(str(Path(media) / "music.wav"), np.clip(out, -1, 1), sr, subtype="PCM_16")
    print(f"music: {len(beds)} beds, {len(quiet)} cut-outs, {len(loud)} swells, voice {20 * np.log10(voice):.1f} dB")
