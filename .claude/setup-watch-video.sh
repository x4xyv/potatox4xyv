#!/bin/bash
# Installs the tools the watch-video skill needs. Runs only in Claude Code cloud
# sessions, so cloning this repo never installs anything on a personal computer.
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0

if ! command -v yt-dlp >/dev/null || ! python3 -c 'import faster_whisper' 2>/dev/null; then
  python3 -m pip install -q --root-user-action=ignore yt-dlp faster-whisper >&2 ||
    echo "watch-video: could not install yt-dlp / faster-whisper" >&2
fi
if ! command -v ffmpeg >/dev/null; then
  { apt-get update -qq && apt-get install -y -qq ffmpeg; } >&2 ||
    echo "watch-video: could not install ffmpeg" >&2
fi
exit 0
