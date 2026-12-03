#!/usr/bin/env python3
"""
Main Credit Card Statement Analysis Pipeline

Orchestrates the full pipeline:
1. PDF unlock (if password protected)
2. Text extraction (pdftotext + fallback)
3. Bank detection
4. Transaction parsing (bank-specific parser)
5. Merchant normalization & categorization
6. Deduplication
7. SQLite storage
8. Report generation (HTML, PDF, Markdown, JSON)
9. Multi-channel delivery

Usage:
    python parse_and_analyze.py --input-dir ./input --output-dir ./output --vault-path /path/to/vault
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent))

from scripts.pdf_processing.unlock import unlock_pdf_with_fallback, extract_text_from_pdf, generate_password_candidates
from scripts.parsers.detect_bank import detect_bank, Bank
from scripts.parsers.registry import get_parser, auto_detect_parser, ParsedTransaction
from scripts.categorization.deduplicate import TransactionDeduplicator, Transaction
from scripts.storage.sqlite_store import TransactionStore
from scripts.categorization.category_map import categorize_merchant, load_category_map

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CCAnalysisPipeline:
    """Main pipeline for credit card statement analysis."""
    
    def __init__(
        self,
        input_dir: Path,
        output_dir: Path,
        vault_path: Optional[Path] = None,
        db_path: Optional[Path] = None,
        state_path: Optional[Path] = None
    ):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.vault_path = Path(vault_path) if vault_path else None
        self.db_path = db_path or Path("~/.hermes/scripts/cc_analysis/cc_analysis.db").expanduser()
        self.state_path = state_path or Path("~/.hermes/scripts/cc_analysis/state.json").expanduser()
        
        # Create directories
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.store = TransactionStore(self.db_path)
        self.deduplicator = TransactionDeduplicator(self.state_path)
        self.category_map = load_category_map()
        
        # Password patterns from environment or config
        self.password_config = self._load_password_config()
    
    def _load_password_config(self) -> Dict[str, Any]:
        """Load PDF password configuration."""
        # Could be extended to read from config file
        return {
            "dob": None,           # Set via env var or config
            "pan": None,
            "card_last4": None,
            "custom_patterns": []
        }
    
    def process_pdf(self, pdf_path: Path) -> Optional[Dict[str, Any]]:
        """Process a single PDF statement."""
        logger.info(f"Processing: {pdf_path.name}")
        
        # Compute file hash for deduplication
        import hashlib
        file_hash = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
        
        # Check if already processed
        existing = self.store.get_statement_by_hash(file_hash)
        if existing:
            logger.info(f"Already processed: {pdf_path.name} (statement_id={existing['id']})")
            return {"statement_id": existing["id"], "skipped": True}
        
        # Step 1: Try to unlock if password protected
        unlocked_bytes = None
        password_used = None
        
        # Try without password first
        text = extract_text_from_pdf(pdf_path)
        
        if not text.strip() or "encrypted" in text.lower() or "password" in text.lower():
            logger.info("PDF appears encrypted, attempting unlock...")
            success, unlocked_bytes, password_used = unlock_pdf_with_fallback(
                pdf_path,
                dob=self.password_config.get("dob"),
                pan=self.password_config.get("pan"),
                card_last4=self.password_config.get("card_last4"),
                custom_patterns=self.password_config.get("custom_patterns")
            )
            
            if success and unlocked_bytes:
                # Extract text from unlocked bytes
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                    tmp.write(unlocked_bytes)
                    tmp_path = Path(tmp.name)
                try:
                    text = extract_text_from_pdf(tmp_path)
                finally:
                    tmp_path.unlink()
            else:
                logger.warning(f"Could not unlock {pdf_path.name}")
        
        if not text.strip():
            logger.error(f"No text extracted from {pdf_path.name}")
            return None
        
        # Step 2: Detect bank
        bank, confidence, details = detect_bank(text)
        logger.info(f"Detected bank: {bank.value} (confidence: {confidence:.2f})")
        
        # Step 3: Get appropriate parser
        parser = get_parser(bank.value) if bank != Bank.UNKNOWN else auto_detect_parser(text)
        if not parser:
            logger.warning(f"No parser for {bank.value}, using generic")
            from scripts.parsers.generic_parser import GenericParser
            parser = GenericParser()
        
        # Step 4: Extract metadata
        metadata = parser.extract_metadata(text)
        metadata.bank = bank.value
        
        # Step 5: Parse transactions
        parsed_txns = parser.parse_transactions(text)
        logger.info(f"Parsed {len(parsed_txns)} raw transactions")
        
        # Step 6: Normalize and categorize
        normalized_txns = []
        for ptxn in parsed_txns:
            # Parse date to ISO format
            iso_date = parser.parse_date(ptxn.date)
            if not iso_date:
                logger.warning(f"Could not parse date: {ptxn.date}")
                continue
            
            # Normalize merchant
            merchant = self._normalize_merchant(ptxn.merchant)
            
            # Categorize
            category = categorize_merchant(merchant, self.category_map)
            
            # Use category hint from parser metadata if available
            if not category and "category_hint" in ptxn.metadata:
                category = ptxn.metadata["category_hint"]
            
            # Determine card identifier
            card_id = f"{bank.value}_{metadata.card_last4 or 'XXXX'}"
            
            txn = Transaction(
                date=iso_date,
                merchant=merchant,
                amount=abs(ptxn.amount),
                category=category or "Uncategorized",
                card=card_id,
                type=ptxn.txn_type,
                raw_merchant=ptxn.raw_merchant,
                hash=""  # Will be computed by deduplicator
            )
            normalized_txns.append(txn)
        
        logger.info(f"Normalized {len(normalized_txns)} transactions")
        
        # Step 7: Deduplicate
        new_txns = self.deduplicator.filter_new_transactions(normalized_txns)
        logger.info(f"New transactions after deduplication: {len(new_txns)}")
        
        # Step 8: Store in database
        statement_data = {
            "file_hash": file_hash,
            "file_name": pdf_path.name,
            "file_path": str(pdf_path),
            "bank": bank.value,
            "statement_date": metadata.statement_date,
            "period_start": metadata.period_start,
            "period_end": metadata.period_end,
            "total_due": metadata.total_due,
            "min_due": metadata.min_due,
            "credit_limit": metadata.credit_limit,
            "available_credit": metadata.available_credit,
            "transaction_count": len(new_txns),
            "parser_version": "2.0"
        }
        
        statement_id = self.store.insert_statement(statement_data)
        
        # Add statement_id to transactions and store
        for txn in new_txns:
            txn_dict = txn.to_dict()
            txn_dict["statement_id"] = statement_id
            txn_dict["bank"] = bank.value
            self.store.insert_transaction(txn_dict)
        
        # Update statement with actual count
        self.store.update_statement_txn_count(statement_id, len(new_txns))
        
        # Step 9: Log extraction
        self.store.log_extraction({
            "statement_id": statement_id,
            "stage": "parse",
            "status": "success",
            "message": f"Parsed {len(new_txns)} new transactions",
            "details": {
                "bank": bank.value,
                "confidence": confidence,
                "total_parsed": len(parsed_txns),
                "after_dedup": len(new_txns)
            }
        })
        
        return {
            "statement_id": statement_id,
            "bank": bank.value,
            "transactions": [t.to_dict() for t in new_txns],
            "metadata": {
                "statement_date": metadata.statement_date,
                "period_start": metadata.period_start,
                "period_end": metadata.period_end,
                "total_due": metadata.total_due,
                "min_due": metadata.min_due,
                "credit_limit": metadata.credit_limit,
                "available_credit": metadata.available_credit,
            }
        }
    
    def _normalize_merchant(self, merchant: str) -> str:
        """Normalize merchant name to canonical form."""
        # Convert to uppercase, replace spaces/special chars with underscore
        normalized = merchant.upper()
        normalized = re.sub(r'[^\w\s]', ' ', normalized)  # Remove punctuation
        normalized = re.sub(r'\s+', '_', normalized.strip())  # Spaces to underscore
        normalized = re.sub(r'_+', '_', normalized)  # Collapse multiple underscores
        return normalized.strip('_')
    
    def run_analysis(self) -> Dict[str, Any]:
        """Run full analysis on all PDFs in input directory."""
        pdf_files = list(self.input_dir.rglob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files")
        
        results = {
            "run_date": datetime.now().isoformat(),
            "input_dir": str(self.input_dir),
            "output_dir": str(self.output_dir),
            "processed_files": [],
            "skipped_files": [],
            "errors": [],
            "summary": {}
        }
        
        all_transactions = []
        all_statements = []
        
        for pdf_path in pdf_files:
            try:
                result = self.process_pdf(pdf_path)
                if result:
                    if result.get("skipped"):
                        results["skipped_files"].append(pdf_path.name)
                    else:
                        results["processed_files"].append(pdf_path.name)
                        all_statements.append(result)
                        if "transactions" in result:
                            all_transactions.extend(result["transactions"])
            except Exception as e:
                logger.error(f"Error processing {pdf_path.name}: {e}")
                results["errors"].append({"file": pdf_path.name, "error": str(e)})
        
        # Generate summary analytics
        if all_transactions:
            results["summary"] = self._generate_summary(all_transactions, all_statements)
        
        # Generate reports
        self._generate_reports(all_transactions, all_statements, results)
        
        return results
    
    def _generate_summary(
        self,
        transactions: List[Dict],
        statements: List[Dict]
    ) -> Dict[str, Any]:
        """Generate portfolio summary analytics."""
        from collections import defaultdict
        
        total_spend = sum(t["amount"] for t in transactions if t["type"] == "debit")
        total_credits = sum(t["amount"] for t in transactions if t["type"] == "credit")
        total_txns = len(transactions)
        
        # By category
        by_category = defaultdict(lambda: {"total": 0.0, "count": 0})
        for t in transactions:
            if t["type"] == "debit":
                by_category[t["category"]]["total"] += t["amount"]
                by_category[t["category"]]["count"] += 1
        
        # By card
        by_card = defaultdict(lambda: {"total": 0.0, "count": 0, "txns": []})
        for t in transactions:
            if t["type"] == "debit":
                by_card[t["card"]]["total"] += t["amount"]
                by_card[t["card"]]["count"] += 1
                by_card[t["card"]]["txns"].append(t)
        
        # By merchant
        by_merchant = defaultdict(lambda: {"total": 0.0, "count": 0})
        for t in transactions:
            if t["type"] == "debit":
                by_merchant[t["merchant"]]["total"] += t["amount"]
                by_merchant[t["merchant"]]["count"] += 1
        
        # Top merchants
        top_merchants = sorted(
            [(m, v["total"], v["count"]) for m, v in by_merchant.items()],
            key=lambda x: x[1], reverse=True
        )[:15]
        
        # Monthly trend
        monthly = defaultdict(lambda: {"total": 0.0, "count": 0})
        for t in transactions:
            if t["type"] == "debit":
                month = t["date"][:7]  # YYYY-MM
                monthly[month]["total"] += t["amount"]
                monthly[month]["count"] += 1
        
        return {
            "total_spend": total_spend,
            "total_credits": total_credits,
            "net_spend": total_spend - total_credits,
            "total_transactions": total_txns,
            "avg_transaction": total_spend / max(1, sum(1 for t in transactions if t["type"] == "debit")),
            "by_category": dict(by_category),
            "by_card": {k: {"total": v["total"], "count": v["count"]} for k, v in by_card.items()},
            "top_merchants": [
                {"merchant": m, "total": t, "count": c} for m, t, c in top_merchants
            ],
            "monthly_trend": [
                {"month": m, "total": v["total"], "count": v["count"]} 
                for m, v in sorted(monthly.items())
            ],
            "statements_processed": len(statements)
        }
    
    def _generate_reports(
        self,
        transactions: List[Dict],
        statements: List[Dict],
        results: Dict
    ):
        """Generate all report formats."""
        timestamp = datetime.now().strftime("%Y%m")
        
        # JSON output
        json_path = self.output_dir / f"CC_Analysis_{timestamp}.json"
        with open(json_path, 'w') as f:
            json.dump({
                "summary": results["summary"],
                "transactions": transactions,
                "statements": statements,
                "run_info": {
                    "date": results["run_date"],
                    "processed_files": results["processed_files"],
                    "skipped_files": results["skipped_files"],
                    "errors": results["errors"]
                }
            }, f, indent=2, default=str)
        logger.info(f"JSON report: {json_path}")
        
        # Markdown for Obsidian
        if self.vault_path:
            md_path = self.vault_path / f"CC_Expense_Analysis_{timestamp}.md"
            self._generate_markdown_report(md_path, transactions, statements, results)
            logger.info(f"Markdown report: {md_path}")
        
        # HTML with charts
        html_path = self.output_dir / f"CC_Analysis_{timestamp}.html"
        self._generate_html_report(html_path, transactions, statements, results)
        logger.info(f"HTML report: {html_path}")
        
        # PDF via Playwright (if available)
        try:
            self._generate_pdf_report(html_path, self.output_dir / f"CC_Analysis_{timestamp}.pdf")
        except Exception as e:
            logger.warning(f"PDF generation failed: {e}")
    
    def _generate_markdown_report(
        self,
        path: Path,
        transactions: List[Dict],
        statements: List[Dict],
        results: Dict
    ):
        """Generate Obsidian-compatible Markdown report."""
        summary = results["summary"]
        
        lines = [
            f"# Credit Card Expense Analysis",
            f"",
            f"**Period:** {summary.get('monthly_trend', [{}])[0].get('month', 'N/A') if summary.get('monthly_trend') else 'N/A'} - {summary.get('monthly_trend', [{}])[-1].get('month', 'N/A') if summary.get('monthly_trend') else 'N/A'}",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"**Statements Processed:** {summary.get('statements_processed', 0)}",
            f"",
            f"---",
            f"",
            f"## Portfolio Summary",
            f"",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total Spend | ₹{summary.get('total_spend', 0):,.2f} |",
            f"| Total Credits | ₹{summary.get('total_credits', 0):,.2f} |",
            f"| Net Spend | ₹{summary.get('net_spend', 0):,.2f} |",
            f"| Total Transactions | {summary.get('total_transactions', 0)} |",
            f"| Avg Transaction | ₹{summary.get('avg_transaction', 0):,.2f} |",
            f"",
            f"## Spending by Category",
            f"",
            f"| Category | Amount | % | Transactions | Avg/Txn |",
            f"|----------|--------|---|--------------|---------|",
        ]
        
        total_spend = summary.get('total_spend', 1)
        for cat, data in sorted(summary.get('by_category', {}).items(), key=lambda x: -x[1]['total']):
            pct = (data['total'] / total_spend * 100) if total_spend > 0 else 0
            avg = data['total'] / max(1, data['count'])
            lines.append(f"| {cat} | ₹{data['total']:,.2f} | {pct:.1f}% | {data['count']} | ₹{avg:,.2f} |")
        
        lines.extend([
            f"",
            f"## Spending by Card",
            f"",
            f"| Card | Amount | % | Transactions |",
            f"|------|--------|---|--------------|",
        ])
        
        for card, data in sorted(summary.get('by_card', {}).items(), key=lambda x: -x[1]['total']):
            pct = (data['total'] / total_spend * 100) if total_spend > 0 else 0
            lines.append(f"| {card} | ₹{data['total']:,.2f} | {pct:.1f}% | {data['count']} |")
        
        lines.extend([
            f"",
            f"## Top 15 Merchants",
            f"",
            f"| Rank | Merchant | Amount | % | Transactions |",
            f"|------|----------|--------|---|--------------|",
        ])
        
        for i, m in enumerate(summary.get('top_merchants', []), 1):
            pct = (m['total'] / total_spend * 100) if total_spend > 0 else 0
            lines.append(f"| {i} | {m['merchant']} | ₹{m['total']:,.2f} | {pct:.1f}% | {m['count']} |")
        
        lines.extend([
            f"",
            f"## Monthly Trend",
            f"",
            f"| Month | Spend | Transactions |",
            f"|-------|-------|--------------|",
        ])
        
        for m in summary.get('monthly_trend', []):
            lines.append(f"| {m['month']} | ₹{m['total']:,.2f} | {m['count']} |")
        
        lines.extend([
            f"",
            f"## Statements Processed",
            f"",
        ])
        
        for stmt in statements:
            lines.append(f"- {stmt.get('file_name', 'Unknown')} ({stmt.get('bank', 'Unknown')}) - {stmt.get('metadata', {}).get('statement_date', 'N/A')}")
        
        if results.get('errors'):
            lines.extend([
                f"",
                f"## Errors",
                f"",
            ])
            for err in results['errors']:
                lines.append(f"- **{err['file']}**: {err['error']}")
        
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines))
    
    def _generate_html_report(
        self,
        path: Path,
        transactions: List[Dict],
        statements: List[Dict],
        results: Dict
    ):
        """Generate interactive HTML report with Chart.js."""
        summary = results["summary"]
        
        # Prepare chart data
        cat_labels = list(summary.get('by_category', {}).keys())
        cat_data = [summary['by_category'][c]['total'] for c in cat_labels]
        
        card_labels = list(summary.get('by_card', {}).keys())
        card_data = [summary['by_card'][c]['total'] for c in card_labels]
        
        merchant_labels = [m['merchant'] for m in summary.get('top_merchants', [])]
        merchant_data = [m['total'] for m in summary.get('top_merchants', [])]
        
        month_labels = [m['month'] for m in summary.get('monthly_trend', [])]
        month_data = [m['total'] for m in summary.get('monthly_trend', [])]
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Credit Card Expense Analysis - {datetime.now().strftime('%B %Y')}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               line-height: 1.6; color: #1a1a2e; background: #f8f9fa; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        header {{ background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); color: white; 
                  padding: 40px 20px; border-radius: 16px; margin-bottom: 30px; text-align: center; }}
        header h1 {{ font-size: 2.5rem; margin-bottom: 10px; }}
        header p {{ opacity: 0.9; font-size: 1.1rem; }}
        .card-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .summary-card {{ background: white; border-radius: 12px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border-left: 4px solid #3b82f6; }}
        .summary-card h3 {{ font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em; color: #64748b; margin-bottom: 8px; }}
        .summary-card .value {{ font-size: 2rem; font-weight: 700; color: #1a1a2e; }}
        .section {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .section h2 {{ font-size: 1.25rem; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 2px solid #e2e8f0; display: flex; align-items: center; gap: 10px; }}
        .section h2::before {{ content: ""; width: 4px; height: 24px; background: #3b82f6; border-radius: 2px; }}
        .chart-container {{ position: relative; height: 300px; margin: 20px 0; }}
        .chart-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
        th, td {{ padding: 12px 16px; text-align: left; border-bottom: 1px solid #e2e8f0; }}
        th {{ background: #f8fafc; font-weight: 600; color: #334155; font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.03em; }}
        tr:hover td {{ background: #f8fafc; }}
        footer {{ text-align: center; padding: 40px 20px; color: #64748b; font-size: 0.875rem; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Credit Card Expense Analysis</h1>
            <p>Period: {month_labels[0] if month_labels else 'N/A'} – {month_labels[-1] if month_labels else 'N/A'} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </header>

        <div class="card-grid">
            <div class="summary-card">
                <h3>Total Spend</h3>
                <div class="value">₹{summary.get('total_spend', 0):,.2f}</div>
            </div>
            <div class="summary-card">
                <h3>Total Credits</h3>
                <div class="value">₹{summary.get('total_credits', 0):,.2f}</div>
            </div>
            <div class="summary-card">
                <h3>Net Spend</h3>
                <div class="value">₹{summary.get('net_spend', 0):,.2f}</div>
            </div>
            <div class="summary-card">
                <h3>Transactions</h3>
                <div class="value">{summary.get('total_transactions', 0)}</div>
                <div class="sub">Avg: ₹{summary.get('avg_transaction', 0):,.2f}</div>
            </div>
        </div>

        <section>
            <h2>Spending by Category</h2>
            <div class="chart-row">
                <div class="chart-container">
                    <canvas id="categoryPieChart"></canvas>
                </div>
                <div class="chart-container">
                    <canvas id="categoryBarChart"></canvas>
                </div>
            </div>
        </section>

        <section>
            <h2>Spending by Card</h2>
            <div class="chart-container">
                <canvas id="cardChart"></canvas>
            </div>
        </section>

        <section>
            <h2>Top 15 Merchants</h2>
            <div class="chart-container">
                <canvas id="merchantChart"></canvas>
            </div>
        </section>

        <section>
            <h2>Monthly Trend</h2>
            <div class="chart-container">
                <canvas id="monthlyChart"></canvas>
            </div>
        </section>

        <section>
            <h2>Top 15 Merchants Table</h2>
            <table>
                <thead><tr><th>Rank</th><th>Merchant</th><th>Amount</th><th>% of Total</th><th>Transactions</th></tr></thead>
                <tbody>
"""
        
        total_spend = summary.get('total_spend', 1)
        for i, m in enumerate(summary.get('top_merchants', []), 1):
            pct = (m['total'] / total_spend * 100) if total_spend > 0 else 0
            html += f"                    <tr><td>{i}</td><td>{m['merchant']}</td><td>₹{m['total']:,.2f}</td><td>{pct:.1f}%</td><td>{m['count']}</td></tr>\n"
        
        html += f"""                </tbody>
            </table>
        </section>

        <section>
            <h2>Monthly Trend</h2>
            <table>
                <thead><tr><th>Month</th><th>Spend</th><th>Transactions</th></tr></thead>
                <tbody>
"""
        
        for m in summary.get('monthly_trend', []):
            html += f"                    <tr><td>{m['month']}</td><td>₹{m['total']:,.2f}</td><td>{m['count']}</td></tr>\n"
        
        html += f"""                </tbody>
            </table>
        </section>

        <footer>
            <p>Report generated from PDF statements • Analysis date: {datetime.now().strftime('%Y-%m-%d')}</p>
        </footer>
    </div>

    <script>
        const colors = ['#3b82f6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#0ea5e9', '#6366f1', '#14b8a6'];
        
        // Category Pie Chart
        new Chart(document.getElementById('categoryPieChart'), {{
            type: 'pie',
            data: {{
                labels: {cat_labels},
                datasets: [{{
                    data: {cat_data},
                    backgroundColor: colors,
                    borderWidth: 0
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ position: 'right', labels: {{ padding: 12, font: {{ size: 11 }}, boxWidth: 12 }} }}
                }}
            }}
        }});
        
        // Category Bar Chart
        new Chart(document.getElementById('categoryBarChart'), {{
            type: 'bar',
            data: {{
                labels: {cat_labels},
                datasets: [{{
                    label: 'Amount (₹)',
                    data: {cat_data},
                    backgroundColor: '#3b82f6',
                    borderRadius: 6
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {{ legend: {{ display: false }} }}
            }}
        }});
        
        // Card Chart
        new Chart(document.getElementById('cardChart'), {{
            type: 'doughnut',
            data: {{
                labels: {card_labels},
                datasets: [{{
                    data: {card_data},
                    backgroundColor: colors,
                    borderWidth: 0,
                    cutout: '65%'
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ position: 'bottom', labels: {{ padding: 16, font: {{ size: 12 }} }} }}
                }}
            }}
        }});
        
        // Merchant Chart
        new Chart(document.getElementById('merchantChart'), {{
            type: 'bar',
            data: {{
                labels: {merchant_labels},
                datasets: [{{
                    label: 'Amount (₹)',
                    data: {merchant_data},
                    backgroundColor: '#3b82f6',
                    borderRadius: 6
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {{ legend: {{ display: false }} }}
            }}
        }});
        
        // Monthly Trend Chart
        new Chart(document.getElementById('monthlyChart'), {{
            type: 'line',
            data: {{
                labels: {month_labels},
                datasets: [{{
                    label: 'Monthly Spend (₹)',
                    data: {month_data},
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    fill: true,
                    tension: 0.3
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    y: {{ beginAtZero: true, title: {{ display: true, text: 'Amount (₹)' }} }}
                }}
            }}
        }});
    </script>
</body>
</html>"""
        
        path.write_text(html)
    
    def _generate_pdf_report(self, html_path: Path, pdf_path: Path):
        """Generate PDF from HTML using Playwright."""
        import asyncio
        from playwright.async_api import async_playwright
        
        async def _generate():
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                await page.goto(f"file://{html_path.absolute()}", wait_until='networkidle')
                await page.wait_for_timeout(2000)  # Wait for charts to render
                await page.pdf(
                    path=str(pdf_path),
                    format='A4',
                    print_background=True,
                    margin={'top': '20mm', 'bottom': '20mm', 'left': '15mm', 'right': '15mm'}
                )
                await browser.close()
        
        asyncio.run(_generate())


def main():
    parser = argparse.ArgumentParser(description="Credit Card Statement Analysis Pipeline")
    parser.add_argument("--input-dir", required=True, help="Directory containing PDF statements")
    parser.add_argument("--output-dir", required=True, help="Directory for output reports")
    parser.add_argument("--vault-path", help="Obsidian vault path for Markdown output")
    parser.add_argument("--db-path", help="SQLite database path")
    parser.add_argument("--state-path", help="Deduplication state file path")
    parser.add_argument("--dob", help="Date of birth for PDF unlock (YYYY-MM-DD)")
    parser.add_argument("--pan", help="PAN for PDF unlock")
    parser.add_argument("--card-last4", help="Card last 4 digits for PDF unlock")
    
    args = parser.parse_args()
    
    # Update password config from args
    if args.dob or args.pan or args.card_last4:
        import os
        os.environ['CC_DOB'] = args.dob or ''
        os.environ['CC_PAN'] = args.pan or ''
        os.environ['CC_CARD_LAST4'] = args.card_last4 or ''
    
    pipeline = CCAnalysisPipeline(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        vault_path=args.vault_path,
        db_path=args.db_path,
        state_path=args.state_path
    )
    
    results = pipeline.run_analysis()
    
    # Print summary
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
    print(f"Processed files: {len(results['processed_files'])}")
    print(f"Skipped files: {len(results['skipped_files'])}")
    print(f"Errors: {len(results['errors'])}")
    
    if results['summary']:
        s = results['summary']
        print(f"\nTotal Spend: ₹{s.get('total_spend', 0):,.2f}")
        print(f"Total Credits: ₹{s.get('total_credits', 0):,.2f}")
        print(f"Net Spend: ₹{s.get('net_spend', 0):,.2f}")
        print(f"Transactions: {s.get('total_transactions', 0)}")
        print(f"Statements: {s.get('statements_processed', 0)}")
    
    print(f"\nReports generated in: {args.output_dir}")
    if args.vault_path:
        print(f"Markdown saved to: {args.vault_path}")


if __name__ == "__main__":
    import re
    main()