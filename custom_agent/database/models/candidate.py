"""Candidate model and database operations"""
from typing import Optional, List, Dict, Any
from datetime import datetime


class CandidateModel:
    """Candidate database model and operations"""

    def __init__(self, conn):
        self.conn = conn
        self._create_table()

    def _create_table(self):
        """Create candidates table"""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name VARCHAR(255) NOT NULL,
                email VARCHAR(255),
                phone VARCHAR(20),
                location VARCHAR(255),
                summary TEXT,
                skills TEXT,
                experiences TEXT,
                education TEXT,
                certifications TEXT,
                availability TEXT,
                raw_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create index on email for faster search
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_candidates_email ON candidates(email)
        """)
        
        # Create index on phone for faster search
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_candidates_phone ON candidates(phone)
        """)
        
        self.conn.commit()

    def insert(
        self,
        full_name: str,
        raw_text: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        location: Optional[str] = None,
        summary: Optional[str] = None,
        skills: Optional[str] = None,
        experiences: Optional[str] = None,
        education: Optional[str] = None,
        certifications: Optional[str] = None,
        availability: Optional[str] = None,
    ) -> int:
        """Insert a new candidate"""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO candidates 
            (full_name, raw_text, email, phone, location, summary, skills, experiences, education, certifications, availability)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (full_name, raw_text, email, phone, location, summary, skills, experiences, education, certifications, availability)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve all candidates"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, candidate_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single candidate by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Retrieve a candidate by email"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE email = ?", (email,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        """Retrieve a candidate by phone"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE phone = ?", (phone,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_email_or_phone(self, email: Optional[str] = None, phone: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Retrieve a candidate by email or phone"""
        if email:
            candidate = self.get_by_email(email)
            if candidate:
                return candidate
        if phone:
            candidate = self.get_by_phone(phone)
            if candidate:
                return candidate
        return None

    def insert_or_update(
        self,
        full_name: str,
        raw_text: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        location: Optional[str] = None,
        summary: Optional[str] = None,
        skills: Optional[str] = None,
        experiences: Optional[str] = None,
        education: Optional[str] = None,
        certifications: Optional[str] = None,
        availability: Optional[str] = None,
    ) -> tuple:
        """Insert a new candidate or update existing one if email/phone matches.
        
        Returns:
            Tuple of (candidate_id, is_update) - is_update is True if updated, False if inserted
        """
        # Check if candidate already exists by email or phone
        existing = self.get_by_email_or_phone(email=email, phone=phone)
        
        if existing:
            # Update existing candidate
            candidate_id = existing["id"]
            self.update(
                candidate_id,
                full_name=full_name,
                raw_text=raw_text,
                email=email,
                phone=phone,
                location=location,
                summary=summary,
                skills=skills,
                experiences=experiences,
                education=education,
                certifications=certifications,
                availability=availability,
            )
            return candidate_id, True
        else:
            # Insert new candidate
            candidate_id = self.insert(
                full_name=full_name,
                raw_text=raw_text,
                email=email,
                phone=phone,
                location=location,
                summary=summary,
                skills=skills,
                experiences=experiences,
                education=education,
                certifications=certifications,
                availability=availability,
            )
            return candidate_id, False

    def update(self, candidate_id: int, **kwargs) -> bool:
        """Update a candidate"""
        cursor = self.conn.cursor()
        allowed_fields = {
            "full_name", "email", "phone", "location", "summary",
            "skills", "experiences", "education", "certifications", "raw_text", "availability"
        }
        
        fields_to_update = {k: v for k, v in kwargs.items() if k in allowed_fields}
        if not fields_to_update:
            return False
        
        fields_to_update["updated_at"] = datetime.now().isoformat()
        
        set_clause = ", ".join([f"{key} = ?" for key in fields_to_update.keys()])
        query = f"UPDATE candidates SET {set_clause} WHERE id = ?"
        values = list(fields_to_update.values()) + [candidate_id]
        
        cursor.execute(query, values)
        self.conn.commit()
        return cursor.rowcount > 0

    def update_contact_info(
        self,
        candidate_id: int,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        availability: Optional[str] = None
    ) -> bool:
        """Update contact information (email, phone, availability) for a candidate.
        
        This method is specifically for updating candidate contact details extracted
        from the agent's conversation, not from PDF extraction.
        
        Only updates fields that have new values (not None/empty).
        Existing values in the database are preserved unless explicitly overwritten with new data.
        """
        # Get current candidate info to avoid overwriting existing data
        current = self.get_by_id(candidate_id)
        if not current:
            return False
        
        updates = {}
        
        # Only update if new value is provided and different from current
        if email and email != current.get("email"):
            updates["email"] = email
        
        if phone and phone != current.get("phone"):
            updates["phone"] = phone
        
        if availability and availability != current.get("availability"):
            updates["availability"] = availability
        
        if not updates:
            return False
        
        return self.update(candidate_id, **updates)

    def delete(self, candidate_id: int) -> bool:
        """Delete a candidate"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
        self.conn.commit()
        return cursor.rowcount > 0
