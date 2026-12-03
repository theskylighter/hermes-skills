# Email Automation Workflow for CC Statement Analysis

Composite pattern: **Email Gateway → PDF Extraction → Financial Analysis → Scheduled Delivery**

## Architecture

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│  Email Gateway      │────▶│  PDF Processing     │────▶│  Cron Scheduler     │
│  (IMAP/SMTP)        │     │  (financial-        │     │  (cron-scheduler)   │
│                     │     │   statement-analysis)│     │                     │
│ • Dedicated inbox   │     │ • pdftotext         │     │ • Monthly trigger   │
│ • App password      │     │ • Parser per card   │     │ • no_agent script   │
│ • Allowed senders   │     │ • Categorization    │     │ • Multi-delivery    │
└─────────────────────┘     │ • Report gen (PDF,  │     │   (Telegram, Email, │
                            │   HTML, MD, JSON)   │     │   Obsidian)         │
                            └─────────────────────┘     └─────────────────────┘
```

## Setup Steps

### 1. Email Gateway Configuration

```bash
hermes gateway setup
# Select: Email
# Enter:
# EMAIL_ADDRESS=hermes-cc-statements@gmail.com
# EMAIL_PASSWORD=<gmail-app-password>
# EMAIL_IMAP_HOST=imap.gmail.com
# EMAIL_SMTP_HOST=smtp.gmail.com
# EMAIL_ALLOWED_USERS=your@email.com,alerts@sbicard.com,statements@icicibank.com,no-reply@slice.bank.in
# EMAIL_AUTHSERV_ID=mx.google.com
# EMAIL_POLL_INTERVAL=15
```

Gmail filters: Forward statement emails to the dedicated inbox with label `Hermes/CC-Statements`.

### 2. Processing Script (`~/.hermes/scripts/monthly_cc_analysis.sh`)

```bash
#!/bin/bash
set -euo pipefail

INPUT_DIR="~/.hermes/cache/documents/native-inputs"
WORK_DIR="~/.hermes/scripts/cc_analysis"
OUTPUT_DIR="$WORK_DIR/output"
VAULT_PATH="~/Documents/Obsidian Vault/Hermes/Shopping"

mkdir -p "$WORK_DIR/input" "$OUTPUT_DIR"

# Find PDFs from last 35 days (covers statement cycle)
find "$INPUT_DIR" -name "*.pdf" -mtime -35 -exec cp {} "$WORK_DIR/input/" \;

# Run Python analysis (uses financial-statement-analysis patterns)
python3 "$WORK_DIR/parse_and_analyze.py" \
  --input-dir "$WORK_DIR/input" \
  --output-dir "$OUTPUT_DIR" \
  --vault-path "$VAULT_PATH"

# Deliver via Telegram bot API
if [ -f "$OUTPUT_DIR/CC_Analysis_$(date +%Y%m).pdf" ]; then
  curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendDocument" \
    -F chat_id=1321684328 \
    -F document=@"$OUTPUT_DIR/CC_Analysis_$(date +%Y%m).pdf" \
    -F caption="📊 Monthly CC Analysis $(date +'%B %Y')"
fi
```

### 3. Cron Job Creation

```bash
cronjob_manage create \
  name="Monthly CC Statement Analysis" \
  schedule="every 25th day of month at 09:00" \
  deliver="telegram:1321684328" \
  script="monthly_cc_analysis.sh" \
  no_agent=True
```

> **Note**: Schedule set to 25th to capture statements that generate on 20-21st of each month. The script uses `-mtime -35` to catch all cards regardless of exact statement date.

## Key Integration Points

| Component | Skill | Config Location |
|-----------|-------|-----------------|
| Email receipt | Built-in gateway | `~/.hermes/.env`, `~/.hermes/config.yaml` |
| PDF parsing | financial-statement-analysis | `references/parsers.md` |
| Scheduling | cron-scheduler | `~/.hermes/cron/jobs.json` |
| Delivery | cron-scheduler + Telegram API | Script handles multi-channel |

## Pitfalls

- **Email gateway credentials not in cron session**: Agent-based cron jobs lack connector tokens. Use `no_agent=True` script for delivery; script handles API calls directly.
- **PDF attachment caching**: Gateway caches attachments to `~/.hermes/cache/documents/` — script must find them there, not in email body.
- **Statement period alignment**: Banks have different statement dates. Script uses `-mtime -35` to catch all cards' latest statements regardless of exact date.
- **Duplicate processing**: Track processed statement IDs (SHA256 of PDF) in a state file to avoid re-analyzing same statement.
- **Wrapper script exit codes**: Cron wrapper must `exit $EXIT_CODE` — unconditional success logging hides failures.

## Multi-Channel Delivery Pattern

The script delivers to:
1. **Telegram**: PDF attachment + summary caption
2. **Email**: HTML report attached (via SMTP in script)
3. **Obsidian**: Markdown file to `Hermes/Shopping/` (via `write_file`)

All three from single script run — no agent token dependency.

## State Tracking

Maintain `~/.hermes/scripts/cc_analysis/state.json`:
```json
{
  "last_run": "2026-11-01T09:00:00Z",
  "processed_hashes": ["sha256-of-statement-1.pdf", "sha256-of-statement-2.pdf"],
  "last_statement_dates": {
    "sbi": "2026-11-20",
    "icici": "2026-11-19",
    "slice": "2026-11-19"
  }
}
```
Check hashes before processing; update after successful analysis.

## References

- `financial-statement-analysis` skill: core parsing/analysis logic
- `cron-scheduler` skill: job creation, `no_agent` patterns, delivery targets
- Hermes email docs: `hermes-agent.nousresearch.com/docs/user-guide/messaging/email`
- `email-himalaya` skill: advanced mailbox ops if needed beyond gateway
