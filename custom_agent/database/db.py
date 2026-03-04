import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any

from .models import CandidateModel, PositionModel, CandidateMatchModel

DATABASE_PATH = Path(__file__).parent / "app.db"


class SQLiteDatabase:
    """SQLite Database Manager with modular model support"""

    def __init__(self, db_path: str = str(DATABASE_PATH)):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self.initialize()
        
        # Initialize models with the shared connection
        self.candidates = CandidateModel(self.conn)
        self.positions = PositionModel(self.conn)
        self.matches = CandidateMatchModel(self.conn)

    def initialize(self):
        """Initialize database connection"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


# Global database instance
db = SQLiteDatabase()
