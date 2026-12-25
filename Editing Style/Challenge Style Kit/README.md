# Challenge Style Kit

Everything needed to edit in the style of the six reference Shorts. All sounds, music and pictures here are original.
Why and when to use each piece: [STYLE-GUIDE.md](STYLE-GUIDE.md). Look at everything at once: [contact-sheet.png](contact-sheet.png).

| Folder | Contents |
|---|---|
| `sfx/` | 35 sound effects |
| `music/` | 5 loops: `challenge`, `tension`, `comedy`, `story`, `payoff` |
| `graphics/` | Timers, prices, levels, arrows, tool tiles, meter, buttons, hearts, cracked glass, speed lines |
| `memes/` | 12 cartoon reactions |
| `engine/` | The add-on for an edit project |
| `build/` | The scripts that draw and synthesise all of it |

## Start an edit

```
python .claude/skills/talking-head-reel/scripts/new_project.py "Raw/<Video>" --bg plain
python "Editing Style/Challenge Style Kit/engine/apply.py" "Raw/<Video>/Edit"
```

Use the venv Python. Then follow the talking-head-reel skill as usual: storyboard, approval, render. `apply.py` changes only that project, saves each original as `*.before-challenge`, and can be run again to refresh the kit.

In a kit project, cuts are hard (no soft focus, no automatic whoosh). Set `"noBlur": false` or `"hardCut": false` on a beat to get the house behaviour back.

## Picture effects: `"fx"` on a beat

`{"type": "red_wash", "at": 1.2, "dur": 0.45}` with times in seconds inside the beat.
Types: `freeze`, `whip_in`, `glitch`, `bw`, `red_wash` (`"mode": "ramp"` builds into the cut), `green_wash`, `white_flash`, `shake`, `radial`, `vignette`, `punch`, `glow`, `shine`. Options are listed at the top of `engine/challenge_fx.py`.

## Graphics: `"overlays"` on a beat (x/y = centre, all need `in` and `out`)

| Type | Example |
|---|---|
| `chCap` | `{"type":"chCap","in":0,"out":1.7,"words":[["ek",0.05],["golgappa",0.3,"yellow"],["₹10",0.9,"green"]]}` |
| `chTimer` | `"steps": [[0,10],[0.4,9],[0.8,3],[1.2,2],[1.6,1],[2,0]]` (time, number shown) |
| `chCount` | `"steps": [[0,"3"],[0.8,"2"],[1.6,"1"]]` |
| `chPause` | `"x":540,"y":520` on the forehead. Use a close-up from a camera move, as he does; add the `freeze` effect only if the person will not hold still |
| `chShock` | `"text":"!!"` |
| `chSticker` | `"src":"shocked"` (kit name) or `"assets/phone.png"`, `"w":340`, `"from":"left"`, `"rot":-8` |
| `chPrice` | `"from":500,"to":8000` or `"text":"₹60,000","tone":"red","strikeAt":1.2` |
| `chLevel`, `chTool` | `"n":3`, `"text":"Hammer"` |
| `chHud` | `"items":[{"src":"assets/a.png","state":"active","changes":[[1.2,"failed"]]},{"text":"2"}]` |
| `chGauge` | `"to":0.95` (0 weak, 1 strong) |
| `chCta` | `"text":"FOLLOW","clickAt":1.2` or `"kind":"comment"` |
| `chEyes`, `chCrack`, `chHearts` | `"eyes":[[480,600],[600,600]]` (for cartoons), `"x","y","w"`, `"x","y"` |

## Sound and music

Each effect and graphic brings its own sound. `"sfx": "boom_big"` changes it, `"sfx": false` silences it, and `"cues": [[0.2,"crickets",0.5]]` on a beat adds more.

Music goes at the top level of `storyboard.json`:

```
"music": [{"bed": "challenge", "from": "beat-01"}, {"bed": "story", "from": "beat-05"}, {"bed": "payoff", "from": "beat-07"}]
```

It plays 17 dB under the voice and stops by itself on `freeze`, `bw`, `chPause` and red pulses. On a beat, `"musicSwell": [[a,b]]` raises it and `"musicOut": [[a,b]]` stops it. You can drop in another loop you have the rights to: save it as a 48 kHz WAV in `music/`.

## Rebuild

`build/make_sounds.py` and `build/make_graphics.cjs` remake the files after a change.
