"""watch.py: let Claude "watch" any video (YouTube, Instagram, TikTok, X, a local file).

Gives Claude the two things a human uses to watch a video:
  eyes  -> key frames + contact sheets (one image = many moments, times in WATCH.md)
  ears  -> a timestamped transcript (the platform's subtitles first, Whisper only if there are none)

Usage:
  python watch.py <url-or-file> [--out DIR] [--lang ar|en|auto] [--every SECONDS]
                  [--whisper small|medium|large-v3-turbo|large-v3] [--force-whisper] [--prompt "dialect words"]

Output (DIR, default ./watched/<video-id>):
  video.mp4          small video-only file for the frames (<= 480p by default, --height 720 for code)
  info.json          title, channel, duration, description, chapters
  transcript.txt     [mm:ss] lines, ready to read
  sheets/sheet_01.png ...  contact sheets, 4x4 frames each (times listed in WATCH.md)
  frames/            single full-size frames (for zooming into one moment)
  WATCH.md           summary: what is in the folder + how to read it

Needs: yt-dlp + ffmpeg on PATH. Whisper fallback needs `pip install faster-whisper` (optional).
"""
import argparse
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def run(cmd, check=True, capture=False):
    return subprocess.run(cmd, check=check, text=True, encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE if capture else None,
                          stderr=subprocess.PIPE if capture else None)


def need(tool, hint):
    if not shutil.which(tool):
        sys.exit(f"[watch] '{tool}' not found. {hint}")


def ts(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


# ---------- 1. download ----------
def choose_sub(info, langs):
    """Pick ONE subtitle track in the video's own language: manual subs first, then YouTube's auto captions.
    Never pick auto-translated tracks (e.g. 'ar-en'): they are machine translations and hit rate limits."""
    manual, auto = info.get("subtitles") or {}, info.get("automatic_captions") or {}
    own = (info.get("language") or "").split("-")[0]
    wanted = [l for l in (langs + [own, "ar", "en"]) if l]
    for l in wanted:
        for k in manual:
            if k == l or k.startswith(l + "-") and k.count("-") == 1 and len(k.split("-")[1]) > 2:
                return k
            if k.split("-")[0] == l and k != "live_chat":
                return k
    for l in wanted:
        for k in (f"{l}-orig", l):
            if k in auto:
                return k
    return None


YTDLP = ["yt-dlp", "--no-warnings", "--no-playlist", "--socket-timeout", "20", "--retries", "3",
         "--fragment-retries", "3", "--throttled-rate", "100K"]


def get_info(src, out):
    """Metadata only (title, duration, chapters, subtitle list). Fast, a few hundred KB."""
    r = run(YTDLP + ["-J", src], check=False, capture=True)
    try:
        info = json.loads(r.stdout)
    except ValueError:
        sys.exit("[watch] could not read this link. Run `yt-dlp -U` to update, or the post may be private.\n"
                 + (r.stderr or "")[-500:])
    json.dump(info, open(os.path.join(out, "info.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return info


def get_subs(src, out, key):
    run(YTDLP + ["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", key,
                 "--sub-format", "vtt/best", "--convert-subs", "vtt", "-o", os.path.join(out, "video.%(ext)s"), src],
        check=False, capture=True)


def get_media(src, out, kind, height=480):
    """kind='video': small video-only file for the frames (no audio needed).
       kind='audio': audio-only file for Whisper (only when there are no subtitles)."""
    if kind == "video":
        fmt = (f"bv*[height<={height}][vcodec^=avc1]/bv*[height<={height}]/b[height<={height}]/wv*/b")
        name = "video.%(ext)s"
    else:
        fmt, name = "ba/b", "audio.%(ext)s"
    run(YTDLP + ["-f", fmt, "-o", os.path.join(out, name), src], check=False)
    found = [p for p in glob.glob(os.path.join(out, name.split(".")[0] + ".*"))
             if not p.endswith((".part", ".ytdl", ".json", ".vtt"))]
    return found[0] if found else None


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


# ---------- 2. ears: transcript ----------
def vtt_to_lines(path):
    """Platform subtitles -> [(start_sec, text)], removing the rolling duplicates of auto-captions."""
    lines, last = [], ""
    cue_start = None
    for raw in open(path, encoding="utf-8", errors="replace"):
        raw = raw.strip()
        m = re.match(r"(\d+):(\d+):(\d+)[.,](\d+)\s+-->", raw) or re.match(r"(\d+):(\d+)[.,](\d+)\s+-->", raw)
        if m:
            g = [int(x) for x in m.groups()]
            cue_start = g[0] * 3600 + g[1] * 60 + g[2] if len(g) == 4 else g[0] * 60 + g[1]
            continue
        if not raw or raw.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or raw.isdigit() or cue_start is None:
            continue
        text = html.unescape(re.sub(r"<[^>]+>", "", raw)).strip()
        if not text or text == last or (last and last.endswith(text)):
            continue
        if last and text.startswith(last):
            text = text[len(last):].strip()
            if not text:
                continue
        lines.append((cue_start, text))
        last = text
    return lines


def group(lines, every=15):
    """Join short caption lines into ~15 s paragraphs so the transcript is readable."""
    out, buf, start = [], [], None
    for s, t in lines:
        if start is None:
            start = s
        buf.append(t)
        if s - start >= every:
            out.append((start, " ".join(buf)))
            buf, start = [], None
    if buf:
        out.append((start, " ".join(buf)))
    return out


def pick_subs(out, langs):
    subs = glob.glob(os.path.join(out, "video.*.vtt"))
    if not subs:
        return None
    return sorted(subs)[0]


def whisper(path, lang, model, prompt):
    try:
        from faster_whisper import WhisperModel
        import ctranslate2
    except ImportError:
        sys.exit("[watch] No subtitles on this video and faster-whisper is not installed.\n"
                 "        Install it once:  pip install faster-whisper   (then run again)")
    dev, comp = ("cuda", "float16") if ctranslate2.get_cuda_device_count() > 0 else ("cpu", "int8")
    print(f"[watch] transcribing with Whisper {model} on {dev} (first run downloads the model)...")
    m = WhisperModel(model, device=dev, compute_type=comp)
    segs, _ = m.transcribe(path, language=None if lang == "auto" else lang, initial_prompt=prompt,
                           beam_size=5, vad_filter=True)
    return [(s.start, s.text.strip()) for s in segs]


# ---------- 3. eyes: frames ----------
def frames(path, out, dur, every):
    if not every:  # aim for ~48 moments, never closer than 2 s, never further than 60 s
        every = min(60, max(2, round(dur / 48))) if dur else 5
    fdir, sdir = os.path.join(out, "frames"), os.path.join(out, "sheets")
    os.makedirs(fdir, exist_ok=True)
    os.makedirs(sdir, exist_ok=True)
    # Frame k (1-based) is taken at about (k-1)*every s. The time goes in the file name and in WATCH.md,
    # so it works with any ffmpeg build (many have no drawtext/freetype to burn text onto frames).
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"fps=1/{every}:round=down,scale=480:-2",
         os.path.join(fdir, "f_%04d.jpg")])
    n = len(glob.glob(os.path.join(fdir, "f_*.jpg")))
    run(["ffmpeg", "-v", "error", "-y", "-start_number", "1", "-i", os.path.join(fdir, "f_%04d.jpg"),
         "-vf", "tile=4x4:padding=6:color=black", os.path.join(sdir, "sheet_%02d.png")])
    for k in range(1, n + 1):
        t = ts((k - 1) * every).replace(":", "-")
        os.replace(os.path.join(fdir, f"f_{k:04d}.jpg"), os.path.join(fdir, f"f_{k:04d}_at_{t}.jpg"))
    return every, n, sorted(glob.glob(os.path.join(sdir, "sheet_*.png")))


def main():
    ap = argparse.ArgumentParser(description="Let Claude watch a video: frames + transcript.")
    ap.add_argument("src", help="video URL (YouTube, Instagram, TikTok, X...) or a local file")
    ap.add_argument("--out", default=None)
    ap.add_argument("--lang", default="auto", help="ar, en, ... or auto")
    ap.add_argument("--every", type=float, default=0, help="seconds between frames (default: auto)")
    ap.add_argument("--whisper", default=None, help="Whisper model if no subtitles (default: small, turbo for <10 min)")
    ap.add_argument("--force-whisper", action="store_true", help="ignore platform subtitles")
    ap.add_argument("--height", type=int, default=480, help="max video height for frames (720 for small code on screen)")
    ap.add_argument("--prompt", default=None, help="a few dialect words to guide Whisper (never full sentences)")
    a = ap.parse_args()

    need("yt-dlp", "Install: pip install -U yt-dlp   (or brew install yt-dlp / winget install yt-dlp)")
    need("ffmpeg", "Install: brew install ffmpeg (Mac) / winget install ffmpeg (Windows)")

    vid = re.sub(r"[^A-Za-z0-9_-]", "", (re.search(r"(?:v=|youtu\.be/|shorts/|reels?/|p/|video/)([A-Za-z0-9_-]+)", a.src)
                                       or re.search(r"([^/\\]+?)(?:\.\w+)?$", a.src)).group(1))[:40] or "video"
    out = os.path.abspath(a.out or os.path.join("watched", vid))
    os.makedirs(out, exist_ok=True)
    langs = [] if a.lang == "auto" else [a.lang]

    local = os.path.isfile(a.src)
    print(f"[watch] 1/3 reading the video info -> {out}")
    if local:
        info = {"title": os.path.basename(a.src), "webpage_url": os.path.abspath(a.src)}
        json.dump(info, open(os.path.join(out, "info.json"), "w", encoding="utf-8"), ensure_ascii=False)
    else:
        info = get_info(a.src, out)
    dur = float(info.get("duration") or 0) or (duration(a.src) if local else 0)

    print("[watch] 2/3 ears: transcript")
    sub = None
    if not local and not a.force_whisper:
        key = choose_sub(info, langs)
        if key:
            get_subs(a.src, out, key)
            sub = pick_subs(out, langs)
    if sub:
        src_note = f"platform subtitles ({os.path.basename(sub)})"
        lines = group(vtt_to_lines(sub))
    else:
        audio = a.src if local else get_media(a.src, out, "audio")
        if not audio:
            sys.exit("[watch] could not download the audio. Run `yt-dlp -U` and try again.")
        model = a.whisper or ("large-v3-turbo" if dur and dur <= 600 else "small")
        src_note = f"Whisper {model}"
        lines = group(whisper(audio, a.lang, model, a.prompt))
    with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as f:
        for s_, t in lines:
            f.write(f"[{ts(s_)}] {t}\n")

    print("[watch] 3/3 eyes: frames + contact sheets")
    path = a.src if local else get_media(a.src, out, "video", a.height)
    every, n, sheets = 0, 0, []
    if path:
        dur = dur or duration(path)
        every, n, sheets = frames(path, out, dur, a.every)
    else:
        print("[watch] WARNING: video download failed, transcript only (run again later for the frames)")

    chapters = info.get("chapters") or []
    md = [f"# Watched: {info.get('title', vid)}", "",
          f"- Source: {info.get('webpage_url', a.src)}",
          f"- Channel: {info.get('channel') or info.get('uploader', '?')}",
          f"- Duration: {ts(dur)}",
          f"- Transcript: transcript.txt ({len(lines)} paragraphs, from {src_note})",
          (f"- Frames: {n} (one every {every:g} s) in frames/, {len(sheets)} contact sheets in sheets/ (4x4; see the sheet index below for the time of each frame)"
           if n else "- Frames: none (video download failed: transcript only)"),
          ""]
    if chapters:
        md += ["## Chapters"] + [f"- [{ts(c.get('start_time', 0))}] {c.get('title', '')}" for c in chapters] + [""]
    desc = (info.get("description") or "").strip()
    if desc:
        md += ["## Description", desc[:3000], ""]
    md += ["## Sheet index (each sheet = 16 frames, 4 per row, left→right then top→bottom)"]
    for i, sh in enumerate(sheets):
        first, last = i * 16, min(n, (i + 1) * 16) - 1
        md.append(f"- sheets/{os.path.basename(sh)}: {ts(first * every)} → {ts(last * every)}, one frame every {every:g} s")
    md += ["", "## How to watch it",
           "1. Read transcript.txt fully (what is said).",
           "2. Look at every sheet in sheets/ (what is shown: screens, slides, code, steps, demos).",
           "3. For a moment you need to read closely: ffmpeg -ss <seconds> -i video.mp4 -frames:v 1 zoom.png"]
    open(os.path.join(out, "WATCH.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"[watch] done -> {os.path.join(out, 'WATCH.md')}")
    print(f"         transcript: {len(lines)} paragraphs ({src_note}) | frames: {n} | sheets: {len(sheets)}")


if __name__ == "__main__":
    main()
