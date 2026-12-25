"""Apply the creator's personality, name, handle, accent colour, logo and fonts from studio.json / Brand Kit/
to the reel templates (or a specific Edit folder).

Usage, from the studio folder:
  python .claude/skills/talking-head-reel/scripts/apply_branding.py
  python .claude/skills/talking-head-reel/scripts/apply_branding.py --logo "Brand Kit/logo.png" --preset amber
  python .claude/skills/talking-head-reel/scripts/apply_branding.py --hex "#7C5CFF" --name violet --handle "@mybrand"
  python .claude/skills/talking-head-reel/scripts/apply_branding.py --target "Raw/<Video>/Edit"
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL.parent
STUDIO = SKILLS.parents[1]
LOGO_EXTS = {".png", ".svg", ".jpg", ".jpeg", ".webp"}
FONT_EXTS = {".woff2", ".woff", ".ttf", ".otf"}


def find_logo(explicit=None):
    if explicit:
        p = Path(explicit)
        if not p.is_absolute():
            p = (STUDIO / p).resolve()
        if not p.is_file():
            raise SystemExit(f"logo file not found: {p}")
        return p
    brand_dir = STUDIO / "Brand Kit"
    for pat in ("logo.*", "brand-logo.*", "logo/*", "brand/*"):
        for f in sorted(brand_dir.glob(pat)):
            if f.is_file() and f.suffix.lower() in LOGO_EXTS:
                return f
    return None


def sync_logo(logo, target_assets):
    target_assets.mkdir(parents=True, exist_ok=True)
    for old in target_assets.glob("brand-logo.*"):
        old.unlink()
    if logo is None:
        return None
    dst = target_assets / f"brand-logo{logo.suffix.lower()}"
    shutil.copy2(logo, dst)
    return f"assets/{dst.name}"


def sync_fonts(fonts_dir):
    if not fonts_dir.is_dir():
        return []
    copied = []
    dests = [
        SKILL / "template" / "storyboard" / "fonts",
        SKILLS / "property-tour-reel" / "template" / "editor" / "fonts",
        STUDIO / "Tools" / "HyperFrames" / "assets" / "fonts",
    ]
    for f in sorted(fonts_dir.iterdir()):
        if f.is_file() and f.suffix.lower() in FONT_EXTS:
            for d in dests:
                if d.parent.exists():
                    d.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, d / f.name)
            copied.append(f.name)
    return copied


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", help="optional Edit project folder (defaults to studio templates)")
    ap.add_argument("--name", help="creator or brand display name (updates brand.json)")
    ap.add_argument("--handle", help="social handle shown on tags/end-cards, e.g. @yourname")
    ap.add_argument("--logo", help="path to logo image (.png, .svg, .jpg, .webp)")
    ap.add_argument("--preset", help="accent colour preset (cyan, amber, lime)")
    ap.add_argument("--hex", help="custom accent hex colour, e.g. #7C5CFF")
    ap.add_argument("--accent-name", help="single-word tone name for --hex")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    studio_file = STUDIO / "studio.json"
    profile = json.loads(studio_file.read_text(encoding="utf-8-sig")) if studio_file.exists() else {}

    creator = args.name or profile.get("creator") or ""
    handle = args.handle if args.handle is not None else (profile.get("handle") or "")
    initial = (creator.strip()[:1] or handle.lstrip("@").strip()[:1] or "A").upper()

    logo_cfg = profile.get("logo")
    logo_hint = args.logo or (logo_cfg.get("file") if isinstance(logo_cfg, dict) else logo_cfg)
    logo = find_logo(logo_hint)

    # Apply accent colour if requested via CLI or studio.json
    accent = profile.get("accent") or {}
    preset = args.preset
    hex_val = args.hex
    tone_name = args.accent_name
    if not (preset or hex_val) and isinstance(accent, dict):
        if accent.get("main") and accent.get("name"):
            if accent["name"] in ("cyan", "amber", "lime") and not args.hex:
                preset = accent["name"]
            else:
                hex_val = accent["main"]
                tone_name = accent["name"]

    targets = [Path(args.target).resolve()] if args.target else [SKILL / "template"]
    if preset or hex_val:
        set_accent = SKILL / "scripts" / "set_accent.py"
        for t in targets:
            cmd = [sys.executable, str(set_accent), "--target", str(t)]
            if preset:
                cmd += ["--preset", preset]
            else:
                cmd += ["--hex", hex_val, "--name", tone_name or "accent"]
            if args.force:
                cmd.append("--force")
            subprocess.run(cmd, check=True)

    # Sync logo + brand metadata to target(s), faceless template, and HyperFrames studio
    asset_targets = [t / "storyboard" / "assets" for t in targets]
    if not args.target:
        asset_targets.append(SKILLS / "faceless-reel" / "template" / "storyboard" / "assets")
        hf_assets = STUDIO / "Tools" / "HyperFrames" / "assets"
        if hf_assets.is_dir():
            asset_targets.append(hf_assets)
    logo_rel = None
    for a_dir in asset_targets:
        logo_rel = sync_logo(logo, a_dir) or logo_rel

    if not args.target:
        hf_reel = STUDIO / "Tools" / "HyperFrames" / "compositions" / "reel-9x16.html"
        if hf_reel.exists() and (preset or hex_val):
            accent_file = SKILL / "template" / "storyboard" / "accent.json"
            if accent_file.exists():
                pal = json.loads(accent_file.read_text(encoding="utf8"))["palette"]
                txt = hf_reel.read_text(encoding="utf8")
                txt = re.sub(r"--accent:\s*#[0-9a-fA-F]{6};", f"--accent: {pal['main']};", txt)
                txt = re.sub(r"rgba\(\d+,\s*\d+,\s*\d+,\s*0\.16\)", f"rgba({pal['mainRgb']}, 0.16)", txt)
                txt = re.sub(r"rgba\(\d+,\s*\d+,\s*\d+,\s*0\.12\)", f"rgba({pal['mainRgb']}, 0.12)", txt)
                hf_reel.write_text(txt, encoding="utf8")

    brand_meta = {
        "creator": creator,
        "handle": handle,
        "initial": initial,
        "logo": logo_rel,
        "personality": profile.get("personality", ""),
    }
    meta_targets = [t / "storyboard" / "brand.json" for t in targets]
    if not args.target:
        meta_targets.append(SKILLS / "faceless-reel" / "template" / "storyboard" / "brand.json")
    for m in meta_targets:
        m.parent.mkdir(parents=True, exist_ok=True)
        m.write_text(json.dumps(brand_meta, indent=2, ensure_ascii=False), encoding="utf8")

    fonts_copied = sync_fonts(STUDIO / "Brand Kit" / "fonts") if not args.target else []

    print(f"branding applied: creator={creator or '(unset)'} | handle={handle or '(unset)'} | logo={logo.name if logo else 'none'}")
    if fonts_copied:
        print("copied custom fonts:", ", ".join(fonts_copied), "(update @font-face in storyboard/style.css if filenames changed)")


if __name__ == "__main__":
    main()
