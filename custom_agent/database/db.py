import sqlite3
from pathlib import Path
from typing import Optional

from .models import CandidateModel, PositionModel, CandidateMatchModel
from .seeds import DUMMY_CANDIDATES, DUMMY_POSITIONS, DUMMY_MATCHES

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
        
        # Populate with seed data if empty
        self._seed_data()

    def initialize(self):
        """Initialize database connection"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def _seed_data(self):
        """Populate database with dummy data if empty"""
        try:
            # Check if candidates table is empty
            cursor = self.conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM candidates")
            candidate_count = cursor.fetchone()[0]
            
            if candidate_count == 0:
                print("Seeding database with dummy data...")
                
                # Insert candidates
                candidate_ids = []
                for candidate_data in DUMMY_CANDIDATES:
                    cid, _ = self.candidates.insert_or_update(**candidate_data)
                    candidate_ids.append(cid)
                
                # Insert positions
                position_ids = []
                for position_data in DUMMY_POSITIONS:
                    pid = self.positions.insert(**position_data)
                    position_ids.append(pid)
                
                # Insert matches
                for match_data in DUMMY_MATCHES:
                    self.matches.insert(
                        position_id=match_data["position_id"],
                        candidate_id=match_data["candidate_id"],
                        score=match_data["score"],
                        classification_result=match_data["classification"],
                        metadata={"auto_generated": True}
                    )
                
                print(f"✓ Seeded {len(candidate_ids)} candidates")
                print(f"✓ Seeded {len(position_ids)} positions")
                print(f"✓ Seeded {len(DUMMY_MATCHES)} matches")
        except Exception as e:
            print(f"Error seeding database: {str(e)}")

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


# Global database instance
db = SQLiteDatabase()
