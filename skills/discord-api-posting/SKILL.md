---
title: Discord API Posting
name: discord-api-posting
description: "Send Discord messages via API when Hermes tools lack send."
version: 1.0.0
author: YOUR_NAME
license: MIT
tags: [discord, messaging, api, curl]
metadata:
  hermes:
    tags: [discord, messaging, api, curl]
    related_skills: [cron-job-management]
---

# Discord API Posting

## When to Use

Use when you need to send a message to a Discord channel and the Hermes `discord` tool cannot (it only supports `fetch_messages` and `create_thread` — no send capability). Also use when you need to send a message programmatically outside the tool's supported actions.

## Quick start

For a full API reference including embeds, components, and error codes, see [references/create-message.md](references/create-message.md). To **attach a file** (PDF, image, archive) to a message, see [references/file-upload.md](references/file-upload.md).

**Prefer the uploader script over hand-rolled curl** — it handles the multipart payload, the `discord.py` call-shape traps, and the attachment-count check:

```bash
GATEWAY_VENV="~/.hermes/installs/67ba33e99c4533f3/environments/2b46ed25ece24eb5afcd7e6e818ee1c9/venv/bin/python"
DISCORD_UPLOAD_CONTENT="**Report ready**" \
  "$GATEWAY_VENV" "$(dirname "$0")/scripts/discord_upload.py" CHANNEL_ID /path/a.pdf /path/b.zip
```

**Never assume a file was delivered.** A `MEDIA:` reply tag can post its text while dropping the attachment, and dedup can collapse a resend. Verify with the `discord` tool's `fetch_messages` and check that the message you sent has a non-empty `attachments` array before telling the user the files are there.

## Procedure

### 1. Get the bot token

Read from `~/.hermes/.env`:

```bash
grep DISCORD_BOT_TOKEN ~/.hermes/.env | cut -d= -f2
```

The token is masked in the file (`DISCORD_BOT_TOKEN=...`); the shell expands it at runtime.

### 2. Post a message to a channel

```bash
BOT_TOKEN="$DISCORD_BOT_TOKEN"
CHANNEL_ID="<channel-id>"

curl -s -X POST "https://discord.com/api/v10/channels/${CHANNEL_ID}/messages" \
  -H "Authorization: Bot ${BOT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"content": "your message here"}'
```

For formatted output, pipe through `python3 -m json.tool` or `python3 -c "import json,sys; d=json.load(sys.stdin); print(d['id'])"`.

### 3. Post a poll

Polls use the same endpoint as messages but with a `poll` object. See [references/polls.md](references/polls.md) for the full schema, the `poll_media` requirement, and the 768s duration cap.

Quick example:

```bash
curl -s -X POST "https://discord.com/api/v10/channels/${CHANNEL_ID}/messages" \
  -H "Authorization: Bot ${BOT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d @poll_payload.json
```

Where `poll_payload.json` contains the poll structure (see [references/polls.md](references/polls.md)).

### Channel-Specific Routing Rules (User Preference)

**Dedicated channels must only receive their assigned content type.** Do not forward unrelated messages to purpose-specific channels.

| Channel ID | Purpose | Allowed Content |
|---|---|---|
| `SNOWFLAKE_ID_PLACEHOLDER` | YouTube Watch Later weekly reminders | Only YouTube Watch Later digest posts (weekly cron) |
| `DISCORD_CHANNEL_ID_PLACEHOLDER` (DISCORD_HOME_CHANNEL) | General Hermes output | All other bot responses, research results, general notifications |

**Before posting**, verify the channel ID matches the content type. Sending Ori-Mnemos setup instructions or fashion advice to the YouTube reminders channel violates this rule.

---

## 4. Home channel fallback

The configured home channel ID is in `~/.hermes/.env` as `DISCORD_HOME_CHANNEL`. Use it when no specific channel is given:

```bash
grep DISCORD_HOME_CHANNEL ~/.hermes/.env | cut -d= -f2
```

## Python scripts

When posting from a Python cron/script (not shell), load the token from `.env` with `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv(os.path.expanduser("~/.hermes/.env"))
BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN", "")
```

Never hardcode a secret. The token goes in `.env` and is read at runtime, so a rotated token needs no code edit. Hardcoding a channel id is tolerated for dedicated channels, but the id silently breaks if the channel is recreated — put it in a named constant with a comment, and verify it still resolves after any channel rename or move.

For this user's channel ids and the routing rule, see the `cron-job-management` skill's `references/delivery-routing.md`.

### Verify before you send

Resolve the channel before posting, so a bad id surfaces as a name instead of a bare `404`:

```bash
python3 -c "
import os, requests
from dotenv import load_dotenv
load_dotenv(os.path.expanduser('~/.hermes/.env'))
H={'Authorization':'Bot '+os.environ['DISCORD_BOT_TOKEN']}
r=requests.get('https://discord.com/api/v10/channels/<ID>', headers=H, timeout=15)
print(r.status_code, r.json().get('name', r.json().get('message')))
"
```

Read the result before attributing a failure: `404 Unknown Channel` is an id problem (typo included), `403 Forbidden` is a permissions problem, and neither means the token is invalid. Confirm the token itself with `GET /users/@me` before suspecting it.

## Message format

- **`content`** — plain text or markdown. Discord renders **bold**, *italic*, `code`, and ~~strikethrough~~ natively.
- **Embeds** — for richer messages, add an `embeds` array to the JSON payload (Discord API docs for schema).
- **Thread creation** — the `discord` tool's `create_thread` action works when you need a thread anchored on an existing message.

## Pitfalls

- **Bot vs user token** — use `Authorization: Bot <token>` (capital B, space, token). A user token uses `Authorization: <token>` without the `Bot` prefix — these are different and the bot token is what `.env` provides.
- **Channel permissions** — the bot must have `Send Messages` permission in the target channel. If you get a `403 Forbidden`, the bot lacks permission, not that the token is wrong.
- **Rate limits** — Discord API enforces per-channel rate limits. Rapid successive posts may return `429 Too Many Requests`. Space posts by at least a few seconds in a loop.
- **Variation selectors in content** — emoji and special characters can trigger security scanners in some shell environments. If curl is flagged, write the JSON payload to a file first and reference it with `--data @file`.
- **2000 character limit** — Discord rejects messages longer than 2000 characters with `BASE_TYPE_MAX_LENGTH`. For long content (daily briefs, reports), split into logical chunks and send as separate messages. Write each chunk to a temp JSON file and POST sequentially; a 2-3 second delay between posts avoids rate limits.
- **`discord` tool cannot send** — do not attempt `send_message` or similar on the `discord` tool; it does not exist. The tool only has `fetch_messages` and `create_thread`.
- **A `404` is not proof the channel is gone.** Long numeric ids are transcribed by hand and a two-digit transposition produces the same error as a deleted channel. Re-verify the id against the API — and re-check your own earlier copy of it — before telling the user their channel no longer exists.
- **`1010 Unknown Account`** on `/@me` means the bot token itself is invalid or revoked, not a permissions problem. Reissue the token rather than re-inviting the bot or editing permissions.

## References

- [Discord Developer Docs: Create Message](https://discord.com/developers/docs/resources/channel#create-message) — full API schema including embeds, components, and filing parameters.
