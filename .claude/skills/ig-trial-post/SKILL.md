---
name: ig-trial-post
description: Post a finished reel to your Instagram account as a real TRIAL reel (shown to non-followers first), optionally with a trending track from Instagram's own library, then verify whether it actually went out as a trial and report honestly. Use whenever the user says "post it", "approve and post", "publish this reel", "put it up as a trial", "upload to Instagram", "add trending music when posting", or approves a finished reel from faceless-reel or talking-head-reel.
---

# ig-trial-post

Posts one approved reel as an Instagram trial reel through the Meta Graph API using `Tools/post_trial_reel.py` (stdlib Python) and verifies the result instead of trusting the API's initial "success".

Credentials live in the studio's git-ignored `.env` (`IG_ACCESS_TOKEN`, `IG_USER_ID`, `IG_API_HOST=graph.facebook.com`, `IG_API_VERSION=v22.0`). Never print, echo, or paste tokens—not even masked.

## Why verification matters

Resumable upload + `audio_configuration` can silently drop `trial_params` and `audio_configuration`, publishing as a normal reel to all followers with "Original audio". The standard `video_url` route via an ephemeral `cloudflared` tunnel is used by default, and post-publish checks inspect `is_shared_to_feed` and `media_audio_type`.

| Attempt | Route | Asked for | Result |
| --- | --- | --- | --- |
| Resumable upload | `upload_type=resumable` + `audio_configuration` | trial + track | Silently falls back to normal reel, "Original audio" |
| Standard `video_url` | Local `127.0.0.1` HTTP + `cloudflared` quick tunnel + `trial_params` | trial | **Trial reel** (`is_shared_to_feed=False`) |

## Workflow

### 1. Preflight

From the studio folder:

```powershell
python Tools\post_trial_reel.py --check
```

This checks the account, post count, and followers. Trial reels require an eligible public professional account (typically 200+ followers with the Trial toggle visible in the Instagram app). If the token returns error `190`, regenerate the long-lived token and update `.env`.

### 2. Files

- **Video:** final export (`1080x1920`, `3 s–15 min`, `<= 300 MB`, H.264 + AAC) from `Exports\...\`.
- **Caption:** re-read against the final voiceover and lint it:
  ```powershell
  python .claude\skills\ig-caption\caption.py caption.txt --keywords "your,keywords"
  ```
  It must print `READY`.

### 3. Music (optional)

1. **Instagram audio via API:**
   ```powershell
   python Tools\post_trial_reel.py --audio-list
   python Tools\post_trial_reel.py --audio-list "phonk"
   ```
   Attach with `--audio-id ID --audio-volume 15-20 --video-volume 100`. Combining `--audio-id` with trial reels is experimental; warn the user that Instagram may drop the track or publish normally and ask for confirmation first.
2. **Royalty-free music mixed into the MP4** (`stock.py music` -> `add_sounds.py`). Always survives posting.
3. **Creator adds trending audio manually in the Instagram app** when graduating the trial.

### 4. Dry run

Run without `--publish` and show the user the full summary (account, file, size, graduation mode, music, caption):

```powershell
python Tools\post_trial_reel.py "<export.mp4>" --caption-file "<caption.txt>"
```

### 5. Explicit confirmation gate

Posting is public and irreversible via API. Only pass `--publish` after the user gives explicit approval for **this** exact video, caption, and music choice.

### 6. Publish

```powershell
python Tools\post_trial_reel.py "<export.mp4>" --caption-file "<caption.txt>" --publish
```

`post_trial_reel.py` copies only the MP4 to a temp folder, serves it on `127.0.0.1`, opens an ephemeral `cloudflared` quick tunnel (`trycloudflare.com`, checked via `1.1.1.1` DNS), creates the Graph API container with `trial_params` (`MANUAL` by default, or `--graduation SS_PERFORMANCE`), polls until `FINISHED`, publishes, and shuts down the tunnel.

### 7. Verify what went out

Inspect the printed verification fields:
- **Trial signs:** `is_shared_to_feed=False` and unchanged post count. Ask the user to confirm the Trial badge in the Instagram app.
- **Music (if attached):** `media_audio_type` (`ORIGINAL_SOUND` means Instagram dropped the track).
