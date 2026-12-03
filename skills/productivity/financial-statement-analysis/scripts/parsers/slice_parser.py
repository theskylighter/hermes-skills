"""
Slice Card Statement Parser

Parses Slice credit card PDF statements (UPI transaction list format).
"""

import re
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser


@register_parser
class SliceParser(BaseParser):
    bank_name = "slice"
    identification_keywords = [
        "Slice", "slice.bank.in",
        "Repay", "UPI"
    ]
    
    transaction_patterns = [
        # UPI transaction: Prefix MerchantName Amount Date • UPI
        r"^([A-Z])\s+(.+?)\s+₹([\d,]+\.?\d*)\s+(\d{2}\s+\w{3}\s+'\d{2})\s+•\s+UPI",
        # Alternative format
        r"^([A-Z])\s+(.+?)\s+(\d{2}\s+\w{3}\s+'\d{2})\s+₹([\d,]+\.?\d*)\s+•\s+UPI",
    ]
    
    # Prefix to category mapping
    PREFIX_CATEGORIES = {
        'K': 'Food/Dining',      # Kriyansh, Kamal
        'R': 'Food/Dining',      # Roop Sagar, Royal Empire
        'B': 'Personal Transfer', # Bunty, Bankey Bihari
        'G': 'Food/Dining',      # GVD Sonis Cafe
        'M': 'Food/Dining',      # MS China Town
        'S': 'Services',         # Sharda Infra
        'T': 'Transport',        # The RJ34 Rider
    }
    
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []
        
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 10:
                continue
            
            # Skip header/footer lines
            if any(skip in line for skip in ["Spends", "Statement", "Repay", "Limit", "GST", "Earned", "monies", "Important"]):
                continue
            
            # Try transaction patterns
            for pattern in self.transaction_patterns:
                match = re.search(pattern, line)
                if match:
                    groups = match.groups()
                    
                    if len(groups) == 4:
                        prefix, merchant, amount_str, date_str = groups
                        amount = self.normalize_amount(amount_str)
                        
                        # Determine category from prefix
                        category = self.PREFIX_CATEGORIES.get(prefix, 'Other')
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant=merchant.strip(),
                            amount=amount,
                            txn_type="debit",  # Slice UPI transactions are all debits
                            raw_line=line,
                            metadata={
                                "prefix": prefix,
                                "category_hint": category
                            }
                        ))
                        break
        
        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        metadata = StatementMetadata(bank="slice")
        
        # Extract card last 4
        card_match = re.search(r"XXXX XXXX XXXX (\d{4})", text)
        if card_match:
            metadata.card_last4 = card_match.group(1)
        
        # Extract statement period
        period_match = re.search(r"(\d{2} \w{3}) - (\d{2} \w{3})", text)
        if period_match:
            # Parse start date (assume current year)
            start = self.parse_date(period_match.group(1) + f" {datetime.now().year}")
            end = self.parse_date(period_match.group(2) + f" {datetime.now().year}")
            metadata.period_start = start
            metadata.period_end = end
        
        # Extract due date
        due_match = re.search(r"Due on (\d{1,2} \w{3})", text)
        if due_match:
            metadata.period_end = self.parse_date(due_match.group(1) + f" {datetime.now().year}")
        
        # Extract total amount due
        due_match = re.search(r"₹([\d,]+\.?\d*)\s*Due on", text)
        if not due_match:
            due_match = re.search(r"Total amount due\s*₹([\d,]+\.?\d*)", text, re.IGNORECASE)
        if due_match:
            metadata.total_due = float(due_match.group(1).replace(',', ''))
        
        # Extract credit limit
        limit_match = re.search(r"Total credit limit\s*₹([\d,]+\.?\d*)", text, re.IGNORECASE)
        if limit_match:
            metadata.credit_limit = float(limit_match.group(1).replace(',', ''))
        
        # Extract available credit
        avail_match = re.search(r"Available credit limit\s*₹([\d,]+\.?\d*)", text, re.IGNORECASE)
        if avail_match:
            metadata.available_credit = float(avail_match.group(1).replace(',', ''))
        
        # Extract min amount due
        min_due_match = re.search(r"Min amount due\s*₹([\d,]+\.?\d*)", text, re.IGNORECASE)
        if min_due_match:
            metadata.min_due = float(min_due_match.group(1).replace(',', ''))
        
        # Extract earned points/rewards
        earned_match = re.search(r"Earned\s+(\d+)", text, re.IGNORECASE)
        if earned_match:
            metadata.reward_points = int(earned_match.group(1))
        
        return metadata


if __name__ == "__main__":
    from datetime import datetime
    parser = SliceParser()
    
    sample = """
    Spends
    K Kriyansh ice crea…  ₹20  17 Nov '26 • UPI
    K Kriyansh ice crea…  ₹20  16 Nov '26 • UPI
    K Kriyansh ice crea…  ₹81  16 Nov '26 • UPI
    R Roop sagar food…    ₹19.77 11 Nov '26 • UPI
    R Roop sagar food…    ₹20    10 Nov '26 • UPI
    B Bunty saini         ₹80    9 Nov '26  • UPI
    B Bankey bihari co…   ₹90    3 Nov '26  • UPI
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.metadata.get('category_hint')}")
    
    meta = parser.extract_metadata("""
    Shivam's Credit card statement
    XXXX XXXX XXXX 2615
    20 OCT - 19 NOV
    ₹2,103.85 Due on 4 Dec
    Total credit limit ₹25,000
    Available credit limit ₹22,896
    Earned 20 Oct - 19 Nov 2,102
    """)
    print(f"Meta: {meta}")