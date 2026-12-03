---
name: financial-statement-analysis
category: productivity
description: Analyze credit card PDFs into spending reports with charts.
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [finance, credit-card, pdf, analysis, reporting, automation, sqlite]
    related_skills: [pdf, xlsx, document-to-action-items, cron-scheduler, email-himalaya]
---

# Financial Statement Analysis Skill v2.0

## When to Use
- User provides credit card or bank statement PDFs and wants a spending analysis report
- Recurring monthly/quarterly expense review across multiple cards
- Need multi-format output (PDF for sharing, HTML for interactive charts, Markdown for Obsidian, JSON for programmatic reuse)
- **Automated monthly pipeline** via cron-scheduler with email gateway integration

Covers the full pipeline: PDF unlock → text extraction → bank detection → transaction parsing → categorization → deduplication → SQLite storage → multi-format report generation → multi-channel delivery → Obsidian vault storage.

## Supported Statement Formats
- **SBI Card** (PDF tax invoice format with transaction table)
- **ICICI Amazon Pay Card** (PDF with spends overview table)
- **Slice Card** (PDF with UPI transaction list)
- **HDFC Bank** (stub parser — extendable)
- **Axis Bank** (stub parser — extendable)
- **Kotak Mahindra** (stub parser — extendable)
- **Yes Bank** (stub parser — extendable)
- **CSB Bank** (stub parser — extendable)
- **Federal Bank** (stub parser — extendable)
- **IDFC First Bank** (stub parser — extendable)
- **Generic fallback** (heuristic extraction for unknown formats)
- **Extensible**: add new parsers to `scripts/parsers/` following the registry pattern

## Architecture Overview

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Email Gateway  │────▶│  PDF Processing  │────▶│  Cron Scheduler │
│  (IMAP/SMTP)    │     │  (Pipeline)      │     │  (monthly)      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  SQLite Storage     │
                    │  (transactions,     │
                    │   statements,       │
                    │   user_cards,       │
                    │   card_benefits)    │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Report Generation  │
                    │  (PDF, HTML, MD,    │
                    │   JSON)             │
                    └─────────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │  Multi-Channel      │
                    │  Delivery           │
                    │  (Telegram, Email,  │
                    │   Obsidian)         │
                    └─────────────────────┘
```

## Procedure

### 1. Extract Text from PDFs (with unlock support)
```bash
# Auto-unlock password-protected PDFs (DOB, PAN, card last4 patterns)
pdftotext "input.pdf" -
```
- **NEW**: `scripts/pdf_processing/unlock.py` — tries DOB (DDMMYYYY), PAN, card last4, custom patterns via `pikepdf`
- Uses `pdftotext` (poppler-utils) via terminal — fast, no OCR needed for digital PDFs
- Falls back to `pdfplumber` table extraction, then OCR, then local LLM (future)
- Save full text output to temp file for parsing

### 2. Auto-Detect Bank & Parse Transactions
- **NEW**: `scripts/parsers/detect_bank.py` — keyword + regex based detection with confidence scoring
- **NEW**: `scripts/parsers/registry.py` — pluggable parser architecture with `@register_parser` decorator
- Each bank parser in `scripts/parsers/{bank}_parser.py` implements `BaseParser` interface
- Normalize fields: `date`, `merchant`, `category`, `amount`, `type` (debit/credit), `card`, `bank`
- Handle credits (payments, refunds) as negative amounts

### 3. Categorize Spend
- **NEW**: `scripts/categorization/category_map.py` — loads YAML mapping, supports fuzzy matching
- Default categories: Shopping, Food Delivery, Groceries, Wallet Load, Entertainment, Travel, Food/Dining, Subscriptions, Services, Personal Transfer, Transport
- **NEW**: Auto-learn new merchants via `add_merchant_mapping()` 
- Flag wallet loads and high-frequency merchants for insights

### 4. Deduplication & SQLite Storage
- **NEW**: `scripts/categorization/deduplicate.py` — SHA256 hash of (date|merchant|amount|card|type) with persistent state file
- **NEW**: `scripts/storage/sqlite_store.py` — full relational schema:
  - `transactions` — indexed by hash, date, card, bank
  - `statements` — metadata, file_hash for idempotency
  - `user_cards` — card registry with nickname, type, network
  - `card_benefits` — reward rates per category per card (for optimization)
  - `pipeline_state` — key-value state
  - `extraction_log` — debugging audit trail

### 5. Compute Portfolio Metrics
- Per-card: total due, min due, credit limit, available credit, utilization %, transaction count
- Aggregate: total due, total limit, total available, overall utilization
- Category totals, percentages, transaction counts, avg/txn
- Top merchants by spend
- Large transactions (>₹500 threshold)
- **NEW**: Monthly trend, card optimization data

### 6. Generate Insights
- **Positive**: Low utilization (<30%), no interest/fees, rewards earning
- **Optimization**: Wallet loads (lose cashback), high-frequency food delivery, high-utilization cards, subscription audit
- **Upcoming fee changes**: Extract from statement "Important Messages" sections
- **NEW**: Card optimization — per-transaction best-card advisor, N-card portfolio optimizer (uses `card_benefits` table)
- **Actionable recommendations**: Numbered, specific, with estimated savings

### 7. Produce Outputs
| Format | Tool | Use Case |
|--------|------|----------|
| **Interactive HTML** | Chart.js via `execute_code` | Browser viewing, drilling into charts |
| **PDF** | Playwright (`chromium` headless) | Sharing, printing, archival |
| **Markdown** | `execute_code` + `write_file` | Obsidian vault, searchable notes |
| **JSON** | `execute_code` | Programmatic reuse, further analysis |

- Save Markdown to Obsidian vault: `~/Documents/Obsidian Vault/Hermes/Shopping/CC_Expense_Analysis_<YYYYMM>.md`
- Save PDF/HTML/JSON to `~/.hermes/scripts/cc_analysis/output/`
- Include Table of Contents for reports >5 sections

### 8. Automated Monthly Pipeline (Cron)
- **NEW**: `~/.hermes/scripts/monthly_cc_analysis.sh` — cron wrapper script
- **NEW**: `scripts/parse_and_analyze.py` — main pipeline orchestrator CLI
- **Trigger**: `cronjob_manage create name="Monthly CC Analysis" schedule="every 25th day of month at 09:00" script="monthly_cc_analysis.sh" no_agent=True`
- **Delivery**: Telegram (PDF + summary), Email (HTML attachment), Obsidian (Markdown)
- **State tracking**: `state.json` with processed file hashes, last statement dates

### 9. Daily Due Date Reminders (Complementary)
- **NEW**: `~/.hermes/scripts/daily_cc_reminders.sh` — cron wrapper for daily checks
- **NEW**: `scripts/cc_due_reminders.py` — checks due dates, sends Telegram reminders at 7/3/1/0 days before
- **Trigger**: `cronjob_manage create name="Daily CC Due Reminders" schedule="every day at 09:00" script="daily_cc_reminders.sh" no_agent=True`
- **Paid tracking**: `reminder_state.json` with `paid_dates` per card/month to suppress reminders after payment
- **Reminder intervals**: 7 days, 3 days, 1 day, due date (0), overdue (next day)

## Tooling
- **PDF extraction**: `terminal` + `pdftotext` (poppler-utils) + `pikepdf` (unlock)
- **Parsing/analysis**: `execute_code` (Python) — `scripts/parse_and_analyze.py`
- **Charts**: Chart.js embedded in HTML output
- **PDF generation**: Playwright via `execute_code` (async)
- **Obsidian write**: `write_file` to vault path
- **SQLite**: `sqlite3` stdlib via `scripts/storage/sqlite_store.py`
- **Cron**: `cron-scheduler` skill with `no_agent=True` wrapper

## Project Structure
```
financial-statement-analysis/
├── SKILL.md
├── references/
│   ├── parsers.md           # Regex patterns per bank
│   ├── category-map.md      # Legacy reference (YAML preferred)
│   ├── fee-changes.md       # Upcoming fee changes
│   └── email-automation-workflow.md  # Architecture doc
├── data/
│   └── cards/
│       ├── sbi_cashback.yaml + _benefits.yaml
│       ├── icici_amazon_pay_prime.yaml + _benefits.yaml
│       ├── slice_super.yaml + _benefits.yaml
│       └── ... (8 cards total)
├── scripts/
│   ├── parse_and_analyze.py          # Main pipeline CLI
│   ├── cc_due_reminders.py           # Daily due date checker
│   ├── pdf_processing/
│   │   └── unlock.py                 # PDF password unlock
│   ├── parsers/
│   │   ├── registry.py               # Parser registry + base class
│   │   ├── detect_bank.py            # Bank auto-detection
│   │   ├── sbi_parser.py             # SBI Card parser
│   │   ├── icici_parser.py           # ICICI Amazon Pay parser
│       │   ├── slice_parser.py           # Slice Card parser
│   │   ├── generic_parser.py         # Fallback heuristic parser
│   │   └── *_parser.py               # Stubs for HDFC, Axis, Kotak, etc.
│   ├── categorization/
│   │   ├── category_map.py           # Merchant → category (YAML + fuzzy)
│   │   └── deduplicate.py            # Hash-based deduplication
│   ├── storage/
│   │   └── sqlite_store.py           # SQLite relational storage
│   └── optimization/
│       └── (future: card_advisor.py)
├── templates/
│   └── (future: report-template.html)
└── cron/
    ├── monthly_cc_analysis.sh        # Monthly analysis wrapper
    └── daily_cc_reminders.sh         # Daily reminders wrapper
```

## Pitfalls
- **Don't assume PDF structure is stable** — banks change statement layouts; always verify parser output against raw text before trusting
- **Wallet loads ≠ purchases** — Amazon Pay / wallet loads don't earn same cashback; flag separately in insights
- **Utilization per card matters** — Slice at 8.4% on ₹25k limit is riskier than ICICI at 3.5% on ₹1.5L; report per-card utilization
- **Statement periods differ** — Align by calendar month, not statement date; note period in report
- **Credits are negative amounts** — Payments/refunds must subtract from spend totals; don't double-count
- **Merchant names are noisy** — Normalize (e.g., `SWIGGY_FOOD`, `AMAZON_ECOMMERCE`) before categorization; maintain mapping file
- **Obsidian math rendering** — Use LaTeX delimiters `$...$` / `$$...$$`, never backticks for math symbols
- **Playwright async** — Must run in async context; use `asyncio.run()` wrapper in `execute_code`
- **Cron wrapper exit codes** — Must `exit $EXIT_CODE` in bash wrapper; unconditional success logging hides failures
- **Agent-based cron lacks connector tokens** — Use `no_agent=True` script for delivery; script handles API calls directly
- **Email gateway credentials not in cron session** — Agent-based cron jobs lack connector tokens
- **PDF unlock graceful degradation** — Guard `pikepdf` import with try/except; raise clear `RuntimeError` if unlock attempted without it installed
- **Parser relative imports** — Parsers in `scripts/parsers/` are a package; use `from .registry import` not `from scripts.parsers.registry import`
- **State file persistence** — Deduplication state (`state.json`) must survive across runs; write atomically, load on init
- **PDF unlock fallback order** — Try `pdftotext` without password first; only invoke `pikepdf` if text extraction fails or shows encryption
- **Merchant normalization before categorization** — Apply uppercase + underscore collapse + punctuation stripping before `category_map.py` lookup
- **Amount sign convention** — Store absolute values in DB; `txn_type` ('debit'/'credit') tracks direction; credits subtract from totals
- **SQLite connection pooling** — Use context manager with `row_factory=sqlite3.Row`; enable foreign keys; commit explicitly
- **Playwright headless PDF** — Wait for Chart.js render (`page.wait_for_timeout(2000)`) before `page.pdf()`; print_background=True for charts
- **Cron env vars for unlock** — Pass `CC_DOB`, `CC_PAN`, `CC_CARD_LAST4` via wrapper script or `~/.hermes/.env`; cron session has no interactive input

## Quick Start (Manual)
```bash
# One-time analysis
python3 ~/.hermes/skills/productivity/financial-statement-analysis/scripts/parse_and_analyze.py \
  --input-dir ~/pdfs/statements \
  --output-dir ~/reports \
  --vault-path "~/Documents/Obsidian Vault/Hermes/Shopping"
```

## Automation Setup
```bash
# 1. Configure email gateway for statements
hermes gateway setup
# Select Email, enter Gmail app password, allowed senders

# 2. Set up cron job (run once) — statements arrive 20-21st, so run on 25th
cronjob_manage create \
  name="Monthly CC Statement Analysis" \
  schedule="every 25th day of month at 09:00" \
  deliver="telegram:1321684328" \
  script="monthly_cc_analysis.sh" \
  no_agent=True

# 3. Set environment variables for PDF unlock (optional)
# Add to ~/.hermes/.env or cron wrapper:
# CC_DOB=1995-03-15
# CC_PAN=ABCDE1234F
# CC_CARD_LAST4=1234

# 4. Set Telegram bot token for delivery
# TELEGRAM_BOT_TOKEN=xxx in environment
```

## References
- `references/parsers.md` — Regex patterns and parsing logic per bank format
- `references/category-map.md` — Legacy reference (YAML in `data/cards/` preferred)
- `references/fee-changes.md` — Known upcoming fee changes per card
- `references/email-automation-workflow.md` — Full architecture documentation
- `scripts/parse_and_analyze.py` — Reusable parsing script (CLI for automation)
- `scripts/parsers/registry.py` — Parser registry with `@register_parser` decorator
- `data/cards/*.yaml` — Card definitions + benefits for optimization