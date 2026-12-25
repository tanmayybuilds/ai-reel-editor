"""Search and download stock sound effects (Freesound), and stock videos and photos (Pexels, Pixabay), with credits.

Keys come from the studio's .env (git-ignored; copy .env.example): FREESOUND_API_KEY, PIXABAY_API_KEY, PEXELS_API_KEY.
Run from an edit folder (files land in its storyboard/assets/, ready for render_base.py and the overlays) or pass --out.

  python3 stock.py sfx   "whoosh"                 [--n 3] [--max-dur 4] [--license cc0|by]
  python3 stock.py music "lofi chill"             [--n 2] [--min-dur 30] [--license cc0|by]
  python3 stock.py video "typing on laptop"       [--n 3] [--source pexels|pixabay|both] [--orientation portrait|landscape|any]
  python3 stock.py photo "server room"            [--n 3] [--source pexels|pixabay|both] [--orientation portrait|landscape|any]
  add --list to only print results (nothing is downloaded); --check tests the three keys.

Files: storyboard/assets/sfx/, music/, stock/  ·  credits: <edit>/credits.json (source, author, licence, page URL).
Licences: Freesound defaults to CC0 only; --license by also allows CC-BY (credit required). NonCommercial sounds are
never fetched, because the reels are posted on an account that may earn money. Pexels and Pixabay content is free to
use under their licences; Pexels asks for photographer credit where possible, so credits.json carries it.
Standard library only, so it runs with any Python 3.
"""
import argparse, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

UA = {"User-Agent": "ai-reel-editor-stock/1.0"}


def find_studio(start):
    for p in [start, *start.parents]:
        if (p / "Tools").is_dir() and (p / "Raw").is_dir():
            return p
    return Path(__file__).resolve().parents[3]


def load_keys(studio):
    keys = {}
    env = studio / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                keys[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("FREESOUND_API_KEY", "PIXABAY_API_KEY", "PEXELS_API_KEY"):
        if os.environ.get(k):
            keys[k] = os.environ[k]
    return keys


def need(keys, name):
    if not keys.get(name):
        raise SystemExit(f"{name} is not set. Copy .env.example to .env in the studio folder and paste your key.")
    return keys[name]


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:300]
        raise RuntimeError(f"HTTP {e.code} from {url.split('?')[0]}: {body}") from None


def download(url, dest, headers=None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 16):
            f.write(chunk)
    return dest


def slug(s, n=40):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n] or "item"


# ---------- Freesound (API v2, token auth: search + HQ MP3 previews) ----------
FS_LICENSES = {"cc0": 'license:"Creative Commons 0"', "by": '(license:"Creative Commons 0" OR license:"Attribution")'}


def freesound(keys, query, n, min_dur, max_dur, lic):
    token = need(keys, "FREESOUND_API_KEY")
    filt = f"duration:[{min_dur} TO {max_dur}] {FS_LICENSES[lic]}"
    params = {"query": query, "filter": filt, "page_size": max(n * 3, 10), "sort": "score",
              "fields": "id,name,username,license,duration,previews,url,avg_rating,num_downloads"}
    hdr = {"Authorization": f"Token {token}"}
    data = None
    for path in ("search/text/", "search/"):  # Freesound renamed text search; try both
        try:
            data = get_json(f"https://freesound.org/apiv2/{path}?" + urllib.parse.urlencode(params), hdr)
            break
        except RuntimeError as e:
            if "HTTP 404" not in str(e):
                raise
    results = [r for r in (data or {}).get("results", []) if "noncommercial" not in r.get("license", "").lower()
               and "nc" not in r.get("license", "").lower().split("/")]
    out = []
    for r in results[:n]:
        out.append({"source": "freesound", "id": r["id"], "title": r["name"], "author": r["username"], "license": r["license"],
                    "duration": r.get("duration"), "page": r["url"], "url": r["previews"]["preview-hq-mp3"], "ext": ".mp3",
                    "headers": hdr})
    return out


# ---------- Pexels (videos + photos, Authorization header) ----------
def pexels(keys, kind, query, n, orientation):
    key = need(keys, "PEXELS_API_KEY")
    hdr = {"Authorization": key}
    params = {"query": query, "per_page": max(n * 2, 10)}
    if orientation != "any":
        params["orientation"] = orientation
    out = []
    if kind == "video":
        data = get_json("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(params), hdr)
        for v in data.get("videos", []):
            files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width")]
            if not files:
                continue
            # The smallest file that is still at least 1080 px on its short side, else the biggest.
            good = sorted([f for f in files if min(f["width"], f["height"]) >= 1080], key=lambda f: f["width"] * f["height"])
            best = good[0] if good else max(files, key=lambda f: f["width"] * f["height"])
            out.append({"source": "pexels", "id": v["id"], "title": slug(v.get("url", "").rstrip("/").split("/")[-1], 60),
                        "author": v.get("user", {}).get("name"), "license": "Pexels License", "duration": v.get("duration"),
                        "size": f"{best['width']}x{best['height']}", "page": v.get("url"), "url": best["link"], "ext": ".mp4"})
    else:
        data = get_json("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(params), hdr)
        for p in data.get("photos", []):
            out.append({"source": "pexels", "id": p["id"], "title": p.get("alt") or "photo", "author": p.get("photographer"),
                        "license": "Pexels License", "size": f"{p['width']}x{p['height']}", "page": p.get("url"),
                        "url": p["src"]["original"], "ext": ".jpg"})
    return out[:n]


# ---------- Pixabay (videos + photos, key in the query) ----------
def pixabay(keys, kind, query, n, orientation):
    key = need(keys, "PIXABAY_API_KEY")
    params = {"key": key, "q": query[:100], "per_page": max(n * 2, 10), "safesearch": "true"}
    out = []
    if kind == "video":
        data = get_json("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(params))
        for h in data.get("hits", []):
            v = h.get("videos", {})
            best = next((v[k] for k in ("large", "medium", "small") if v.get(k, {}).get("url")), None)
            if not best:
                continue
            w, ht = best.get("width", 0), best.get("height", 0)
            if orientation == "portrait" and w > ht or orientation == "landscape" and ht > w:
                continue
            out.append({"source": "pixabay", "id": h["id"], "title": h.get("tags", "video"), "author": h.get("user"),
                        "license": "Pixabay Content License", "duration": h.get("duration"), "size": f"{w}x{ht}",
                        "page": h.get("pageURL"), "url": best["url"], "ext": ".mp4"})
    else:
        if orientation != "any":
            params["orientation"] = {"portrait": "vertical", "landscape": "horizontal"}[orientation]
        params["image_type"] = "photo"
        data = get_json("https://pixabay.com/api/?" + urllib.parse.urlencode(params))
        for h in data.get("hits", []):
            out.append({"source": "pixabay", "id": h["id"], "title": h.get("tags", "photo"), "author": h.get("user"),
                        "license": "Pixabay Content License", "size": f"{h.get('imageWidth')}x{h.get('imageHeight')}",
                        "page": h.get("pageURL"), "url": h.get("largeImageURL") or h.get("webformatURL"), "ext": ".jpg"})
    return out[:n]


def check(keys):
    tests = [("FREESOUND_API_KEY", lambda: freesound(keys, "whoosh", 1, 0, 3, "cc0")),
             ("PEXELS_API_KEY", lambda: pexels(keys, "photo", "laptop", 1, "any")),
             ("PIXABAY_API_KEY", lambda: pixabay(keys, "photo", "laptop", 1, "any"))]
    ok = True
    for name, fn in tests:
        if not keys.get(name):
            print(f"  {name:18} not set")
            ok = False
            continue
        try:
            r = fn()
            print(f"  {name:18} OK ({len(r)} result{'s' if len(r) != 1 else ''})")
        except Exception as e:  # report and keep going: one bad key shouldn't hide the others
            print(f"  {name:18} FAILED: {str(e)[:160]}")
            ok = False
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["sfx", "music", "video", "photo", "check"])
    ap.add_argument("query", nargs="?")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--source", choices=["pexels", "pixabay", "both"], default="both")
    ap.add_argument("--orientation", choices=["portrait", "landscape", "any"], default="portrait")
    ap.add_argument("--license", choices=["cc0", "by"], default="cc0")
    ap.add_argument("--min-dur", type=float)
    ap.add_argument("--max-dur", type=float)
    ap.add_argument("--out", help="folder for the files (default: <edit>/storyboard/assets/<sfx|music|stock>)")
    ap.add_argument("--list", action="store_true", help="print results only, download nothing")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    cwd = Path.cwd()
    studio = find_studio(cwd)
    keys = load_keys(studio)
    if a.kind == "check" or a.check:
        sys.exit(0 if check(keys) else 1)
    if not a.query:
        ap.error("query required")

    if a.kind == "sfx":
        items = freesound(keys, a.query, a.n, a.min_dur or 0, a.max_dur or 4, a.license)
    elif a.kind == "music":
        items = freesound(keys, a.query, a.n, a.min_dur or 30, a.max_dur or 600, a.license)
    else:
        items = []
        if a.source in ("pexels", "both"):
            items += pexels(keys, a.kind, a.query, a.n, a.orientation)
        if a.source in ("pixabay", "both"):
            items += pixabay(keys, a.kind, a.query, a.n, a.orientation)

    edit = cwd if (cwd / "project.json").exists() else None
    folder = {"sfx": "sfx", "music": "music"}.get(a.kind, "stock")
    out = Path(a.out) if a.out else (edit / "storyboard" / "assets" / folder if edit else cwd / folder)
    credits_file = (edit or out) / "credits.json"
    credits = json.loads(credits_file.read_text(encoding="utf8")) if credits_file.exists() else []

    if not items:
        print("no results; try other words")
    for i, it in enumerate(items, 1):
        name = f"{it['source']}-{it['id']}-{slug(str(it['title']))}{it['ext']}"
        dur = f" {it['duration']:.1f}s" if isinstance(it.get("duration"), (int, float)) else ""
        print(f"{i}. {name}{dur} {it.get('size', '')}  by {it['author']}  [{it['license']}]  {it['page']}")
        if a.list:
            continue
        dest = out / name
        if not dest.exists():
            download(it["url"], dest, it.get("headers"))
        rel = dest.relative_to(edit / "storyboard") if edit and (edit / "storyboard") in dest.parents else dest
        print(f"   saved {rel}")
        credits = [c for c in credits if c.get("file") != str(rel)]
        credits.append({"file": str(rel), "source": it["source"], "author": it["author"], "license": it["license"], "page": it["page"]})
    if not a.list and items:
        credits_file.parent.mkdir(parents=True, exist_ok=True)
        credits_file.write_text(json.dumps(credits, indent=2, ensure_ascii=False), encoding="utf8")
        print("credits ->", credits_file)


if __name__ == "__main__":
    main()
