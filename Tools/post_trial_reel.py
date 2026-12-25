#!/usr/bin/env python3
"""Publish or preflight-check an Instagram Trial Reel via the Meta Graph API.

Credentials are read from the studio's git-ignored .env (and .env.local if present):
  IG_ACCESS_TOKEN   Long-lived Instagram Graph API user/page access token
  IG_USER_ID        Instagram Business/Creator account ID
  IG_API_HOST       Default: graph.facebook.com
  IG_API_VERSION    Default: v22.0

Tokens are never printed or echoed in logs or errors.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
MAX_VIDEO_MB = 300


def load_studio_env() -> None:
    """Populate os.environ from STUDIO/.env and STUDIO/.env.local (.env.local wins)."""
    for idx, fname in enumerate((".env", ".env.local")):
        fpath = STUDIO / fname
        if not fpath.exists():
            continue
        override = idx > 0
        for raw in fpath.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if not k or not v:
                continue
            if override or k not in os.environ or not os.environ[k]:
                os.environ[k] = v


def redact(text: str, secret: str) -> str:
    """Ensure the access token never appears in errors or console output."""
    if secret:
        text = text.replace(secret, "[REDACTED]")
        text = text.replace(urllib.parse.quote(secret, safe=""), "[REDACTED]")
    return re.sub(r"(access_token=)[^&\s\"']+", r"\1[REDACTED]", text)


def require_config() -> tuple[str, str, str, str]:
    load_studio_env()
    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    user_id = os.environ.get("IG_USER_ID", "").strip()
    host = os.environ.get("IG_API_HOST", "graph.facebook.com").strip() or "graph.facebook.com"
    version = os.environ.get("IG_API_VERSION", "v22.0").strip() or "v22.0"
    missing = [k for k, v in (("IG_ACCESS_TOKEN", token), ("IG_USER_ID", user_id)) if not v]
    if missing:
        raise SystemExit(
            f"Missing {', '.join(missing)} in .env. Copy .env.example to .env and add your Instagram Graph API credentials."
        )
    return token, user_id, host, version


def api_request(
    method: str,
    url: str,
    token: str,
    payload: dict | None = None,
    raw_headers: dict[str, str] | None = None,
    raw_body: bytes | None = None,
    timeout: int = 30,
) -> dict:
    headers = dict(raw_headers or {})
    data: bytes | None = raw_body
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(body)
        except Exception:
            err_json = None
        if isinstance(err_json, dict) and "error" in err_json:
            err = err_json["error"]
            code = err.get("code")
            msg = redact(str(err.get("message", body)), token)
            hint = ""
            if code == 190:
                hint = " (Token expired or invalid: regenerate your long-lived Instagram token and update .env.)"
            raise RuntimeError(f"Graph API error {code}: {msg}{hint}") from None
        raise RuntimeError(f"HTTP {exc.code}: {redact(body, token)}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {redact(str(exc.reason), token)}") from None


def get_account_info(token: str, user_id: str, host: str, version: str) -> dict:
    fields = urllib.parse.urlencode(
        {"fields": "username,followers_count,media_count,account_type", "access_token": token}
    )
    return api_request("GET", f"https://{host}/{version}/{user_id}?{fields}", token)


def cmd_check() -> int:
    token, user_id, host, version = require_config()
    info = get_account_info(token, user_id, host, version)
    followers = info.get("followers_count", "?")
    print("Instagram account ready:")
    print(f"  username       : @{info.get('username', '?')}")
    print(f"  ig_user_id     : {user_id}")
    print(f"  account_type   : {info.get('account_type', '?')}")
    print(f"  followers      : {followers}")
    print(f"  media_count    : {info.get('media_count', '?')}")
    print(f"  endpoint       : https://{host}/{version}")
    if isinstance(followers, int) and followers < 200:
        print("  note           : Trial reels typically require an eligible public professional account (200+ followers).")
    return 0


def cmd_audio_list(query: str | None, audio_type: str) -> int:
    token, user_id, host, version = require_config()
    params = {"audio_type": audio_type, "user_id": user_id, "access_token": token}
    if query:
        params["search_query"] = query
    qs = urllib.parse.urlencode(params)
    res = api_request("GET", f"https://{host}/{version}/ig_audio?{qs}", token)
    tracks = res.get("audio") or res.get("data") or []
    if not tracks:
        print("No tracks returned (Audio API requires a Facebook Login token linked to your IG professional account).")
        return 0
    for t in tracks:
        dur_s = round((t.get("duration_in_ms") or 0) / 1000, 1)
        print(f"{t.get('audio_id', '?'):<18}  {t.get('title', '?')} — {t.get('display_artist', '?')} ({dur_s}s, {t.get('audio_type', audio_type)})")
    return 0


class RangeHTTPHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler supporting Range/HEAD for serving a single MP4 from a temp dir."""

    def log_message(self, format: str, *args) -> None:
        return  # stay quiet on stderr

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path) or not os.path.exists(path):
            self.send_error(404, "Not found")
            return None
        size = os.path.getsize(path)
        range_hdr = self.headers.get("Range")
        if range_hdr and range_hdr.startswith("bytes="):
            spec = range_hdr.split("=", 1)[1].split(",", 1)[0].strip()
            start_s, _, end_s = spec.partition("-")
            start = int(start_s) if start_s else 0
            end = int(end_s) if end_s else size - 1
            end = min(end, size - 1)
            if start > end or start < 0:
                self.send_error(416, "Range Not Satisfiable")
                return None
            length = end - start + 1
            self.send_response(206)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()
            f = open(path, "rb")
            f.seek(start)
            self._range_remaining = length
            return f
        self._range_remaining = None
        self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(size))
        self.end_headers()
        return open(path, "rb")

    def copyfile(self, source, outputfile) -> None:
        remaining = getattr(self, "_range_remaining", None)
        if remaining is None:
            shutil.copyfileobj(source, outputfile)
            return
        bufsize = 64 * 1024
        while remaining > 0:
            chunk = source.read(min(bufsize, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


def verify_tunnel_dns_1111(hostname: str, timeout: int = 30) -> bool:
    """Poll Cloudflare DoH (1.1.1.1) until the ephemeral tunnel subdomain resolves."""
    deadline = time.time() + timeout
    doh_url = f"https://1.1.1.1/dns-query?{urllib.parse.urlencode({'name': hostname, 'type': 'A'})}"
    while time.time() < deadline:
        try:
            req = urllib.request.Request(doh_url, headers={"Accept": "application/dns-json"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("Status") == 0 and data.get("Answer"):
                    return True
        except Exception:
            pass
        time.sleep(1.0)
    return False


def start_cloudflared_tunnel(local_port: int, filename: str) -> tuple[subprocess.Popen, str]:
    exe = shutil.which("cloudflared")
    if not exe:
        raise SystemExit(
            "cloudflared is not installed on PATH. Install it (Windows: winget install --id Cloudflare.cloudflared -e; macOS: brew install cloudflared)."
        )
    proc = subprocess.Popen(
        [exe, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{local_port}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    tunnel_url: str | None = None
    deadline = time.time() + 30
    pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
    assert proc.stdout is not None
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            if proc.poll() is not None:
                break
            time.sleep(0.1)
            continue
        m = pattern.search(line)
        if m:
            tunnel_url = m.group(0)
            break
    if not tunnel_url:
        proc.terminate()
        raise RuntimeError("cloudflared did not emit a trycloudflare.com URL within 30s.")
    host = urllib.parse.urlparse(tunnel_url).hostname or ""
    if not verify_tunnel_dns_1111(host, timeout=30):
        print(f"warning: 1.1.1.1 DoH did not yet resolve {host}; continuing after short wait.", file=sys.stderr)
        time.sleep(3)
    return proc, f"{tunnel_url}/{filename}"


def publish_reel(args: argparse.Namespace) -> int:
    video_path = Path(args.video).resolve()
    if not video_path.exists():
        raise SystemExit(f"Video file not found: {video_path}")
    size_mb = video_path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_VIDEO_MB:
        raise SystemExit(f"Video is {size_mb:.1f} MB (Instagram Reels limit is {MAX_VIDEO_MB} MB).")

    caption = args.caption or ""
    if args.caption_file:
        caption = Path(args.caption_file).read_text(encoding="utf-8").strip()

    token, user_id, host, version = require_config()
    info = get_account_info(token, user_id, host, version)
    media_before = info.get("media_count")

    if args.audio_id and not args.trial_ok and args.publish:
        raise SystemExit(
            "Combining --audio-id with trial_params is experimental (Instagram may drop the track or publish as a normal reel). Confirm with the user and re-run with --trial-ok."
        )
    if args.resumable and args.publish and not args.trial_ok:
        raise SystemExit(
            "Resumable upload may silently drop trial_params on some Meta Graph versions. Use default video_url + cloudflared, or pass --trial-ok to proceed."
        )

    print("Trial Reel summary:")
    print(f"  account        : @{info.get('username', '?')} ({user_id}, media_count={media_before})")
    print(f"  video          : {video_path} ({size_mb:.2f} MB)")
    print(f"  route          : {'resumable' if args.resumable else 'video_url via ephemeral cloudflared tunnel'}")
    print(f"  graduation     : {args.graduation}")
    if args.audio_id:
        print(f"  audio_id       : {args.audio_id} (audio_volume={args.audio_volume}, video_volume={args.video_volume}) [experimental with trial]")
    else:
        print("  audio_id       : none (uses audio track inside MP4)")
    print(f"  caption        :\n---\n{caption}\n---")

    if not args.publish:
        print("\nDRY RUN: nothing was uploaded. Pass --publish after explicit user confirmation.")
        return 0

    tmpdir = Path(tempfile.mkdtemp(prefix="trial_reel_"))
    server = None
    tunnel_proc = None
    try:
        served_name = f"{uuid.uuid4().hex}.mp4"
        shutil.copy2(video_path, tmpdir / served_name)

        handler = functools.partial(RangeHTTPHandler, directory=str(tmpdir))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()

        container_payload: dict = {
            "media_type": "REELS",
            "caption": caption,
            "trial_params": {"graduation_strategy": args.graduation},
            "access_token": token,
        }
        if args.audio_id:
            container_payload["audio_configuration"] = {
                "audio_id": str(args.audio_id),
                "audio_volume": int(args.audio_volume),
                "video_volume": int(args.video_volume),
            }

        if args.resumable:
            container_payload["upload_type"] = "resumable"
            created = api_request("POST", f"https://{host}/{version}/{user_id}/media", token, payload=container_payload)
            creation_id = created["id"]
            upload_uri = created.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{version}/{creation_id}"
            file_bytes = (tmpdir / served_name).read_bytes()
            api_request(
                "POST",
                upload_uri,
                token,
                raw_headers={
                    "Authorization": f"OAuth {token}",
                    "offset": "0",
                    "file_size": str(len(file_bytes)),
                    "Content-Type": "application/octet-stream",
                },
                raw_body=file_bytes,
                timeout=300,
            )
        else:
            tunnel_proc, video_url = start_cloudflared_tunnel(port, served_name)
            print(f"\nServing temporary video URL on ephemeral tunnel (creation in progress)...")
            container_payload["video_url"] = video_url
            created = api_request("POST", f"https://{host}/{version}/{user_id}/media", token, payload=container_payload)
            creation_id = created["id"]

        print(f"Container created: {creation_id}. Polling processing status...")
        status_qs = urllib.parse.urlencode({"fields": "status_code,status", "access_token": token})
        for _ in range(36):
            st = api_request("GET", f"https://{host}/{version}/{creation_id}?{status_qs}", token)
            code = st.get("status_code")
            if code == "FINISHED":
                break
            if code in {"ERROR", "EXPIRED"}:
                raise RuntimeError(f"Container failed ({code}): {st.get('status')}")
            time.sleep(5)
        else:
            raise RuntimeError("Timed out waiting for Meta to finish processing the video container.")

        pub = api_request(
            "POST",
            f"https://{host}/{version}/{user_id}/media_publish",
            token,
            payload={"creation_id": creation_id, "access_token": token},
        )
        media_id = pub["id"]
        time.sleep(3)

        verify_qs = urllib.parse.urlencode(
            {"fields": "id,permalink,is_shared_to_feed,media_audio_type", "access_token": token}
        )
        verified = api_request("GET", f"https://{host}/{version}/{media_id}?{verify_qs}", token)
        after_info = get_account_info(token, user_id, host, version)
        media_after = after_info.get("media_count")

        print("\nPublish verification:")
        print(f"  media_id          : {verified.get('id', media_id)}")
        print(f"  permalink         : {verified.get('permalink', '?')}")
        print(f"  is_shared_to_feed : {verified.get('is_shared_to_feed')}")
        print(f"  media_audio_type  : {verified.get('media_audio_type')}")
        print(f"  media_count       : {media_before} -> {media_after}")
        if verified.get("is_shared_to_feed") is False:
            print("  trial_status      : CONFIRMED non-feed trial candidate (also check Trial badge in IG app)")
        else:
            print("  trial_status      : WARNING is_shared_to_feed is not False — Instagram may have posted as a normal reel!")
        return 0
    finally:
        if tunnel_proc is not None:
            try:
                tunnel_proc.terminate()
                tunnel_proc.wait(timeout=5)
            except Exception:
                tunnel_proc.kill()
        if server is not None:
            server.shutdown()
            server.server_close()
        shutil.rmtree(tmpdir, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Preflight-check or publish an Instagram Trial Reel via Meta Graph API.")
    ap.add_argument("video", nargs="?", help="Path to final 1080x1920 MP4 export")
    ap.add_argument("--check", action="store_true", help="Verify .env credentials and account eligibility")
    ap.add_argument("--audio-list", nargs="?", const="", metavar="QUERY", help="List trending or matching Instagram Audio API tracks")
    ap.add_argument("--audio-type", default="music", choices=("music", "original_sound"), help="Audio API category (default: music)")
    ap.add_argument("--audio-id", help="Attach an Instagram Audio API track ID (experimental with trial_params)")
    ap.add_argument("--audio-volume", type=int, default=20, help="Attached track volume 0-100 (default: 20)")
    ap.add_argument("--video-volume", type=int, default=100, help="Original video audio volume 0-100 (default: 100)")
    ap.add_argument("--caption-file", help="Path to caption.txt")
    ap.add_argument("--caption", help="Inline caption string")
    ap.add_argument("--graduation", default="MANUAL", choices=("MANUAL", "SS_PERFORMANCE"), help="Trial reel graduation strategy (default: MANUAL)")
    ap.add_argument("--resumable", action="store_true", help="Use resumable upload instead of ephemeral cloudflared tunnel")
    ap.add_argument("--trial-ok", action="store_true", help="Acknowledge experimental combo warning (--audio-id / --resumable with trial)")
    ap.add_argument("--publish", action="store_true", help="Actually publish to Instagram (default without this flag is dry run)")
    args = ap.parse_args()

    if args.check:
        return cmd_check()
    if args.audio_list is not None:
        return cmd_audio_list(args.audio_list or None, args.audio_type)
    if not args.video:
        ap.error("Provide a video MP4 path, or pass --check / --audio-list.")
    return publish_reel(args)


if __name__ == "__main__":
    raise SystemExit(main())
