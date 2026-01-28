import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from .config import config
from .logger import get_logger

logger = get_logger(__name__)

class Database:
    def __init__(self):
        self.db_path = os.path.join(config.DATA_DIR, "history.db")
        self.conn = None
        self._init_db()

    def _get_conn(self):
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn

    def _init_db(self):
        """Initialize database schema."""
        try:
            conn = self._get_conn()
            cursor = conn.cursor()
            
            # History Table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                title TEXT,
                platform TEXT,
                download_path TEXT,
                media_type TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                metadata JSON
            )
            ''')
            
            # AI Analysis Table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                history_id INTEGER,
                strategy_text TEXT,
                ai_model TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(history_id) REFERENCES history(id)
            )
            ''')
            
            conn.commit()
        except Exception as e:
            logger.error(f"Database init failed: {e}")

    def add_history(self, url: str, title: str, download_path: str, media_type: str, metadata: Dict[str, Any]) -> int:
        """Add a download record."""
        try:
            conn = self._get_conn()
            cursor = conn.cursor()
            cursor.execute('''
            INSERT INTO history (url, title, download_path, media_type, metadata)
            VALUES (?, ?, ?, ?, ?)
            ''', (url, title, download_path, media_type, json.dumps(metadata)))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            logger.error(f"Failed to add history: {e}")
            return -1

    def add_analysis(self, history_id: int, strategy_text: str, ai_model: str):
        """Add an AI analysis record."""
        try:
            conn = self._get_conn()
            cursor = conn.cursor()
            cursor.execute('''
            INSERT INTO analysis (history_id, strategy_text, ai_model)
            VALUES (?, ?, ?)
            ''', (history_id, strategy_text, ai_model))
            conn.commit()
        except Exception as e:
            logger.error(f"Failed to add analysis: {e}")

    def get_recent_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve recent downloads."""
        try:
            conn = self._get_conn()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM history ORDER BY timestamp DESC LIMIT ?', (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to get history: {e}")
            return []

    def close(self):
        if self.conn:
            self.conn.close()

db = Database()
