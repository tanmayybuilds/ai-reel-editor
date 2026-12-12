# AI Reel Editor

<p align="center"><img src="docs/demo.gif" width="270" alt="A finished vertical reel with word-timed captions and motion graphics"></p>

Give your AI coding agent a raw talking-head recording. Get back a finished vertical reel, with the best takes, word-timed captions, camera moves, graphics and sound.

It works with agents that can read files and run commands, such as Claude Code. Send the agent this repo's link. It installs the tools, asks about your style, then edits your recordings for Instagram Reels, YouTube Shorts and TikTok.

- **Best takes, automatically:** every retake of every line is transcribed and compared, and the best one is used.
- **Voiceover sync** to 1 ms, with video and audio cut from the same frames.
- **Word-timed captions** in your language and script, with a big hero word per line.
- **Camera moves:** punch-ins on key words, slow pushes, and a blur-in on every cut.
- **Motion graphics only on spoken words**, built from your real screenshots and screen recordings.
- **Layered sound design**, mixed to -14 LUFS.
- **A storyboard dashboard first,** with Approve, Reject and Feedback on every beat, and a final render only after you approve.
- **The editing runs on your computer:** transcription, cutting and rendering need no API keys and no GPU. The AI agent is separate: it may be a cloud service with its own account and cost, and it reads your transcripts and preview frames.

## Set up

You need an AI agent that can read files and run commands, such as [Claude Code](https://claude.com/claude-code). Pick one way:

### Way 1: double-click

1. Click the green **Code** button, choose **Download ZIP**, and unzip it where you want the studio to live.
2. Double-click the setup file:
   - **Mac:** `Setup Mac.command`. If macOS blocks it, open **System Settings > Privacy & Security** and click **Open Anyway**. It needs [Homebrew](https://brew.sh) and tells you if that is missing.
   - **Windows:** `Setup Windows.bat`. If Windows shows a warning, click **More info**, then **Run anyway**.
   - **Linux (Ubuntu or Debian):** run `bash "Setup Mac.command"` in the folder.
3. When it finishes, open your agent in that folder and paste the two lines it shows you. The agent asks about your style and saves your answers.

### Way 2: let your agent do everything

Paste this into your agent:

```
Set up my AI reel editing studio from https://github.com/tanmayybuilds/ai-reel-editor
Read AGENTS.md first and follow Part A: clone the repo, interview me one question at a time,
install everything, write my brand kit, run the smoke test, then tell me how to edit my first video.
```

The first setup downloads about 1.3 GB and takes 10 to 30 minutes. It installs FFmpeg, Node.js, Python, Chrome, whisper.cpp with its speech models, yt-dlp, and the Python and Node packages. Files it downloads directly are checked against a SHA-256 hash. It is safe to run again.

The agent asks about your language, captions, accent colour, fonts, background, pacing, sound and how you record. It works in any language that Whisper can transcribe.

## Editing a video (after setup)

1. Make a folder `Raw/<video name>/` and put in it the camera file, an optional separate voiceover, and an `Assets/` folder of screenshots and screen recordings of everything you mention.
2. Open your agent on the studio folder and paste the prompt from `Editing Style/New Reel Prompt.md`.
3. Review the storyboard dashboard it opens (`http://127.0.0.1:<port>`). Approve, reject or comment on each beat.
4. Say **"start render"**. Review the export, then approve it to move it into `Approved Videos/`.

## The look

Full-frame talking head: your real room lightly blurred, a cutout on a dark set, or the plain frame. Captions have a small lead line and one big word. The camera punches in on key words, and graphics appear on the spoken word (typing hooks, price strikes, repo cards, tiles, comment prompts and more).

For the blurred room or the cutout, leave a few seconds of empty frame at the start or end of your recording. Without one, the editor uses the plain frame.

Tool versions and troubleshooting are in [setup/INSTALL.md](setup/INSTALL.md).

## Requirements

- **macOS:** tested on Apple silicon, from a fresh install to a finished export
- **Windows 10/11:** an earlier version was used on Windows. The current installer has not been re-tested there yet
- **Ubuntu 22.04+:** installer included, not tested
- 8 GB RAM minimum (16 GB recommended), about 2 GB free disk for the tools, plus your footage
- An internet connection for setup. A cloud AI agent needs one while you edit, too

## Repository layout

```
Setup Mac.command    double-click setup for Mac (and Linux)
Setup Windows.bat    double-click setup for Windows
AGENTS.md            instructions for AI agents (setup protocol and daily rules)
CLAUDE.md            Claude Code entry point (imports AGENTS.md)
studio.json          your studio profile (written by the setup interview)
setup/               installers, interview, templates, smoke test, pinned versions
.claude/skills/      the editing skill: workflow, scripts, dashboard template
Brand Kit/           brand-kit.md plus logos and fonts
Editing Style/       the new-reel prompt and reference studies
Raw/  Exports/  References/  Approved Videos/   your media (git-ignored except READMEs)
Tools/               installed tools (git-ignored), activation scripts
```

## Third-party software

The installer downloads these from their official sources, under their own licences: [FFmpeg](https://ffmpeg.org/) (LGPL/GPL), [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and its models (MIT), [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense), [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache-2.0), [OpenCV](https://opencv.org/) (Apache-2.0), [Puppeteer](https://pptr.dev/) (Apache-2.0). The bundled fonts, Archivo and Instrument Sans, are under the SIL Open Font License.

Only download reference videos you are allowed to use, and use them for private style study.

## Licence

MIT. See [LICENSE](LICENSE).
