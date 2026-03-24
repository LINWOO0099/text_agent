#!/usr/bin/env python3
"""
Database Module - SQLite for Command History
Stores command history, user preferences, and analytics
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class AgentDatabase:
    """SQLite database for agent history and preferences."""
    
    def __init__(self, db_path: str = "agent.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn = None
        self._connect()
        self._create_tables()
    
    def _connect(self):
        """Create database connection."""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Enable dict-like access
            logger.info(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def _create_tables(self):
        """Create database tables if they don't exist."""
        cursor = self.conn.cursor()
        
        # Command history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS command_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                command TEXT NOT NULL,
                response TEXT,
                language TEXT DEFAULT 'en',
                success BOOLEAN DEFAULT 1,
                session_id TEXT,
                execution_time_ms INTEGER
            )
        """)
        
        # User preferences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Statistics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL UNIQUE,
                command_count INTEGER DEFAULT 0,
                unique_commands INTEGER DEFAULT 0,
                avg_execution_time_ms INTEGER DEFAULT 0
            )
        """)
        
        # Create indexes for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_timestamp 
            ON command_history(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_language 
            ON command_history(language)
        """)
        
        self.conn.commit()
        logger.info("Database tables created/verified")
    
    # ==================== Command History ====================
    
    def add_command(self, command: str, response: str, language: str = 'en',
                    success: bool = True, session_id: str = None,
                    execution_time_ms: int = 0) -> int:
        """
        Add a command to history.
        
        Returns:
            ID of inserted record
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO command_history 
            (command, response, language, success, session_id, execution_time_ms)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (command, response, language, success, session_id, execution_time_ms))
        
        self.conn.commit()
        last_id = cursor.lastrowid
        logger.debug(f"Added command to history: {command[:50]}...")
        return last_id
    
    def get_history(self, limit: int = 50, language: str = None) -> List[Dict]:
        """
        Get recent command history.
        
        Args:
            limit: Maximum number of records
            language: Filter by language (optional)
            
        Returns:
            List of command records
        """
        cursor = self.conn.cursor()
        
        if language:
            cursor.execute("""
                SELECT * FROM command_history 
                WHERE language = ?
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (language, limit))
        else:
            cursor.execute("""
                SELECT * FROM command_history 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def search_history(self, query: str, limit: int = 20) -> List[Dict]:
        """Search command history."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM command_history 
            WHERE command LIKE ? OR response LIKE ?
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (f'%{query}%', f'%{query}%', limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def clear_history(self, older_than_days: int = None) -> int:
        """
        Clear command history.
        
        Args:
            older_than_days: Only clear records older than N days (None = all)
            
        Returns:
            Number of deleted records
        """
        cursor = self.conn.cursor()
        
        if older_than_days:
            cursor.execute("""
                DELETE FROM command_history 
                WHERE timestamp < datetime('now', ?)
            """, (f'-{older_than_days} days',))
        else:
            cursor.execute("DELETE FROM command_history")
        
        deleted = cursor.rowcount
        self.conn.commit()
        logger.info(f"Cleared {deleted} history records")
        return deleted
    
    def get_command_count(self) -> int:
        """Get total command count."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM command_history")
        return cursor.fetchone()['count']
    
    # ==================== User Preferences ====================
    
    def set_preference(self, key: str, value: str):
        """Set a user preference."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO user_preferences (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (key, value))
        self.conn.commit()
        logger.debug(f"Set preference: {key} = {value}")
    
    def get_preference(self, key: str, default: str = None) -> Optional[str]:
        """Get a user preference."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM user_preferences WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row['value'] if row else default
    
    def get_all_preferences(self) -> Dict[str, str]:
        """Get all user preferences."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT key, value FROM user_preferences")
        return {row['key']: row['value'] for row in cursor.fetchall()}
    
    # ==================== Statistics ====================
    
    def update_daily_stats(self, date: str = None):
        """Update statistics for a given date."""
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT 
                COUNT(*) as command_count,
                COUNT(DISTINCT command) as unique_commands,
                AVG(execution_time_ms) as avg_time
            FROM command_history 
            WHERE DATE(timestamp) = ?
        """, (date,))
        
        row = cursor.fetchone()
        
        cursor.execute("""
            INSERT OR REPLACE INTO statistics 
            (date, command_count, unique_commands, avg_execution_time_ms)
            VALUES (?, ?, ?, ?)
        """, (date, row['command_count'], row['unique_commands'], 
              int(row['avg_time'] or 0)))
        
        self.conn.commit()
    
    def get_statistics(self, days: int = 7) -> Dict:
        """
        Get statistics for the last N days.
        
        Returns:
            Dictionary with statistics
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT 
                COALESCE(SUM(command_count), 0) as total_commands,
                COALESCE(AVG(command_count), 0) as avg_per_day,
                COALESCE(SUM(unique_commands), 0) as total_unique,
                COALESCE(AVG(avg_execution_time_ms), 0) as avg_execution_time
            FROM statistics 
            WHERE date >= date('now', ?)
        """, (f'-{days} days',))
        
        row = cursor.fetchone()
        
        return {
            'days': days,
            'total_commands': row['total_commands'] or 0,
            'avg_per_day': round(row['avg_per_day'] or 0, 2),
            'total_unique_commands': row['total_unique'] or 0,
            'avg_execution_time_ms': round(row['avg_execution_time'] or 0, 2)
        }
    
    def get_language_stats(self) -> Dict[str, int]:
        """Get command count by language."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT language, COUNT(*) as count 
            FROM command_history 
            GROUP BY language 
            ORDER BY count DESC
        """)
        
        return {row['language']: row['count'] for row in cursor.fetchall()}
    
    def get_top_commands(self, limit: int = 10) -> List[Dict]:
        """Get most used commands."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT command, COUNT(*) as usage_count 
            FROM command_history 
            GROUP BY LOWER(command) 
            ORDER BY usage_count DESC 
            LIMIT ?
        """, (limit,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    # ==================== Export/Import ====================
    
    def export_history(self, filepath: str = "history_export.json") -> str:
        """Export command history to JSON file."""
        history = self.get_history(limit=10000)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(history)} records to {filepath}")
        return filepath
    
    def import_history(self, filepath: str) -> int:
        """Import command history from JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            history = json.load(f)
        
        cursor = self.conn.cursor()
        imported = 0
        
        for record in history:
            try:
                cursor.execute("""
                    INSERT INTO command_history 
                    (timestamp, command, response, language, success, session_id, execution_time_ms)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    record.get('timestamp'),
                    record.get('command'),
                    record.get('response'),
                    record.get('language', 'en'),
                    record.get('success', 1),
                    record.get('session_id'),
                    record.get('execution_time_ms', 0)
                ))
                imported += 1
            except Exception as e:
                logger.warning(f"Failed to import record: {e}")
        
        self.conn.commit()
        logger.info(f"Imported {imported} records from {filepath}")
        return imported
    
    # ==================== Utility ====================
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# Global database instance
_db_instance = None


def get_database(db_path: str = "agent.db") -> AgentDatabase:
    """Get or create database instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = AgentDatabase(db_path)
    return _db_instance


if __name__ == "__main__":
    # Test database
    logging.basicConfig(level=logging.INFO)
    
    print("🗄️ Testing Agent Database")
    print("=" * 50)
    
    db = AgentDatabase("test_agent.db")
    
    # Add some test commands
    test_commands = [
        ("hello", "👋 Hello!", "en"),
        ("time", "⏰ 02:30 PM", "en"),
        ("hora", "⏰ 02:30 PM", "es"),
        ("search python", "🔍 Searching...", "en"),
        ("open youtube", "🌐 Opening...", "en"),
    ]
    
    print("\n📝 Adding test commands...")
    for cmd, resp, lang in test_commands:
        db.add_command(cmd, resp, lang)
    
    print(f"\n✅ Total commands: {db.get_command_count()}")
    
    print("\n📊 Statistics:")
    stats = db.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n🌍 Language Stats:")
    for lang, count in db.get_language_stats().items():
        print(f"  {lang}: {count}")
    
    print("\n📜 Recent History:")
    for record in db.get_history(limit=5):
        print(f"  [{record['language']}] {record['command']} -> {record['response'][:30]}")
    
    print("\n🔝 Top Commands:")
    for cmd in db.get_top_commands(5):
        print(f"  {cmd['command']}: {cmd['usage_count']} times")
    
    # Export test
    db.export_history()
    print("\n✅ Exported to history_export.json")
    
    db.close()
    print("\n✅ Database test complete!")
