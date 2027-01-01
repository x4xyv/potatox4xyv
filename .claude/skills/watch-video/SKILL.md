---
name: watch-video
description: Watch any video like a human (YouTube, Instagram reels, TikTok, X, podcasts on YouTube, or a local file) by pulling its frames and a timestamped transcript, then learn what it teaches and, when asked, turn that knowledge into a new reusable Claude skill. Use whenever the user sends a video link (or several) and asks to watch it, summarise it, learn from it, extract the method or steps, "turn this video into a skill", copy someone's sales/marketing/coding method, or build a knowledge library from videos. Works for Arabic (including Egyptian/Gulf dialect) and English.
---

# watch-video

You can't play a video, but you can do what a human does: **look** at it (frames) and **listen** to it (transcript).
`scripts/watch.py` gets both in one command. Then you watch, learn, and (if asked) write a new skill.

## 0. Tools (check once)
Needs `python` 3.9+, `yt-dlp` and `ffmpeg` on PATH. Check with `yt-dlp --version` and `ffmpeg -version`.
If one is missing, tell the user the command for their system and **ask before installing anything**:
- Mac: `brew install yt-dlp ffmpeg`
- Windows: `winget install yt-dlp.yt-dlp Gyan.FFmpeg` (then open a new terminal)
- Any: `pip install -U yt-dlp`
Whisper (`pip install faster-whisper`) is only needed for videos **without subtitles** (most Instagram reels, some YouTube videos). The script tells you when it's needed.

## 1. Pull the video
```bash
python "<this skill folder>/scripts/watch.py" "<url or file>" --out "./watched/<short-name>"
```
Options: `--lang ar` (or `en`) to prefer that language · `--height 720` when there is small code/text on screen ·
`--every 5` for a frame every 5 s (default: about 48 frames for the whole video) ·
`--whisper large-v3-turbo` for better accuracy · `--prompt "ايه، كده، دلوقتي"` = a few dialect words for Whisper (never whole sentences, Whisper repeats them).

It writes `WATCH.md` (summary + chapters + sheet index), `transcript.txt` (`[mm:ss]` paragraphs), `sheets/*.png` (4x4 contact sheets) and `frames/` (single frames, time in the file name).
- Subtitles come first (fast, no AI needed); Whisper only runs if the video has none.
- A playlist or channel: list it first with `yt-dlp --flat-playlist --print "%(id)s %(duration)s %(title)s" <url>`, show the list, and ask before watching more than 10 videos. Run several videos one after another, each in its own `--out` folder.
- Private or login-only videos need `--cookies-from-browser chrome` added to yt-dlp: ask the user first, it uses their logged-in browser.

## 2. Watch it (really watch)
1. Read `WATCH.md`, then `transcript.txt` **completely**: no skimming, the method is usually in the middle.
2. Open **every** sheet image in `sheets/`. Use the sheet index in WATCH.md to know the time of each frame. Note what is *shown* and not said: slides, screens, code, numbers, diagrams, demos, before/after.
3. Zoom into any moment you need to read: `ffmpeg -ss <seconds> -i video.mp4 -frames:v 1 zoom.png`, then open it.
4. Auto transcripts have small errors (names, numbers, dialect). Fix them from context and the frames; flag anything you are unsure of.

## 3. Learn what it teaches
Write down, with timestamps:
- **The core idea** in one or two sentences.
- **The method**: the steps in order, as instructions someone can follow.
- **Rules / principles** and the *why* behind each.
- **Examples** from the video (and what made them work).
- **Templates, scripts, formulas, prompts** the video gives (keep these close to the original wording when they *are* the lesson).
- **Mistakes to avoid** and edge cases.
Keep what the video says separate from your own additions.

## 4. Turn it into a skill (when the user asks)
1. Pick a short kebab-case name for the **skill** (what it does), e.g. `sales-closing-method`, not the video title.
2. If `~/.claude/skills/<name>/` exists, ask before overwriting; offer to merge instead.
3. Write `~/.claude/skills/<name>/SKILL.md` from `templates/learned-skill.md`:
   - `description` says **when** to use it (the user's words: "write a sales reply", "price objection"...).
   - The body is **how to do the job**, written as instructions to yourself: not a summary of the video.
   - Put long checklists, scripts or examples in `references/*.md` next to SKILL.md and link them.
   - End with **Sources**: each video link + the timestamps you used.
   - Write the method in your own words. Don't paste the whole transcript into the skill.
4. Several videos on one topic → **one** skill: merge the steps, note where the teachers disagree.
5. Show the user the skill, where it was saved, and one example prompt that will trigger it. Then test it on one real task from the user's work if they want.

## 5. Other things users ask
- "Summarise / what does he say at 12:30" → steps 1–2, answer with timestamps.
- "Make a script / post in the same style" → steps 1–3, then write it in the user's language and context.
- "Compare these 3 videos" → watch each, then one table.

## Limits (say them when they matter)
- No music/tone reading beyond the words; visuals are sampled frames, not every frame.
- Very long videos (1h+) are fine for the transcript; frames are spaced out (≈1 per minute). Ask for `--every` on the part that matters.
- Respect the creator: the skill keeps the method, with credit in Sources.
