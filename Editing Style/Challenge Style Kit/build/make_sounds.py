"""Builds every sound effect and music bed in this kit from scratch (no samples, nothing copied).

Usage: python make_sounds.py [sfx|music|<bed name>]
Targets come from measuring the six reference Shorts: see ../STYLE-GUIDE.md, "Sound".
"""
import sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR, KIT = 48000, Path(__file__).resolve().parents[1]
rng = np.random.default_rng(11)
N = lambda d: int(d * SR)
T = lambda d: np.arange(N(d)) / SR
noise = lambda d: rng.standard_normal(N(d))
env = lambda d, a, k: np.minimum(T(d) / a, 1) * np.exp(-T(d) / k)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def tone(f, d, harm=(1,)):
    f = np.broadcast_to(f, N(d)); p = 2 * np.pi * np.cumsum(f) / SR
    return sum(a * np.sin(p * (k + 1)) for k, a in enumerate(harm))
def fade(x, a=.002, b=.02):
    x = np.array(x, float); i, j = N(a), min(N(b), len(x)); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
def put(out, at, x, g=1.):
    i = N(at); m = min(len(out) - i, len(x))
    if m > 0: out[i:i + m] += x[:m] * g
    return out
def room(x, mix=.2, length=.8):
    """Mono in, stereo out: two decorrelated tails make it wide like the references' effects."""
    x = np.asarray(x, float); out = []
    for _ in range(2):
        ir = filt(noise(length), "lowpass", 5500) * env(length, .003, length / 5); ir /= np.sqrt((ir ** 2).sum())
        y = np.zeros(len(x) + len(ir) - 1); y[:len(x)] = x; out.append(y + mix * fftconvolve(x, ir))
    return np.stack(out, 1)
def sweep(d, f0, f1, peak=.6, q=.8):
    """Band-passed noise whose centre glides: the base of every whoosh."""
    x, out, b = noise(d + .05), np.zeros(N(d)), 256
    win = np.hanning(2 * b)
    for a in range(0, N(d), b):
        f = f0 * (f1 / f0) ** (a / N(d)); s = x[a:a + 2 * b + 400]
        s = filt(s, "bandpass", [f * (1 - q / 2), min(f * (1 + q), 21000)])[-2 * b:]
        m = min(len(out) - a, len(s)); out[a:a + m] += s[:m] * win[:m]
    t = np.linspace(0, 1, N(d)); return out * np.where(t < peak, (t / peak) ** 1.8, ((1 - t) / (1 - peak)) ** 2)
def pan(x, a, b):
    p = (np.linspace(a, b, len(x)) + 1) * np.pi / 4; return np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.41
def boom(d=.9, f0=120, f1=42, k=.28):
    return tone(f1 + (f0 - f1) * np.exp(-T(d) / .05), d) * env(d, .002, k) + .35 * filt(noise(d), "bandpass", [300, 5000]) * env(d, .001, .04)
def bell(f, d=.9, k=.25): return sum(a * np.sin(2 * np.pi * f * r * T(d)) * env(d, .002, k / r ** .5) for r, a in ((1, 1), (2.76, .4), (5.4, .18)))
def tick(f=2600, d=.05): return np.sin(2 * np.pi * f * T(d)) * env(d, .0003, .006) + .6 * filt(noise(d), "highpass", 5000) * env(d, .0002, .003)
def save(path, x, peak=.89):
    x = np.asarray(x, float)
    if x.ndim == 1: x = np.stack([x, x], 1)
    x = x * peak / max(np.abs(x).max(), 1e-9)
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())

def sfx():
    S = {}
    # The creator's "fail" buzzer, same in 3 of 6 videos: 118/235/353/471/1769 Hz held tone over a 49 Hz boom.
    d = .72; b = sum(a * np.sin(2 * np.pi * f * T(d)) for f, a in ((117.7, .33), (235.4, 1), (353, .2), (471, .24), (706, .08), (1769, .16)))
    b = np.tanh(1.3 * b) * np.minimum(T(d) / .006, 1) * np.minimum((d - T(d)) / .12, 1)
    S["fail_buzzer"] = room(put(np.zeros(N(1)), 0, b * .8) + boom(1., 90, 49, .32) * .9, .1)
    S["boom"] = room(boom(), .25)
    S["boom_big"] = room(np.tanh(1.8 * (boom(2.2, 150, 34, .6) + .8 * filt(noise(2.2), "lowpass", 900) * env(2.2, .004, .45) + .25 * filt(noise(2.2), "bandpass", [1500, 9000]) * env(2.2, .002, .2))), .4, 1.6)
    S["hit"] = room(boom(.4, 170, 60, .09) + .5 * np.sin(2 * np.pi * 210 * T(.4)) * env(.4, .001, .03), .12)
    S["punch"] = room(boom(.35, 220, 70, .07) + .9 * filt(noise(.35), "bandpass", [500, 3500]) * env(.35, .001, .025), .1)
    S["whoosh_in"] = pan(sweep(.22, 500, 6500, .8), -.7, .3)
    S["whoosh_out"] = pan(sweep(.24, 6000, 500, .3), .2, .8)
    S["whip_pan"] = pan(sweep(.38, 350, 5200, .55) + .4 * put(np.zeros(N(.38)), .18, boom(.2, 130, 55, .07)), -1, 1)
    S["pop"] = room(np.sin(2 * np.pi * (480 * T(.12) + 4200 * T(.12) ** 2)) * env(.12, .001, .03) + .2 * tick(d=.12), .1, .3)
    S["pop_low"] = room(np.sin(2 * np.pi * (250 * T(.14) + 1800 * T(.14) ** 2)) * env(.14, .001, .04), .1, .3)
    S["letter_tick"] = tick(1900, .04)
    out = np.zeros(N(1.2))
    for k in range(7): put(out, k * .045, tick(1500 + 170 * k, .05), .5); put(out, k * .045, bell(520 * 2 ** (k * 2 / 12), .25, .06), .3)
    S["level_up"] = room(put(out, .34, boom(.7, 130, 48, .2), .8), .25)
    # Freeze gag: pitch dives to a stop like a hand on a record, then a thud and nothing.
    d = .3; f = 900 * np.clip(1 - T(d) / d, .03, 1) ** 1.6
    scr = filt(noise(d), "bandpass", [700, 5000]) * (.5 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(f * .06 + 12) / SR))) * .6 + tone(f, d, (1, .5, .3)) * .5
    S["freeze_stop"] = room(put(put(np.zeros(N(.75)), 0, fade(scr)), .27, boom(.45, 110, 45, .12), 1.1), .12)
    S["unfreeze"] = pan(sweep(.3, 300, 7000, .9) * .8 + tone(120 + 900 * (T(.3) / .3) ** 2, .3) * .2 * T(.3) / .3, 0, 0)
    d = .55; f = 196 * 2 ** (-T(d) / d * .9)
    S["shock_sting"] = room(put(np.tanh(sum(tone(q * (1 + .004 * np.sin(2 * np.pi * 6 * T(.8))), .8, (1, .6, .4, .3, .2)) for q in (233, 247, 349, 370)) * .5) * env(.8, .003, .28), 0, boom(.8, 140, 50, .18), .8), .3)
    out = np.zeros(N(1.5))
    for at, q in ((0, 1318.5), (.07, 1568), (.14, 2093), (.21, 2637)): put(out, at, bell(q, 1., .22), .5)
    for _ in range(14): put(out, rng.uniform(.02, .35), bell(rng.uniform(3200, 6500), .12, .03), .22)
    S["price_green"] = room(out + put(np.zeros(N(1.5)), 0, boom(.5, 120, 50, .12), .6), .3)
    S["price_red"] = room(put(boom(1.1, 150, 40, .4), 0, np.tanh(tone(110 * 2 ** (-T(.6) * .4), .6, (1, .8, .6, .4)) * .8) * env(.6, .004, .2), .6), .3)
    out = np.zeros(N(1.3)); put(out, 0, sweep(.06, 2000, 5000, .5), .8); put(out, .05, bell(2093, .9, .3), .6); put(out, .13, bell(2793, 1., .35), .8); put(out, 0, tick(900, .05), .6)
    S["cash_register"] = room(out, .2)
    S["shine"] = room(sum(put(np.zeros(N(.9)), .04 * k, bell(2400 * 2 ** (k * 2.4 / 12), .5, .09), .4 * (1 - abs(k - 4) / 6)) for k in range(9)) + .25 * put(np.zeros(N(.9)), 0, sweep(.5, 3000, 12000, .6)), .4)
    S["glow_pulse"] = room(tone(330 + 220 * T(.6), .6, (1, .5, .25)) * np.sin(np.pi * T(.6) / .6) ** 2 * .6 + .2 * sweep(.6, 800, 5000, .5), .35)
    S["riser_1s"] = room(fade((tone(180 * 2 ** (2.2 * T(1.)), 1., (1, .4, .2)) * .4 + sweep(1., 400, 9000, .97)) * T(1.) ** 1.8, b=.01), .1)
    t = T(3.); S["riser_3s"] = room(fade((tone(110 * 2 ** (t), 3., (1, .5, .35, .2)) * .4 * (.6 + .4 * np.sign(np.sin(2 * np.pi * np.cumsum(4 + 5 * t) / SR))) + sweep(3., 250, 9500, .98)) * (t / 3) ** 1.5, b=.01), .1)
    S["reverse_suck"] = room(boom(.6, 110, 50, .2) + .6 * filt(noise(.6), "bandpass", [600, 7000]) * env(.6, .002, .16), .3, .5)[::-1][-N(.8):]
    d = .34; g = np.zeros(N(d))
    for k in range(17): put(g, k * .02, np.sign(np.sin(2 * np.pi * rng.choice([90, 180, 420, 1100, 2400]) * T(.018))) * rng.uniform(.1, .7) + noise(.018) * rng.uniform(0, .5))
    S["glitch"] = pan(filt(g, "highpass", 120) * .7, -.6, .6)
    def glass(d, n, k): return sum(put(np.zeros(N(d)), rng.exponential(k) % (d * .7), bell(rng.uniform(1900, 9000), .3, rng.uniform(.01, .07)), rng.uniform(.15, .8)) for _ in range(n))
    S["glass_crack"] = room(glass(.5, 16, .03) + 1.2 * filt(noise(.5), "highpass", 2500) * env(.5, .0005, .018) + boom(.5, 200, 80, .05) * .7, .15)
    S["glass_shatter"] = room(glass(1.6, 110, .22) * .6 + 2 * filt(noise(1.6), "highpass", 2200) * env(1.6, .001, .1) + boom(1.6, 160, 55, .16) * 1.4, .25)
    S["metal_clank"] = room(sum(a * np.sin(2 * np.pi * f * T(.8)) * env(.8, .001, k) for f, a, k in ((523, .6, .12), (1187, 1, .2), (1933, .7, .14), (3121, .5, .08), (4790, .3, .05))) + boom(.8, 180, 70, .06), .2)
    out = np.zeros(N(1.6))
    for k, q in enumerate((311, 293.7, 277.2)): put(out, k * .26, np.tanh(tone(q * (1 + .012 * np.sin(2 * np.pi * 5.5 * T(.26 if k < 2 else .8))), .26 if k < 2 else .8, (1, .8, .7, .5, .3)) * .6) * fade(np.ones(N(.26 if k < 2 else .8)), .02, .08))
    S["sad_womp"] = room(filt(out, "lowpass", 2200), .2)
    out = np.zeros(N(2.))
    for at in (.1, .62, 1.14): 
        for k in range(5): put(out, at + k * .045, np.sin(2 * np.pi * 4300 * T(.03)) * np.hanning(N(.03)))
    S["crickets"] = room(out + .012 * filt(noise(2.), "bandpass", [2000, 7000]), .3)
    S["hearts"] = room(sum(put(np.zeros(N(1.6)), .07 * k, bell(q, .9, .3), .5) for k, q in enumerate((523, 659, 784, 988, 1175, 1318, 1568, 1976))), .5, 1.2)
    b = np.tanh(2.5 * tone(70 + 260 * (T(.8) / .8) ** .5, .8, (1, .9, .7, .6, .4))) * (.7 + .3 * np.sin(2 * np.pi * 31 * T(.8)))
    S["laser_eyes"] = room(fade(filt(b, "bandpass", [90, 4200]), .04, .2) * .7 + .4 * sweep(.8, 900, 5000, .4), .25)
    c = np.zeros(N(.1)); put(c, 0, tick(2200, .03)); put(c, .055, tick(1700, .03), .6)
    S["click"] = c
    out = np.zeros(N(1.)); put(out, 0, c); [put(out, .06 + .07 * k, bell(q, .7, .2), .4) for k, q in enumerate((1046, 1318, 1568))]
    S["subscribe_click"] = room(out, .25)
    out = np.zeros(N(2.)); [put(out, at, bell(1568, .9, .28), .7) for at in (0, .16, .32)]; S["timer_end"] = room(out[:N(1.4)] + boom(1.4, 130, 50, .2) * .7, .2)
    out = np.zeros(N(10))  # 400 ms tick grid, measured under the reference countdowns (tick ... tock)
    for k in range(25): put(out, k * .4, tick(2700 if k % 2 == 0 else 2050, .05), .9 if k % 2 == 0 else .6)
    S["clock_10s"] = room(out, .06, .2)[:N(10)]
    for k, v in S.items(): save(KIT / "sfx" / f"{k}.wav", v)
    print("sfx", len(S))

# ---- music ------------------------------------------------------------------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(m, d=.5, bright=.5):
    f = hz(m); t = T(d); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.5 + k * 3.2)) * bright ** (k - 1) for k in range(1, 8)) * np.minimum(t / .002, 1)
def mallet(m, d=.4): f = hz(m); return (np.sin(2 * np.pi * f * T(d)) + .35 * np.sin(2 * np.pi * 3.93 * f * T(d)) * np.exp(-T(d) / .03)) * env(d, .001, .13)
def saw(m, d, cut=2500, det=.006):
    f = hz(m); t = T(d); x = sum(2 * ((f * q * t + rng.random()) % 1) - 1 for q in (1 - det, 1, 1 + det)); return fade(filt(x, "lowpass", cut), .012, min(.08, d / 3)) / 3
def bass(m, d, drive=1.6): f = hz(m); return fade(np.tanh(drive * np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-T(d) / .02))) / SR)) * np.exp(-T(d) / (d * .9)), .002, .04)
def kick(): return tone(48 + 130 * np.exp(-T(.35) / .035), .35) * env(.35, .001, .12) + .3 * tick(1500, .35)
def clap(): return sum(put(np.zeros(N(.25)), a, filt(noise(.2), "bandpass", [900, 5000]) * env(.2, .001, .05), g) for a, g in ((0, .6), (.011, .6), (.022, 1)))
def hat(k=.02): return filt(noise(.12), "highpass", 8000) * env(.12, .0005, k)
class Song:
    """A loop: anything that rings past the end wraps to the start, so it repeats without a gap."""
    def __init__(s, bpm, bars): s.b = 60 / bpm; s.len = N(s.b * 4 * bars); s.x = np.zeros((s.len, 2)); s.bars = bars
    def add(s, beat, snd, g=1., p=0.):
        i = N(beat * s.b); a = (p + 1) * np.pi / 4; st = np.stack([snd * np.cos(a), snd * np.sin(a)], 1) * g * 1.41
        idx = (i + np.arange(len(st))) % s.len; np.add.at(s.x, idx, st)
    def wide(s, mix=.18):
        w = room(s.x.mean(1), 1., 1.3) ; w[:s.len] -= s.x.mean(1)[:, None]
        tail = w[s.len:]; w = w[:s.len]; w[:len(tail)] += tail; s.x = s.x + mix * w; return s.x

def challenge():  # curious, bouncy: default bed for rules and attempts
    s = Song(150, 16); ch = [(50, [62, 65, 69, 72]), (46, [62, 65, 70, 74]), (53, [60, 65, 69, 72]), (48, [60, 64, 67, 72])]
    for bar in range(16):
        root, n = ch[(bar // 2) % 4]; o = bar * 4
        for k, i in enumerate((0, 2, 1, 3, 2, 1, 3, 2)): s.add(o + k * .5, mallet(n[i] + 12 * (bar % 8 >= 6), .35), .34 * (1 if k % 2 == 0 else .7), (-.5, .5)[k % 2])
        s.add(o, bass(root - 12, .55), .5); s.add(o + 2.5, bass(root - 12, .3), .38)
        s.add(o, kick(), .75); s.add(o + 2.5, kick(), .55); s.add(o + 2, clap(), .34)
        for k in range(8): s.add(o + k * .5, hat(.015 if k % 4 else .03), .11, .3)
        if bar % 4 == 3: [s.add(o + 3 + k * .25, clap(), .1 + .05 * k) for k in range(4)]
    return s.wide()
def tension():  # countdowns: ticking, pulsing, no resolution
    s = Song(150, 16)
    for bar in range(16):
        o, r = bar * 4, [38, 38, 39, 37][(bar // 4) % 4]
        for k in range(8): s.add(o + k * .5, bass(r, .16, 2.5), .34 + .02 * bar * .5); s.add(o + k * .5, tick(2700 if k % 2 == 0 else 2000), .13, (-.4, .4)[k % 2])
        for m, p in ((r + 24, -.6), (r + 27, .6), (r + 30, 0)): s.add(o, saw(m, s.b * 4, 500 + 110 * bar), .16, p)
        if bar % 2 == 0: s.add(o, kick(), .8); s.add(o + .75, kick(), .5)
        if bar >= 8: [s.add(o + k, mallet(r + 48 + (k % 2), .25), .12, .5) for k in range(4)]
    return s.wide(.25)
def comedy():  # sneaky pizzicato and a tuba: banter, awkward plans
    s = Song(112, 16); tune = [[67, None, 70, None, 66, 67, None, 62], [None, 63, None, 67, 62, None, 58, None], [60, None, 63, None, 67, 66, None, 63], [62, None, 66, 69, None, 66, 62, None]]
    roots = [43, 39, 36, 38]
    for bar in range(16):
        o, i = bar * 4, bar % 4; r = roots[i]
        for k, m in enumerate(tune[i]):
            if m: s.add(o + k * .5, pluck(m + (12 if bar % 8 > 3 else 0), .3, .4), .42, (-.3, .3)[k % 2])
        for k in range(4): s.add(o + k, filt(bass(r if k % 2 == 0 else r + 7 - 12 * (r > 40), .22, 2.2), "lowpass", 700), .55)
        for k in range(4): s.add(o + k + .5, hat(.02), .12, .2)
        for k in (1, 3): s.add(o + k, mallet(91, .06), .1, -.4)
        if bar % 8 == 7: [s.add(o + 2 + k * .25, pluck(74 - k, .2), .3) for k in range(8)]
    return s.wide(.14)
def story():  # warm, calm voiceover bed for the "what happened next" part
    s = Song(88, 8); ch = [(41, [65, 69, 72, 76]), (43, [67, 71, 74, 77]), (45, [64, 69, 72, 76]), (36, [64, 67, 71, 74])]
    for bar in range(8):
        o = bar * 4; r, n = ch[bar % 4]
        for m, p in zip(n, (-.7, -.2, .3, .7)): s.add(o, saw(m - 12, s.b * 4.1, 900), .15, p)
        for k, i in enumerate((0, 1, 2, 3, 2, 1, 2, 1)): s.add(o + k * .5, pluck(n[i], .9, .33), .34 * (1 - .1 * (k % 2)), (-.35, .35)[k % 2])
        s.add(o, bass(r, 1.1, 1.1), .42); s.add(o + 2.5, bass(r, .6, 1.1), .28)
        s.add(o, kick(), .42); s.add(o + 2.5, kick(), .28); s.add(o + 1, clap(), .1); s.add(o + 3, clap(), .12)
        for k in range(8): s.add(o + k * .5 + (.06 if k % 2 else 0), hat(.012), .07, .4)
    return s.wide(.28)
def payoff():  # full energy: buying, winning, the big reveal. This is the bed that swells.
    s = Song(140, 16); ch = [(45, [69, 72, 76]), (41, [69, 72, 77]), (48, [67, 72, 76]), (43, [67, 71, 74])]; lead = [76, 76, 79, 76, 74, 72, 74, 76]
    for bar in range(16):
        o = bar * 4; r, n = ch[bar % 4]
        for k in (0, .75, 1.5, 2.5, 3.25):
            for m, p in zip(n, (-.7, 0, .7)): s.add(o + k, saw(m, .2, 5200, .01), .22, p)
        for k in range(4): s.add(o + k, kick(), .8); s.add(o + k + .5, hat(.05), .2, .25); s.add(o + k + .5, bass(r - 12, .18, 2.2), .42)
        s.add(o + 1, clap(), .42); s.add(o + 3, clap(), .42)
        if bar >= 8:
            for k in range(4): s.add(o + k, saw(lead[(bar % 2) * 4 + k] + 12, s.b * .8, 4200), .22, .1)
        if bar % 8 == 7: [s.add(o + 2 + k * .25, clap(), .12 + .04 * k) for k in range(8)]
    return s.wide(.2)
BEDS = dict(challenge=challenge, tension=tension, comedy=comedy, story=story, payoff=payoff)

if __name__ == "__main__":
    want = sys.argv[1] if len(sys.argv) > 1 else "all"
    if want in ("sfx", "all"): sfx()
    for k, f in BEDS.items():
        if want in ("music", "all", k):
            x = np.tanh(1.1 * f()); save(KIT / "music" / f"{k}.wav", x, .8); print(k, round(len(x) / SR, 2), "s")
