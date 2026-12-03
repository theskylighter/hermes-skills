---
name: youtube-watchlater-reminder
description: "Weekly YouTube Watch Later playlist digest to Discord."
version: 1.0.0
author: Hermes Agent
tags: [youtube, watch-later, discord, cron, reminder]
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [youtube, watch-later, discord, cron, reminder]
    related_skills: [discord-api-posting, cron-scheduler]
---

# YouTube Watch Later Weekly Reminder

Automated weekly digest of YouTube Watch Later playlist posted to a dedicated Discord channel.

## When to use

- User wants a weekly summary of their Watch Later playlist
- User wants to review saved videos without opening YouTube
- Set up as a cron job for recurring delivery

## Required environment variables (in ~/.hermes/.env)

```bash
YOUTUBE_API_KEY=your_youtube_data_api_v3_key
WATCH_LATER_PLAYLIST_ID=WLxxxxxxxxxxxxxxx  # or set YOUTUBE_CHANNEL_ID=UCxxxxxxxxxxxxxxx
DISCORD_BOT_TOKEN=your_discord_bot_token
```

**Get YouTube API key:** Google Cloud Console → APIs & Services → Credentials → Create API Key → Restrict to YouTube Data API v3

**Get Watch Later playlist ID:** Go to `https://www.youtube.com/feed/watch_later` → URL shows `list=WL...` → copy that value

## Script

Location: `~/.hermes/scripts/youtube_watchlater_reminder.py`

```python
#!/usr/bin/env python3
# Fetches Watch Later playlist and posts to Discord channel SNOWFLAKE_ID_PLACEHOLDER
```

## Cron Setup

```bash
# Weekly on Sunday 9 AM
0 9 * * 0 ~/.hermes/scripts/youtube_watchlater_reminder.py >> ~/.hermes/cron/logs/youtube_watchlater.log 2>&1
```

## Discord Channel

**Fixed channel:** `SNOWFLAKE_ID_PLACEHOLDER` (YouTube Watch Later reminders only)

**Routing rule:** This channel receives ONLY the weekly Watch Later digest. No other content types.

## Verification

After setting up .env vars, test manually:

```bash
cd ~/.hermes/scripts && python3 youtube_watchlater_reminder.py
```

Should post a formatted message with video titles, channels, and links to the Discord channel.

## Pitfalls

- **API quota:** YouTube Data API v3 has 10,000 units/day. PlaylistItems.list costs 1 unit per request. 20 videos = 1 request. Well within limits.
- **Playlist ID format:** Must be `WL` + channel_id[2:] (removing `UC` prefix). If using channel ID, script auto-converts.
- **Private playlist:** Watch Later is private by default. API key must belong to the same Google account that owns the playlist, or use OAuth (not implemented).
- **2000 char limit:** Script truncates at 15 videos to stay under Discord limit.
- **Rate limits:** Discord API allows ~5 messages/sec per channel. Single weekly post is fine.
