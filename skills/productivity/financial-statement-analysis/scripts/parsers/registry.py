"""
Parser Registry Module

Pluggable parser architecture for bank statement formats.
Each bank has its own parser module implementing a common interface.
"""

import re
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import importlib
import logging

logger = logging.getLogger(__name__)


@dataclass
class ParsedTransaction:
    """Parsed transaction before normalization"""
    date: str              # Raw date string from statement
    merchant: str          # Raw merchant string
    amount: float          # Amount as float
    txn_type: str          # 'debit' or 'credit'
    raw_line: str          # Original line for debugging
    metadata: Dict[str, Any]  # Bank-specific extra fields


@dataclass
class StatementMetadata:
    """Statement-level metadata extracted from PDF"""
    bank: str
    statement_date: Optional[str] = None
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    total_due: Optional[float] = None
    min_due: Optional[float] = None
    credit_limit: Optional[float] = None
    available_credit: Optional[float] = None
    card_last4: Optional[str] = None
    card_type: Optional[str] = None
    reward_points: Optional[int] = None
    extra: Dict[str, Any] = None


class BaseParser(ABC):
    """Abstract base class for statement parsers."""
    
    # Bank identifier (must match Bank enum)
    bank_name: str = "unknown"
    
    # Keywords that identify this bank's statement format
    identification_keywords: List[str] = []
    
    # Regex patterns for transaction lines
    transaction_patterns: List[str] = []
    
    # Date format patterns to try
    date_formats: List[str] = [
        "%d %b %y",      # 21 Oct 26
        "%d/%m/%Y",      # 21/10/2026
        "%d %b '%y",     # 19 Oct '26
        "%d-%m-%Y",      # 21-10-2026
        "%Y-%m-%d",      # 2026-10-21
    ]
    
    def __init__(self):
        self.compiled_patterns = [re.compile(p, re.IGNORECASE | re.MULTILINE) 
                                   for p in self.transaction_patterns]
    
    @abstractmethod
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        """Parse transactions from statement text."""
        pass
    
    @abstractmethod
    def extract_metadata(self, text: str) -> StatementMetadata:
        """Extract statement-level metadata."""
        pass
    
    def can_parse(self, text: str) -> bool:
        """Check if this parser can handle the given text."""
        text_lower = text.lower()
        return all(kw.lower() in text_lower for kw in self.identification_keywords)
    
    def parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to ISO format YYYY-MM-DD."""
        date_str = date_str.strip()
        
        # Try each format
        for fmt in self.date_formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        # Try to extract date with regex
        patterns = [
            r"(\d{2})\s+(\w{3})\s+(\d{2,4})",      # 21 Oct 26
            r"(\d{2})/(\d{2})/(\d{4})",            # 21/10/2026
            r"(\d{2})\s+(\w{3})\s+'(\d{2})",       # 19 Oct '26
        ]
        
        for pattern in patterns:
            match = re.search(pattern, date_str)
            if match:
                try:
                    if len(match.groups()) == 3:
                        day, month, year = match.groups()
                        if len(year) == 2:
                            year = "20" + year
                        dt = datetime(int(year), self._month_to_num(month), int(day))
                        return dt.strftime("%Y-%m-%d")
                except (ValueError, KeyError):
                    continue
        
        logger.warning(f"Could not parse date: {date_str}")
        return None
    
    def _month_to_num(self, month: str) -> int:
        """Convert month abbreviation to number."""
        months = {
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4,
            'may': 5, 'jun': 6, 'jul': 7, 'aug': 8,
            'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
        return months.get(month[:3].lower(), 1)
    
    def normalize_amount(self, amount_str: str) -> float:
        """Normalize amount string to float."""
        # Remove currency symbols, commas
        cleaned = re.sub(r'[₹$,\s]', '', amount_str)
        # Handle CR/DR suffixes
        if cleaned.upper().endswith('CR'):
            return -float(cleaned[:-2])
        elif cleaned.upper().endswith('DR'):
            return float(cleaned[:-2])
        try:
            return float(cleaned)
        except ValueError:
            return 0.0


# Parser registry
_PARSER_REGISTRY: Dict[str, BaseParser] = {}


def register_parser(parser_class: type) -> type:
    """Decorator to register a parser class."""
    instance = parser_class()
    _PARSER_REGISTRY[instance.bank_name] = instance
    logger.info(f"Registered parser for {instance.bank_name}")
    return parser_class


def get_parser(bank_name: str) -> Optional[BaseParser]:
    """Get parser instance for a bank."""
    return _PARSER_REGISTRY.get(bank_name.lower())


def get_all_parsers() -> List[BaseParser]:
    """Get all registered parsers."""
    return list(_PARSER_REGISTRY.values())


def auto_detect_parser(text: str) -> Optional[BaseParser]:
    """Auto-detect the appropriate parser for the given text."""
    for parser in _PARSER_REGISTRY.values():
        if parser.can_parse(text):
            logger.info(f"Auto-detected parser: {parser.bank_name}")
            return parser
    return None


# Import all parser modules to register them
def _load_parsers():
    """Load all parser modules from the parsers package."""
    parser_modules = [
        "sbi_parser",
        "icici_parser", 
        "slice_parser",
        "hdfc_parser",
        "axis_parser",
        "kotak_parser",
        "yes_parser",
        "csb_parser",
        "federal_parser",
        "idfc_parser",
        "generic_parser",
    ]
    
    for module_name in parser_modules:
        try:
            importlib.import_module(f".{module_name}", package="scripts.parsers")
        except ImportError as e:
            logger.debug(f"Parser {module_name} not available: {e}")


# Load parsers on import
_load_parsers()


if __name__ == "__main__":
    # Test registry
    print("Registered parsers:")
    for name, parser in _PARSER_REGISTRY.items():
        print(f"  {name}: {parser.__class__.__name__}")
        print(f"    Keywords: {parser.identification_keywords}")