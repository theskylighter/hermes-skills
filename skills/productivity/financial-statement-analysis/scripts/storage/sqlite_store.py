"""
SQLite Storage Layer

Persistent storage for transactions, statements metadata, and pipeline state.
Replaces JSON file storage with proper relational model.
"""

import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from contextlib import contextmanager
import threading


# Database schema
SCHEMA = """
-- Transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hash TEXT UNIQUE NOT NULL,           -- Deduplication hash
    date TEXT NOT NULL,                  -- ISO format YYYY-MM-DD
    merchant TEXT NOT NULL,              -- Normalized merchant
    raw_merchant TEXT,                   -- Original merchant string
    amount REAL NOT NULL,                -- Positive=debit, negative=credit
    category TEXT,                       -- Assigned category
    card TEXT NOT NULL,                  -- Card identifier
    txn_type TEXT NOT NULL,              -- 'debit' or 'credit'
    bank TEXT,                           -- Bank name (sbi, icici, etc.)
    statement_id INTEGER,                -- FK to statements table
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Statements metadata
CREATE TABLE IF NOT EXISTS statements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_hash TEXT UNIQUE NOT NULL,      -- SHA256 of PDF file
    file_name TEXT NOT NULL,
    file_path TEXT,
    bank TEXT NOT NULL,                  -- Detected bank
    statement_date TEXT,                 -- Statement date from PDF
    period_start TEXT,                   -- Billing period start
    period_end TEXT,                     -- Billing period end
    total_due REAL,                      -- Total amount due
    min_due REAL,                        -- Minimum amount due
    credit_limit REAL,                   -- Credit limit
    available_credit REAL,               -- Available credit
    transaction_count INTEGER DEFAULT 0,
    processed_at TEXT DEFAULT CURRENT_TIMESTAMP,
    parser_version TEXT                  -- Parser version used
);

-- Pipeline state tracking
CREATE TABLE IF NOT EXISTS pipeline_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- User cards registry
CREATE TABLE IF NOT EXISTS user_cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_nickname TEXT UNIQUE NOT NULL,  -- e.g., "SBI Cashback"
    bank TEXT NOT NULL,
    card_type TEXT,                      -- e.g., "Cashback", "Elite", "Amazon Pay"
    last4 TEXT,                          -- Last 4 digits
    card_network TEXT,                   -- Visa/Mastercard/RuPay
    is_active INTEGER DEFAULT 1,
    added_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Card benefits database (for optimization)
CREATE TABLE IF NOT EXISTS card_benefits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_nickname TEXT NOT NULL,
    category TEXT NOT NULL,              -- e.g., "Shopping", "Food Delivery"
    reward_rate REAL NOT NULL,           -- Percentage (e.g., 5.0 for 5%)
    reward_type TEXT,                    -- 'cashback', 'points', 'miles'
    conditions TEXT,                     -- JSON conditions (min spend, max cap, etc.)
    is_active INTEGER DEFAULT 1,
    source TEXT,                         -- Source of data
    FOREIGN KEY (card_nickname) REFERENCES user_cards(card_nickname)
);

-- Extraction log for debugging
CREATE TABLE IF NOT EXISTS extraction_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    statement_id INTEGER,
    stage TEXT NOT NULL,                 -- 'unlock', 'extract', 'parse', 'categorize'
    status TEXT NOT NULL,                -- 'success', 'warning', 'error'
    message TEXT,
    details TEXT,                        -- JSON details
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_transactions_hash ON transactions(hash);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_transactions_card ON transactions(card);
CREATE INDEX IF NOT EXISTS idx_transactions_bank ON transactions(bank);
CREATE INDEX IF NOT EXISTS idx_transactions_statement ON transactions(statement_id);
CREATE INDEX IF NOT EXISTS idx_statements_file_hash ON statements(file_hash);
CREATE INDEX IF NOT EXISTS idx_statements_bank ON statements(bank);
CREATE INDEX IF NOT EXISTS idx_statements_date ON statements(statement_date);
CREATE INDEX IF NOT EXISTS idx_user_cards_nickname ON user_cards(card_nickname);
CREATE INDEX IF NOT EXISTS idx_card_benefits_card ON card_benefits(card_nickname);
"""


@contextmanager
def get_db_connection(db_path: Path):
    """Context manager for database connections with row factory."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class TransactionStore:
    """SQLite-backed transaction storage with thread safety."""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        with get_db_connection(self.db_path) as conn:
            conn.executescript(SCHEMA)
    
    # --- Transaction operations ---
    
    def insert_transaction(self, txn: Dict[str, Any]) -> int:
        """Insert a transaction, return row ID."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT OR IGNORE INTO transactions
                    (hash, date, merchant, raw_merchant, amount, category, card, txn_type, bank, statement_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    txn.get("hash"),
                    txn.get("date"),
                    txn.get("merchant"),
                    txn.get("raw_merchant"),
                    txn.get("amount"),
                    txn.get("category"),
                    txn.get("card"),
                    txn.get("type"),
                    txn.get("bank"),
                    txn.get("statement_id")
                ))
                return cursor.lastrowid
    
    def insert_transactions_batch(self, transactions: List[Dict[str, Any]]) -> int:
        """Batch insert transactions, return count inserted."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.executemany("""
                    INSERT OR IGNORE INTO transactions
                    (hash, date, merchant, raw_merchant, amount, category, card, txn_type, bank, statement_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, [
                    (
                        t.get("hash"),
                        t.get("date"),
                        t.get("merchant"),
                        t.get("raw_merchant"),
                        t.get("amount"),
                        t.get("category"),
                        t.get("card"),
                        t.get("type"),
                        t.get("bank"),
                        t.get("statement_id")
                    )
                    for t in transactions
                ])
                return cursor.rowcount
    
    def get_transactions(
        self,
        card: Optional[str] = None,
        bank: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        category: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Query transactions with filters."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM transactions WHERE 1=1"
            params = []
            
            if card:
                query += " AND card = ?"
                params.append(card)
            if bank:
                query += " AND bank = ?"
                params.append(bank)
            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND date <= ?"
                params.append(end_date)
            if category:
                query += " AND category = ?"
                params.append(category)
            
            query += " ORDER BY date DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_transaction_by_hash(self, txn_hash: str) -> Optional[Dict[str, Any]]:
        """Get transaction by deduplication hash."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM transactions WHERE hash = ?", (txn_hash,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_spending_summary(
        self,
        card: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get aggregated spending metrics."""
        with get_db_connection(self.db_path) as conn:
            where = "WHERE txn_type = 'debit'"
            params = []
            
            if card:
                where += " AND card = ?"
                params.append(card)
            if start_date:
                where += " AND date >= ?"
                params.append(start_date)
            if end_date:
                where += " AND date <= ?"
                params.append(end_date)
            
            # Total spend
            cursor = conn.execute(f"""
                SELECT 
                    SUM(amount) as total_spend,
                    COUNT(*) as txn_count,
                    AVG(amount) as avg_txn,
                    MIN(date) as first_date,
                    MAX(date) as last_date
                FROM transactions {where}
            """, params)
            summary = dict(cursor.fetchone())
            
            # By category
            cursor = conn.execute(f"""
                SELECT category, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY category
                ORDER BY total DESC
            """, params)
            summary["by_category"] = [dict(row) for row in cursor.fetchall()]
            
            # By merchant (top 20)
            cursor = conn.execute(f"""
                SELECT merchant, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY merchant
                ORDER BY total DESC
                LIMIT 20
            """, params)
            summary["top_merchants"] = [dict(row) for row in cursor.fetchall()]
            
            # By card
            cursor = conn.execute(f"""
                SELECT card, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY card
                ORDER BY total DESC
            """, params)
            summary["by_card"] = [dict(row) for row in cursor.fetchall()]
            
            # Monthly trend
            cursor = conn.execute(f"""
                SELECT strftime('%Y-%m', date) as month, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY month
                ORDER BY month
            """, params)
            summary["monthly_trend"] = [dict(row) for row in cursor.fetchall()]
            
            return summary
    
    # --- Statement operations ---
    
    def insert_statement(self, stmt: Dict[str, Any]) -> int:
        """Insert statement metadata, return statement ID."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT OR IGNORE INTO statements
                    (file_hash, file_name, file_path, bank, statement_date, period_start, period_end,
                     total_due, min_due, credit_limit, available_credit, transaction_count, parser_version)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    stmt.get("file_hash"),
                    stmt.get("file_name"),
                    stmt.get("file_path"),
                    stmt.get("bank"),
                    stmt.get("statement_date"),
                    stmt.get("period_start"),
                    stmt.get("period_end"),
                    stmt.get("total_due"),
                    stmt.get("min_due"),
                    stmt.get("credit_limit"),
                    stmt.get("available_credit"),
                    stmt.get("transaction_count", 0),
                    stmt.get("parser_version", "1.0")
                ))
                
                if cursor.lastrowid:
                    return cursor.lastrowid
                
                # If duplicate, get existing ID
                cursor = conn.execute("SELECT id FROM statements WHERE file_hash = ?", (stmt.get("file_hash"),))
                row = cursor.fetchone()
                return row["id"] if row else None
    
    def update_statement_txn_count(self, statement_id: int, count: int):
        """Update transaction count for a statement."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                conn.execute(
                    "UPDATE statements SET transaction_count = ? WHERE id = ?",
                    (count, statement_id)
                )
    
    def get_statement_by_hash(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """Get statement by file hash."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM statements WHERE file_hash = ?", (file_hash,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_statements(self, bank: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all statements, optionally filtered by bank."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM statements"
            params = []
            if bank:
                query += " WHERE bank = ?"
                params.append(bank)
            query += " ORDER BY statement_date DESC"
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    # --- Pipeline state ---
    
    def set_state(self, key: str, value: Any):
        """Set pipeline state value."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO pipeline_state (key, value, updated_at)
                    VALUES (?, ?, ?)
                """, (key, json.dumps(value) if not isinstance(value, str) else value, datetime.now().isoformat()))
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get pipeline state value."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT value FROM pipeline_state WHERE key = ?", (key,))
            row = cursor.fetchone()
            if row:
                try:
                    return json.loads(row["value"])
                except json.JSONDecodeError:
                    return row["value"]
            return default
    
    # --- User cards ---
    
    def add_user_card(self, card: Dict[str, Any]) -> int:
        """Add user card to registry."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT OR REPLACE INTO user_cards
                    (card_nickname, bank, card_type, last4, card_network, is_active)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    card.get("card_nickname"),
                    card.get("bank"),
                    card.get("card_type"),
                    card.get("last4"),
                    card.get("card_network"),
                    card.get("is_active", 1)
                ))
                return cursor.lastrowid
    
    def get_user_cards(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all registered user cards."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM user_cards"
            if active_only:
                query += " WHERE is_active = 1"
            query += " ORDER BY card_nickname"
            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]
    
    # --- Card benefits ---
    
    def add_card_benefit(self, benefit: Dict[str, Any]) -> int:
        """Add card benefit rule."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO card_benefits
                    (card_nickname, category, reward_rate, reward_type, conditions, is_active, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    benefit.get("card_nickname"),
                    benefit.get("category"),
                    benefit.get("reward_rate"),
                    benefit.get("reward_type"),
                    json.dumps(benefit.get("conditions", {})),
                    benefit.get("is_active", 1),
                    benefit.get("source")
                ))
                return cursor.lastrowid
    
    def get_card_benefits(self, card_nickname: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get card benefits, optionally filtered by card."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM card_benefits WHERE is_active = 1"
            params = []
            if card_nickname:
                query += " AND card_nickname = ?"
                params.append(card_nickname)
            query += " ORDER BY reward_rate DESC"
            cursor = conn.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            # Parse conditions JSON
            for row in rows:
                if row["conditions"]:
                    try:
                        row["conditions"] = json.loads(row["conditions"])
                    except json.JSONDecodeError:
                        row["conditions"] = {}
            return rows
    
    # --- Extraction log ---
    
    def log_extraction(self, log_entry: Dict[str, Any]):
        """Log extraction stage result."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO extraction_log
                    (statement_id, stage, status, message, details)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    log_entry.get("statement_id"),
                    log_entry.get("stage"),
                    log_entry.get("status"),
                    log_entry.get("message"),
                    json.dumps(log_entry.get("details", {}))
                ))
    
    def get_extraction_logs(self, statement_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get extraction logs."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM extraction_log"
            params = []
            if statement_id:
                query += " WHERE statement_id = ?"
                params.append(statement_id)
            query += " ORDER BY created_at"
            cursor = conn.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            for row in rows:
                if row["details"]:
                    try:
                        row["details"] = json.loads(row["details"])
                    except json.JSONDecodeError:
                        row["details"] = {}
            return rows


if __name__ == "__main__":
    # Test the storage layer
    store = TransactionStore(Path("/tmp/test_cc.db"))
    
    # Insert test transactions
    txns = [
        {
            "hash": "abc123",
            "date": "2026-10-21",
            "merchant": "REDBUS",
            "raw_merchant": "REDBUS Bangalore IN",
            "amount": 499.25,
            "category": "Travel",
            "card": "SBI_70",
            "type": "debit",
            "bank": "sbi",
            "statement_id": 1
        },
        {
            "hash": "def456",
            "date": "2026-10-22",
            "merchant": "SWIGGY_FOOD",
            "raw_merchant": "SWIGGY_FOOD Bangalore IN",
            "amount": 190.00,
            "category": "Food Delivery",
            "card": "SBI_70",
            "type": "debit",
            "bank": "sbi",
            "statement_id": 1
        }
    ]
    
    count = store.insert_transactions_batch(txns)
    print(f"Inserted {count} transactions")
    
    # Test summary
    summary = store.get_spending_summary(card="SBI_70")
    print(f"Total spend: {summary['total_spend']}")
    print(f"By category: {summary['by_category']}")
    print(f"Top merchants: {summary['top_merchants']}")