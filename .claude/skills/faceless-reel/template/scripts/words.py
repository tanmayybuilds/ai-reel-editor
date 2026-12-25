"""Word times for a faceless reel's build_storyboard.py (from analysis/words.json, written by voice_beats.py).

    from words import at, caps, lead_list, words
    at("beat-02", "Handy")            -> beat-relative start time of the first word matching "Handy"
    at("beat-02", "hai", nth=2)       -> the second "hai"
    caps("beat-02", ["HANDY", "FREE"], y=1130, tone="cyan")
        -> two-tier `cap` overlays: the beat split into one phrase per hero word, each with its lead words,
           the hero word timed on its spoken word, and tail words, covering every spoken word.
Matching ignores case and punctuation. A hero can be several words ("OPEN SOURCE"), matched in order.
    chunks("beat-02", keys=["Upscayl", "free"], y=1440)
        -> style 04 `s4cap` overlays: 2-4 word chunks that cover every spoken word, keywords in the accent.
"""
import json, re
from pathlib import Path

EDIT = Path(__file__).resolve().parents[1]
_W = json.loads((EDIT / "analysis" / "words.json").read_text(encoding="utf8"))


def norm(s):
    return re.sub(r"[^a-z0-9₹$%]", "", s.lower())


def words(beat):
    return _W[beat]


def index(beat, word, nth=1, after=0):
    target = [norm(x) for x in word.split()]
    ws = [norm(w[0]) for w in _W[beat]]
    seen = 0
    for i in range(after, len(ws) - len(target) + 1):
        if ws[i:i + len(target)] == target:
            seen += 1
            if seen == nth:
                return i
    raise KeyError(f"{beat}: no '{word}' (#{nth}) in: {' '.join(w[0] for w in _W[beat])}")


def at(beat, word, nth=1, lead=0.0):
    """Start time of a spoken word, minus `lead` seconds (graphics land 0.05 to 0.3 s before their word)."""
    return round(max(0.0, _W[beat][index(beat, word, nth)][1] - lead), 3)


def end(beat):
    return _W[beat][-1][2] if _W[beat] else 0.0


def lead_list(beat, i, j):
    """[[word, at], ...] for words i..j-1, the format `cap` lead/tail and karaoke lists use."""
    return [[w[0], round(w[1], 3)] for w in _W[beat][i:j]]


def caps(beat, heroes, y=1130, tone="cyan", ink=False, out=None, start=None, **extra):
    """Split the beat at each hero word into consecutive two-tier captions that cover every spoken word.
    start="To" begins the captions at that word (when a typer, tiles or a card already carries the earlier words)."""
    ws = _W[beat]
    first = index(beat, start) if start else 0
    spots, after = [], first
    for hero in heroes:
        i = index(beat, hero, after=after)
        n = len(hero.split())
        spots.append((i, n, hero))
        after = i + n
    # Phrase k runs from bounds[k] to bounds[k+1]. Between two heroes the break goes after the first sentence end
    # (. ? ! or ,) following hero k; without one, the next phrase starts right at the next hero.
    bounds = [first]
    for k in range(len(spots) - 1):
        i, n, _ = spots[k]
        nxt = spots[k + 1][0]
        cut = next((m + 1 for m in range(i + n, nxt) if re.search(r"[.?!,]$", ws[m][0])), nxt)
        bounds.append(cut)
    bounds.append(len(ws))
    result = []
    for k, (i, n, hero) in enumerate(spots):
        lo, cut = bounds[k], bounds[k + 1]
        t_in = max(0.0, ws[lo][1] - 0.04)
        t_out = ws[cut][1] - 0.02 if cut < len(ws) else (out if out is not None else ws[-1][2] + 0.6)
        cap = {"type": "cap", "in": round(t_in, 3), "out": round(t_out, 3), "y": y, "tone": tone,
               "lead": lead_list(beat, lo, i), "word": hero.upper(), "wordAt": round(ws[i][1], 3),
               "tail": lead_list(beat, i + n, cut)}
        if ink:
            cap["ink"] = True
        cap.update(extra)
        result.append(cap)
    return result


def chunks(beat, keys=(), y=1290, size=3, start=None, stop=None, type="s4cap", **extra):
    """Short caption chunks (styles 01, 02, 04, 05). A chunk ends at punctuation or after `size` words (one more word
    is allowed when it ends a sentence, so no word is left alone). Each chunk stays until the next one starts.
    keys: words to colour (case and punctuation ignored); start/stop: first word, and the word to stop before."""
    ws = _W[beat]
    lo = index(beat, start) if start else 0
    hi = index(beat, stop, after=lo) if stop else len(ws)
    hot = {norm(k) for key in keys for k in key.split()}
    groups, cur = [], []
    for i in range(lo, hi):
        cur.append(i)
        punct = re.search(r"[.?!,;:]$", ws[i][0])
        nxt_ends = i + 1 < hi and re.search(r"[.?!,;:]$", ws[i + 1][0])
        if punct or (len(cur) >= size and not (nxt_ends and len(cur) == size)) or len(cur) > size:
            groups.append(cur)
            cur = []
    if cur:
        if len(cur) == 1 and groups and len(groups[-1]) < size + 1:
            groups[-1] += cur
        else:
            groups.append(cur)
    out = []
    for k, g in enumerate(groups):
        t_in = max(0.0, ws[g[0]][1] - 0.06)
        t_out = ws[groups[k + 1][0]][1] - 0.06 if k + 1 < len(groups) else ws[g[-1]][2] + 0.5
        item = {"type": type, "in": round(t_in, 3), "out": round(t_out, 3), "y": y,
                "words": [[ws[i][0], round(ws[i][1], 3)] + ([1] if norm(ws[i][0]) in hot else []) for i in g]}
        item.update(extra)
        out.append(item)
    return out
