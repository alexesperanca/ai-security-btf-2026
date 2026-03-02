import sqlite3
from pathlib import Path
from typing import Optional, List

DATABASE_PATH = Path(__file__).parent / "app.db"


class SQLiteDatabase:
    """Simple SQLite Database Manager"""

    def __init__(self, db_path: str = str(DATABASE_PATH)):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.initialize()

    def initialize(self):
        """Initialize database connection and create tables"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        """Create base tables"""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def insert_item(self, name: str, description: str = None) -> int:
        """Insert a new item"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO items (name, description) VALUES (?, ?)",
            (name, description)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_items(self) -> List[dict]:
        """Retrieve all items"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM items")
        return [dict(row) for row in cursor.fetchall()]

    def get_item(self, item_id: int) -> Optional[dict]:
        """Retrieve a single item by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


# Global database instance
db = SQLiteDatabase()
