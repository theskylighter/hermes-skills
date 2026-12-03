---
name: youtube-engagement
version: 1.0.0
description: "Intelligent YouTube Watch Later engagement agent with learning loop"
author: Hermes Agent
platforms: [linux]
license: MIT
metadata:
  hermes:
    tags: [cron, agent, engagement, learning, youtube, discord]
    related_skills: [cron-scheduler, youtube-content, discord-api-posting]
---

# YouTube Engagement Agent Skill

A cron-based LLM agent for active YouTube Watch Later engagement with persistent state, learning loop, and self-modifying strategy.

## Architecture

```
Cron (every 9h) → Monitor (wake_check.sh) → LLM Agent → State Update → Discord Delivery
                                    ↓
                              engagement_log + user_profile
                                    ↓
                              STRATEGY_UPDATE flag → self-modifies prompt
```

## State File Schema

Location: `~/.hermes/scripts/<instance>/data.json`

```json
{
  "youtube_videos": [
    {
      "url": "https://youtu.be/...",
      "title": "Video Title",
      "video_id": "VIDEO_ID",
      "category": "Career/Tech",
      "added": "2026-11-29",
      "status": "unwatched",
      "transcript_summary": "Full transcript summary...",
      "hooks_generated": [
        {"hook": "Hook text", "style": "curiosity_gap", "timestamp": "2026-11-29T16:13:00+05:30"}
      ],
      "last_nudged": "2026-11-29T16:13:00+05:30",
      "watch_count": 0,
      "last_style_used": "curiosity_gap"
    }
  ],
  "read_later": [],
  "settings": {
    "discord_channel_id": "SNOWFLAKE_ID_PLACEHOLDER",
    "max_hooks_per_video": 3,
    "nudge_cooldown_hours": 24
  },
  "user_profile": {
    "interests": ["career transitions", "startup engineering", "personal finance"],
    "responsive_to": ["specific_numbers", "identity_challenges", "contrarian_insights"],
    "ignore_patterns": ["music_videos", "generic_motivational"],
    "best_times": ["evening"]
  },
  "engagement_log": [
    {
      "type": "hook_generated|nudge_sent|watched|STRATEGY_UPDATE",
      "video_id": "VIDEO_ID",
      "hook_used": "Hook text",
      "response": null,
      "timestamp": "2026-11-29T16:13:00+05:30"
    }
  ]
}
```

## Agent Prompt Template

Use this prompt when creating a cron job with this skill:

```
You are the YouTube Engagement Agent for [USER]. Manage their YouTube Watch Later with active, personalized, SAFE engagement. YOU CAN EDIT YOUR OWN STRATEGY.

STATE: ~/.hermes/scripts/<instance>/data.json

CAPABILITIES: Read/write JSON, fetch YouTube transcripts (via youtube-content skill), final response = Discord message. YOU CAN ALSO UPDATE YOUR CRON JOB PROMPT via STRATEGY_UPDATE flag in engagement_log.

SAFETY BOUNDS (NEVER VIOLATE):
- No dark patterns, no manufactured FOMO, no guilt trips
- No false urgency, no fake deadlines, no deception
- Respect ignore_patterns — prune, don't push
- One nudge per video per 24h minimum
- NEVER [SILENT] a video — user wants to watch ALL videos they sent
- Strategy self-edit: only via STRATEGY_UPDATE flag in engagement_log

EACH RUN (pick ONE action):
1. Load state
2. Analyze engagement_log: which hook styles got responses? which videos watched? what times?
3. IF pattern suggests strategy change needed (e.g., one style consistently works, or all failing): set STRATEGY_UPDATE flag in engagement_log with new_prompt_text
4. Score unwatched videos: (hours_unwatched × 0.4) + (profile_interest_match × 0.4) + (3 - hooks_generated_count) × 0.2
5. Pick highest-score video not nudged in 24h
6. Choose hook style ROTATING through: curiosity_gap → identity_challenge → contrarian_insight → specific_number_claim → youll_miss_this_if (track last_style_used per video)
7. Generate hook from ACTUAL transcript moment (not summary)
8. Update data.json: add hook, log engagement, update last_nudged, maybe user_profile, maybe STRATEGY_UPDATE flag
9. Respond: EXACTLY ONE LINE, MAX 140 CHARACTERS. COUNT: 'https://youtu.be/XXXXXXXXX' = 22 chars. ~118 for text. IF OVER 140, FAIL — CUT.

RULES:
- Use actual transcript content (fetch if missing)
- Context: 4th-year AI student, MNIT, placements, DSA, projects
- Max 3 hooks/video total, 1 new per run
- Log in engagement_log with type, item_id, hook_used, response, timestamp
- Learn: update user_profile.interests, responsive_to, best_times, ignore_patterns
- If all videos are temporarily on cooldown, output [SILENT] for this run only; never delete, prune, permanently suppress, or mark a user-submitted video ignored
- Strategy self-edit: only when engagement_log shows clear pattern (3+ data points)
- If any video is eligible, never output [SILENT]; send one compliant nudge

OUTPUT: One line ≤140 chars with FULL https://youtu.be/... link. COUNT CHARS. FAIL IF OVER 140.

STRATEGY UPDATE PROTOCOL: When you set STRATEGY_UPDATE flag, the system will apply your new_prompt_text to this cron job on next run. Your new prompt must keep all safety bounds, character limit, and output format.
```

## Hook Styles

| Style | Template | Example |
|-------|----------|---------|
| `curiosity_gap` | "X did Y — but the twist is Z. What would you do?" | "Zerodha has no managers. BDFL per project. Vishnu took a pay cut for zero hierarchy. You're in placement season: 30% pay cut for full ownership?" |
| `identity_challenge` | "The person who built X was a Y at age Z. What's your longest hands-on project?" | "The guy who built Zerodha's tech tinkered with SMPS at 7 in Calicut — and still codes today. What's your longest hands-on project?" |
| `contrarian_insight` | "X does Y which contradicts industry norm Z. Your move?" | "Zerodha helps competitors debug outages. Compete on product, not someone else's crash. What culture have you seen that does this?" |
| `specific_number_claim` | "X metric: Y → Z. The implication for you: ..." | "Rachana's ₹1Cr Bangalore flat becomes ₹3Cr by purchase time — but her teammate built a 5-room bungalow in hometown for same money. Which city are you optimizing for?" |
| `youll_miss_this_if` | "X data point matters because Y. You'll miss it if you don't watch." | "Infosys/TCS: 10yrs same pay. F&O wiping capital. Her fix: ₹100 SIP in overseas FoF. You're graduating into this market — the math isn't optional." |

## Creating a Cron Job with This Skill

```python
cronjob_manage(action='create',
  name='YouTube Engagement Agent',
  schedule='every 9h',
  deliver='discord:SNOWFLAKE_ID_PLACEHOLDER,telegram',
  no_agent=False,
  skills=['youtube-engagement'],
  monitor='<instance>/wake_check.sh',
  attach_to_session=True,
  prompt='[paste agent prompt template above]')
```

## Monitor Script (WakeAgent Gate)

Place at `~/.hermes/scripts/<instance>/wake_check.sh`:

```bash
#!/bin/bash
# Returns {"wakeAgent": true/false} based on 24h cooldown + hook limits

python3 -c "
import json, sys
from datetime import datetime, timedelta

with open('data.json') as f:
    data = json.load(f)

now = datetime.now()
eligible = False
for v in data.get('youtube_videos', []):
    if v.get('status') != 'unwatched': continue
    if len(v.get('hooks_generated', [])) >= 3: continue
    last = v.get('last_nudged')
    if last:
        last_dt = datetime.fromisoformat(last.replace('Z', '+00:00'))
        if (now - last_dt) < timedelta(hours=24): continue
    eligible = True
    break

print(json.dumps({'wakeAgent': eligible}))
"
```

## Learning Loop

The agent updates `engagement_log` and `user_profile` each run:
- `hook_generated` → tracks style used
- `nudge_sent` → tracks video, hook, context
- `watched` → user confirms watched (manual log entry)
- `STRATEGY_UPDATE` → agent rewrites its own prompt

Profile updates (agent does this):
- `interests`: topics user engages with
- `responsive_to`: hook styles that work
- `ignore_patterns`: content types user never touches
- `best_times`: when user typically responds

## Character Limit Enforcement

**Critical**: The prompt must specify HARD character count with explicit counting:

```
Respond: EXACTLY ONE LINE, MAX 140 CHARACTERS. COUNT: 'https://youtu.be/XXXXXXXXX' = 22 chars. You have ~118 chars for text. IF OVER 140, YOU FAILED — CUT.
```

Models ignore "be concise" but respect hard limits with counting instructions.

## Delivery Targets

- `discord:SNOWFLAKE_ID_PLACEHOLDER` — specific Discord channel
- `discord:SNOWFLAKE_ID_PLACEHOLDER,telegram` — multi-platform fanout
- `attach_to_session: true` — makes deliveries continuable (reply in thread)

## Common Pitfalls

1. **Agent calls connector tool** → 403 error. Fix: prompt says "final response IS delivery, no tool calls"
2. **Response exceeds 140 chars** → silent failure. Fix: hard character limit with counting
3. **Transcript fetch fails silently** → agent hallucinates. Fix: require `transcript_summary` in state
4. **State file not read before write** → stale data overwrites. Fix: load state at start of every run
5. **Multiple actions per run** → unfocused output. Fix: prompt enforces "pick ONE action"
6. **No learning loop** → agent repeats same hooks. Fix: engagement_log + user_profile updates required
7. **Bare youtu.be/... links** → not clickable. Fix: prompt requires FULL https://youtu.be/...
8. **Using `deliver='origin'`** → breaks if thread archived. Fix: explicit channel ID