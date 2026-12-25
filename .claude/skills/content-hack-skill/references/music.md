# Music

The creator may want trending music for reach. Options:

## 1. Instagram's own library, attached when posting (Audio API)
- Works with Facebook Login tokens configured in `.env`. The track is licensed and the reel is listed on the sound's page.
- `python Tools/post_trial_reel.py --audio-list` gives trending music for your account; add `"phonk"` etc. to search,
  and `--audio-type original_sound` for sounds.
- Prefer instrumentals under a voiceover rather than vocals that fight speech. Example instrumental IDs from Audio API:
  - The Nerve (Elad Marish) 393903371411311
  - Knockout (Adam Griffith) 1108285910189784 · Motive (Instrumental) 1579921342191993 · Lofi Street 544713431841568
  - Top Notch 1863075957790579 · Smell So Good 1020964313240863 · Proceeds To Checkout 600710486368788
- Attach with `--audio-id ID --audio-volume 15-20 --video-volume 100`. There is no preview and no start offset.
- **Proven:** with resumable upload plus trial, the track was silently dropped (and so was the trial).
  **Unproven:** the track on the working video_url route. Before trying, tell the creator it may drop the
  track or post a normal reel; after posting, check `media_audio_type` (MUSIC vs ORIGINAL_SOUND) and the
  page's audio label.
- The API can't add music to a published reel.

## 2. Royalty-free, mixed into the file
- `stock.py music "phonk beat" --n 2 --min-dur 30` (Freesound CC0/CC-BY; needs `FREESOUND_API_KEY` in
  `.env`). Put it in the storyboard as top-level
  `"music": {"src": "music/…mp3", "gain": -20, "from": 0, "fade": 1.5}`, then run `add_sounds.py` and `assemble.py`.
- Always survives posting, and you can hear it first. It isn't a trending sound.

## 3. The creator adds it in the app
For example when they graduate the trial to followers. Zero risk; it's a manual step for them.

## Never
Download a trending song and bake it into the file: it's unlicensed, gets muted or blocked, and doesn't
count for the sound's page anyway.
