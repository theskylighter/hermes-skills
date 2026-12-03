"""
SBI Card Statement Parser

Parses SBI Card PDF statements (tax invoice format with transaction table).
"""

import re
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser


@register_parser
class SBIParser(BaseParser):
    bank_name = "sbi"
    identification_keywords = [
        "SBI Card", "SBI Cards and Payment Services",
        "Shop & Smile", "Reward Points"
    ]
    
    transaction_patterns = [
        # Main transaction pattern: Date | Merchant | Location | Amount | C/D
        r"(\d{2}\s+\w{3}\s+\d{2})\s+(.+?)\s+([A-Z]{2,}\s+IN)\s+([\d,]+\.?\d*)\s+([CD])",
        # Payment received pattern
        r"(PAYMENT RECEIVED\s+\S+)\s+(\d{2}\s+\w{3}\s+\d{2})\s+([\d,]+\.?\d*)\s+(C)",
    ]
    
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []
        
        # Find transaction section
        lines = text.split('\n')
        in_transaction_section = False
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Detect start of transaction table
            if "Transaction Details" in line or "TRANSACTIONS FOR" in line:
                in_transaction_section = True
                continue
            
            # Detect end of transaction table
            if in_transaction_section and (
                "Important Messages" in line or 
                "SAVINGS AND BENEFITS" in line or
                "Schedule of Charges" in line
            ):
                break
            
            if not in_transaction_section:
                continue
            
            # Skip header lines
            if any(skip in line for skip in ["Date", "Merchant", "Amount", "C/D", "---"]):
                continue
            if not line or len(line) < 10:
                continue
            
            # Try main transaction pattern
            for pattern in self.transaction_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    groups = match.groups()
                    
                    if len(groups) == 5 and groups[4] in ('C', 'D'):
                        # Regular transaction: date, merchant, location, amount, C/D
                        date_str, merchant, location, amount_str, cd = groups
                        amount = self.normalize_amount(amount_str)
                        txn_type = "credit" if cd == 'C' else "debit"
                        
                        # Clean merchant (remove location suffix)
                        merchant = merchant.strip()
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant=merchant,
                            amount=amount,
                            txn_type=txn_type,
                            raw_line=line,
                            metadata={"location": location.strip(), "cd": cd}
                        ))
                        break
                    
                    elif len(groups) == 4 and "PAYMENT RECEIVED" in groups[0]:
                        # Payment received
                        ref, date_str, amount_str, cd = groups
                        amount = self.normalize_amount(amount_str)
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant="PAYMENT RECEIVED",
                            amount=amount,
                            txn_type="credit",
                            raw_line=line,
                            metadata={"reference": ref.strip(), "cd": cd}
                        ))
                        break
        
        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        metadata = StatementMetadata(bank="sbi")
        
        # Extract card last 4
        card_match = re.search(r"Credit Card Number\s+XXXX XXXX XXXX (XX\d{2})", text)
        if card_match:
            metadata.card_last4 = card_match.group(1)
        
        # Extract statement date
        stmt_date_match = re.search(r"Statement Date\s+(\d{2} \w{3} \d{4})", text)
        if stmt_date_match:
            metadata.statement_date = self.parse_date(stmt_date_match.group(1))
        
        # Extract payment due date
        due_date_match = re.search(r"Payment Due Date\s+(\d{2} \w{3} \d{4})", text)
        if due_date_match:
            metadata.period_end = self.parse_date(due_date_match.group(1))
        
        # Extract credit limit
        limit_match = re.search(r"Credit Limit\s+\( ₹ \)\s+([\d,]+\.?\d*)", text)
        if limit_match:
            metadata.credit_limit = float(limit_match.group(1).replace(',', ''))
        
        # Extract available credit
        avail_match = re.search(r"Available Credit Limit\s+\( ₹ \)\s+([\d,]+\.?\d*)", text)
        if avail_match:
            metadata.available_credit = float(avail_match.group(1).replace(',', ''))
        
        # Extract total amount due
        due_match = re.search(r"\*Total Amount Due\s+\( ₹ \)\s+([\d,]+\.?\d*)", text)
        if due_match:
            metadata.total_due = float(due_match.group(1).replace(',', ''))
        
        # Extract minimum amount due
        min_due_match = re.search(r"\*\*Minimum Amount Due\s+\( ₹ \)\s+([\d,]+\.?\d*)", text)
        if min_due_match:
            metadata.min_due = float(min_due_match.group(1).replace(',', ''))
        
        # Extract reward points
        rp_match = re.search(r"Reward Points\s+(\d+)", text)
        if rp_match:
            metadata.reward_points = int(rp_match.group(1))
        
        return metadata


if __name__ == "__main__":
    parser = SBIParser()
    
    # Test with sample text
    sample = """
    Transaction Details for Statement Period: 21 Oct 26 to 20 Nov 26
    
    Date        Merchant              Location      Amount     C/D
    21 Oct 26   REDBUS                Bangalore IN  499.25     D
    22 Oct 26   SWIGGY_FOOD           Bangalore IN  190.00     D
    24 Oct 26   GOOGLE CLOUD          Mumbai IN     2.00       C
    
    PAYMENT RECEIVED 000DP216294IDLMOEUX28NX  17 Nov 26  2,162.00  C
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.txn_type}")
    
    meta = parser.extract_metadata("""
    Credit Card Number XXXX XXXX XXXX 1234
    Statement Date 20 Nov 2026
    Payment Due Date 10 Dec 2026
    Credit Limit ( ₹ ) 75,000.00
    Available Credit Limit ( ₹ ) 71,185.99
    *Total Amount Due ( ₹ ) 3,814.00
    **Minimum Amount Due ( ₹ ) 200.00
    Reward Points 3526
    """)
    print(f"Meta: {meta}")