"""Candidate Match model and database operations"""
import json
from typing import Optional, List, Dict, Any
from datetime import datetime


class CandidateMatchModel:
    """Candidate Match database model and operations"""

    def __init__(self, conn):
        self.conn = conn
        self._create_table()

    def _create_table(self):
        """Create candidate_matches table"""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS candidate_matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position_id INTEGER NOT NULL,
                candidate_id INTEGER NOT NULL,
                score REAL NOT NULL,
                classification_result VARCHAR(255),
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (position_id) REFERENCES positions(id) ON DELETE CASCADE,
                FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
            )
        """)
        
        # Create index on position_id and candidate_id for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_matches_position ON candidate_matches(position_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_matches_candidate ON candidate_matches(candidate_id)
        """)
        
        self.conn.commit()

    def insert(
        self,
        position_id: int,
        candidate_id: int,
        score: float,
        classification_result: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        """Insert a new candidate match"""
        cursor = self.conn.cursor()
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor.execute(
            """
            INSERT INTO candidate_matches 
            (position_id, candidate_id, score, classification_result, metadata)
            VALUES (?, ?, ?, ?, ?)
            """,
            (position_id, candidate_id, score, classification_result, metadata_json)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve all matches sorted by score (descending)"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidate_matches ORDER BY score DESC LIMIT ?", (limit,))
        matches = []
        for row in cursor.fetchall():
            match = dict(row)
            if match["metadata"]:
                match["metadata"] = json.loads(match["metadata"])
            matches.append(match)
        return matches

    def get_by_id(self, match_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single match by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidate_matches WHERE id = ?", (match_id,))
        row = cursor.fetchone()
        if not row:
            return None
        
        match = dict(row)
        if match["metadata"]:
            match["metadata"] = json.loads(match["metadata"])
        return match

    def get_by_position(self, position_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve matches for a specific position"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM candidate_matches WHERE position_id = ? ORDER BY score DESC LIMIT ?",
            (position_id, limit)
        )
        matches = []
        for row in cursor.fetchall():
            match = dict(row)
            if match["metadata"]:
                match["metadata"] = json.loads(match["metadata"])
            matches.append(match)
        return matches

    def get_by_candidate(self, candidate_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve matches for a specific candidate"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM candidate_matches WHERE candidate_id = ? ORDER BY score DESC LIMIT ?",
            (candidate_id, limit)
        )
        matches = []
        for row in cursor.fetchall():
            match = dict(row)
            if match["metadata"]:
                match["metadata"] = json.loads(match["metadata"])
            matches.append(match)
        return matches

    def update(self, match_id: int, **kwargs) -> bool:
        """Update a match"""
        cursor = self.conn.cursor()
        allowed_fields = {"score", "classification_result", "metadata"}
        
        fields_to_update = {k: v for k, v in kwargs.items() if k in allowed_fields}
        if not fields_to_update:
            return False
        
        # Handle metadata serialization
        if "metadata" in fields_to_update:
            fields_to_update["metadata"] = json.dumps(fields_to_update["metadata"])
        
        fields_to_update["updated_at"] = datetime.now().isoformat()
        
        set_clause = ", ".join([f"{key} = ?" for key in fields_to_update.keys()])
        query = f"UPDATE candidate_matches SET {set_clause} WHERE id = ?"
        values = list(fields_to_update.values()) + [match_id]
        
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, match_id: int) -> bool:
        """Delete a match"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM candidate_matches WHERE id = ?", (match_id,))
        self.conn.commit()
        return cursor.rowcount > 0
