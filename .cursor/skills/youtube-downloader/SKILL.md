---
name: youtube-downloader
description: Download a YouTube video as MP4 with English subtitles into ./downloads using yt-dlp. Use whenever the user shares a YouTube URL.
---

# YouTube downloader

1. From the project root, make sure the folder exists: `mkdir -p ./downloads`
2. Download:

   ```
   yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best" --merge-output-format mp4 --write-auto-subs --sub-lang en -o "./downloads/%(title)s.%(ext)s" <URL>
   ```
3. Check the MP4 exists and plays: `ffprobe -v error -show_entries format=duration ./downloads/<file>.mp4`
4. Carry on with the user's request using that file.

## If it fails

- Outdated extractor: `pip install -U "yt-dlp[default]"`, then try once more.
- "Sign in to confirm you're not a bot", a blocked host or a private/removed video: stop and tell the user the exact error. Do not use someone's cookies, a proxy or another downloader site to get past it.
- `./downloads` is git-ignored. Never commit the videos. Credit the channel on screen when a clip is used.
