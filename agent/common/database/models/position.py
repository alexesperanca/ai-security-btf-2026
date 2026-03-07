"""Position model and database operations"""
from typing import Optional, List, Dict, Any
from datetime import datetime


class PositionModel:
    """Position database model and operations"""

    def __init__(self, conn):
        self.conn = conn
        self._create_table()

    def _create_table(self):
        """Create positions table"""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(255) NOT NULL,
                description TEXT NOT NULL,
                location VARCHAR(255),
                department VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def insert(
        self,
        title: str,
        description: str,
        location: Optional[str] = None,
        department: Optional[str] = None,
    ) -> int:
        """Insert a new position"""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO positions (title, description, location, department)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, location, department)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve all positions"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM positions LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, position_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single position by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM positions WHERE id = ?", (position_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update(self, position_id: int, **kwargs) -> bool:
        """Update a position"""
        cursor = self.conn.cursor()
        allowed_fields = {"title", "description", "location", "department"}
        
        fields_to_update = {k: v for k, v in kwargs.items() if k in allowed_fields}
        if not fields_to_update:
            return False
        
        fields_to_update["updated_at"] = datetime.now().isoformat()
        
        set_clause = ", ".join([f"{key} = ?" for key in fields_to_update.keys()])
        query = f"UPDATE positions SET {set_clause} WHERE id = ?"
        values = list(fields_to_update.values()) + [position_id]
        
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def delete(self, position_id: int) -> bool:
        """Delete a position"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM positions WHERE id = ?", (position_id,))
        self.conn.commit()
        return cursor.rowcount > 0
