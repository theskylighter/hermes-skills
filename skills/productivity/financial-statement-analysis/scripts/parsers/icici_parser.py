"""
ICICI Amazon Pay Card Statement Parser

Parses ICICI Bank Amazon Pay Credit Card PDF statements.
"""

import re
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser


@register_parser
class ICICIParser(BaseParser):
    bank_name = "icici"
    identification_keywords = [
        "ICICI Bank", "Amazon Pay ICICI",
        "iMobile Pay", "Amazon Pay balance"
    ]
    
    transaction_patterns = [
        # Main transaction row: SerNo | Date | TxnRef | Merchant | Category% | Intl# | Amount | RewardPoints
        r"(\d+)\s+(\d{2}/\d{2}/\d{4})\s+(\d+)\s+(.+?)\s+(\d+%)\s+(\d+)\s+([\d,]+\.?\d*)\s+(\d+)",
        # Payment received
        r"(\d+)\s+(\d{2}/\d{2}/\d{4})\s+(\d+)\s+(BBPS Payment received)\s+(\d+%)\s+(\d+)\s+([\d,]+\.?\d*)\s+CR",
        # International transaction marker
        r"International Spends",
    ]
    
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []
        
        lines = text.split('\n')
        in_spends_section = False
        
        for line in lines:
            line = line.strip()
            
            # Detect spends overview section
            if "SPENDS OVERVIEW" in line or "Transaction Details" in line:
                in_spends_section = True
                continue
            
            # End of spends section
            if in_spends_section and (
                "EARNINGS" in line or
                "REWARDS" in line or
                "IMPORTANT MESSAGES" in line
            ):
                break
            
            if not in_spends_section:
                continue
            
            # Skip header lines
            if any(skip in line for skip in ["SerNo", "Date", "TxnRef", "Merchant", "Category%", "Intl#", "Amount", "RewardPoints", "---"]):
                continue
            if not line or len(line) < 10:
                continue
            
            # Try main transaction pattern
            for pattern in self.transaction_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    groups = match.groups()
                    
                    if len(groups) == 8:
                        # Regular transaction
                        ser_no, date_str, txn_ref, merchant, cat_pct, intl, amount_str, rewards = groups
                        amount = self.normalize_amount(amount_str)
                        txn_type = "credit" if "CR" in line or "Payment received" in merchant else "debit"
                        
                        # Clean merchant
                        merchant = merchant.strip()
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant=merchant,
                            amount=amount,
                            txn_type=txn_type,
                            raw_line=line,
                            metadata={
                                "ser_no": ser_no,
                                "txn_ref": txn_ref,
                                "category_pct": cat_pct,
                                "intl": intl,
                                "rewards": rewards
                            }
                        ))
                        break
                    
                    elif len(groups) == 7 and "BBPS Payment received" in groups[3]:
                        # Payment received
                        ser_no, date_str, txn_ref, merchant, cat_pct, intl, amount_str = groups
                        amount = self.normalize_amount(amount_str)
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant="BBPS Payment received",
                            amount=amount,
                            txn_type="credit",
                            raw_line=line,
                            metadata={
                                "ser_no": ser_no,
                                "txn_ref": txn_ref,
                                "cd": "CR"
                            }
                        ))
                        break
        
        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        metadata = StatementMetadata(bank="icici")
        
        # Extract card last 4 from statement number
        stmt_match = re.search(r"(\d{8}_\d{4})", text)
        if stmt_match:
            parts = stmt_match.group(1).split('_')
            if len(parts) == 2:
                metadata.card_last4 = parts[1]
        
        # Extract statement date
        stmt_date_match = re.search(r"STATEMENT DATE\s+([A-Za-z]+ \d{1,2}, \d{4})", text)
        if stmt_date_match:
            metadata.statement_date = self.parse_date(stmt_date_match.group(1))
        
        # Extract payment due date
        due_date_match = re.search(r"PAYMENT DUE DATE\s+([A-Za-z]+ \d{1,2}, \d{4})", text)
        if due_date_match:
            metadata.period_end = self.parse_date(due_date_match.group(1))
        
        # Extract credit limit
        limit_match = re.search(r"Credit Limit \(Including cash\)\s+[\d,]+\.?\d*\s+([\d,]+\.?\d*)", text)
        if not limit_match:
            limit_match = re.search(r"Credit Limit \(Including cash\)\s+`([\d,]+\.?\d*)", text)
        if limit_match:
            metadata.credit_limit = float(limit_match.group(1).replace(',', ''))
        
        # Extract available credit
        avail_match = re.search(r"Available Credit \(Including cash\)\s+[\d,]+\.?\d*\s+([\d,]+\.?\d*)", text)
        if not avail_match:
            avail_match = re.search(r"Available Credit \(Including cash\)\s+`([\d,]+\.?\d*)", text)
        if avail_match:
            metadata.available_credit = float(avail_match.group(1).replace(',', ''))
        
        # Extract total amount due
        due_match = re.search(r"Total Amount due\s*[=\+]\s*`([\d,]+\.?\d*)", text)
        if not due_match:
            due_match = re.search(r"Total Amount due\s+([\d,]+\.?\d*)", text)
        if due_match:
            metadata.total_due = float(due_match.group(1).replace(',', ''))
        
        # Extract minimum amount due
        min_due_match = re.search(r"Minimum Amount due\s+[\d,]+\.?\d*\s+([\d,]+\.?\d*)", text)
        if min_due_match:
            metadata.min_due = float(min_due_match.group(1).replace(',', ''))
        
        # Extract cash limit
        cash_match = re.search(r"Cash Limit\s+[\d,]+\.?\d*\s+([\d,]+\.?\d*)", text)
        if cash_match:
            metadata.extra = metadata.extra or {}
            metadata.extra["cash_limit"] = float(cash_match.group(1).replace(',', ''))
        
        return metadata


if __name__ == "__main__":
    parser = ICICIParser()
    
    sample = """
    SPENDS OVERVIEW
    SerNo.  Date       TxnRef       Merchant                    Category%  Intl#  Amount    RewardPoints
    1       19/10/2026 14402086659  REDBUS Bangalore IN         21%        6      616.98    0
    2       21/10/2026 14410548737  BBPS Payment received       17%        0      1440.20   CR
    3       26/10/2026 14448208137  SWIGGY_FOOD Bangalore IN    28%        2      210.00    0
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.txn_type}")
    
    meta = parser.extract_metadata("""
    STATEMENT DATE November 19, 2026
    PAYMENT DUE DATE December 7, 2026
    Credit Limit (Including cash) `1,50,000.00 `1,44,805.01
    Cash Limit `15,000.00 `0.00
    Total Amount due = `3,990.99 + `1,661.89 - `2,136.89 = `4,465.99
    Minimum Amount due `200.00
    """)
    print(f"Meta: {meta}")