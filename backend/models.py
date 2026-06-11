"""
models.py — Data model definitions for the Mental Health Support System.

In Phase 1 these are plain Python dataclasses / helper classes that mirror
the database schema.  No ORM is used — raw SQLite queries are handled in
database.py.  An ORM (e.g. SQLAlchemy) can be integrated in a later phase
without breaking this interface.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


# ---------------------------------------------------------------------------
# User Model
# ---------------------------------------------------------------------------

@dataclass
class User:
    """
    Represents a registered user account.

    Roles (Phase 1 placeholders):
        - student   : default role for learners
        - counselor : mental health professionals
        - admin     : platform administrators
    """
    name: str
    email: str
    password: str                       # Stored as a bcrypt hash (Phase 2)
    role: str = "student"
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    VALID_ROLES = {"student", "counselor", "admin"}

    def to_dict(self) -> dict:
        """Serialize the user to a JSON-safe dictionary (omits password)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": str(self.created_at) if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row) -> "User":
        """Create a User instance from a sqlite3.Row object."""
        return cls(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            password=row["password"],
            role=row["role"],
            created_at=row["created_at"],
        )


# ---------------------------------------------------------------------------
# MoodLog Model (Phase 2 placeholder)
# ---------------------------------------------------------------------------

@dataclass
class MoodLog:
    """
    Records a user's mood at a specific point in time.
    Full implementation scheduled for Phase 2.
    """
    user_id: int
    mood_score: int                     # Scale: 1 (very low) – 10 (excellent)
    note: Optional[str] = None
    id: Optional[int] = None
    logged_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "mood_score": self.mood_score,
            "note": self.note,
            "logged_at": str(self.logged_at) if self.logged_at else None,
        }


# ---------------------------------------------------------------------------
# Session Model (Phase 3 placeholder)
# ---------------------------------------------------------------------------

@dataclass
class CounselingSession:
    """
    Represents a scheduled counseling session between a student and counselor.
    Full implementation scheduled for Phase 3.
    """
    user_id: int
    counselor_id: int
    scheduled_at: Optional[datetime] = None
    status: str = "pending"             # pending | confirmed | completed | cancelled
    notes: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    STATUS_OPTIONS = {"pending", "confirmed", "completed", "cancelled"}

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "counselor_id": self.counselor_id,
            "scheduled_at": str(self.scheduled_at) if self.scheduled_at else None,
            "status": self.status,
            "notes": self.notes,
            "created_at": str(self.created_at) if self.created_at else None,
        }
