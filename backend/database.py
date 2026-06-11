"""
database.py — SQLite connection and initialization utilities.

Provides reusable functions for creating database connections and
initializing the schema. Called automatically when the Flask app starts.
"""

import sqlite3
import os
import logging
from config import active_config

# Module-level logger
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Connection Helper
# ---------------------------------------------------------------------------

def create_connection(db_path: str = None) -> sqlite3.Connection:
    """
    Create and return a SQLite database connection.

    Args:
        db_path: Path to the SQLite file. Defaults to active_config.DATABASE_PATH.

    Returns:
        sqlite3.Connection object, or None on failure.
    """
    db_path = db_path or active_config.DATABASE_PATH

    # Ensure the database directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    try:
        connection = sqlite3.connect(db_path)
        # Enable foreign key constraints (required for cascading deletes)
        connection.execute("PRAGMA foreign_keys = ON")
        # Return rows as dict-like objects for easier downstream use
        connection.row_factory = sqlite3.Row
        logger.info(f"Connected to database: {db_path}")
        return connection
    except sqlite3.Error as e:
        logger.error(f"Database connection error: {e}")
        return None


# ---------------------------------------------------------------------------
# Schema Initialization
# ---------------------------------------------------------------------------

def initialize_database(db_path: str = None) -> bool:
    """
    Create database tables if they do not already exist.

    Tables created in Phase 1:
        - users

    Args:
        db_path: Optional path override for the database file.

    Returns:
        True on success, False on failure.
    """
    connection = create_connection(db_path)
    if connection is None:
        logger.error("Cannot initialize database — connection failed.")
        return False

    try:
        cursor = connection.cursor()

        # ------------------------------------------------------------------
        # users table — stores account credentials and roles
        # Authentication logic will be implemented in Phase 2.
        # ------------------------------------------------------------------
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT NOT NULL,
                email      TEXT UNIQUE NOT NULL,
                password   TEXT NOT NULL,
                role       TEXT NOT NULL DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # ------------------------------------------------------------------
        # Placeholder tables — schemas to be finalised in later phases
        # ------------------------------------------------------------------

        # Phase 4: AI Chatbot
        cursor.execute("DROP TABLE IF EXISTS chat_messages")
        cursor.execute("DROP TABLE IF EXISTS chat_sessions")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                title      TEXT DEFAULT 'New Chat',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                role       TEXT NOT NULL,
                content    TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            )
        """)

        # Recreate mood_logs for Phase 4 schema (dropping old placeholder)
        cursor.execute("DROP TABLE IF EXISTS mood_logs")
        cursor.execute("""
            CREATE TABLE mood_logs (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id       INTEGER NOT NULL,
                session_id    INTEGER,
                detected_mood TEXT NOT NULL,
                logged_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            )
        """)

        # Phase 5: Counseling Appointment Management
        cursor.execute("DROP TABLE IF EXISTS sessions")  # Drop old Phase 3 placeholder

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS counselor_profiles (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id        INTEGER UNIQUE NOT NULL,
                specialization TEXT,
                availability   TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id       INTEGER NOT NULL,
                counselor_id     INTEGER NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                reason           TEXT,
                status           TEXT DEFAULT 'Pending',
                created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (counselor_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                message    TEXT NOT NULL,
                is_read    INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Phase 6: Psychoeducational Resource Hub
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                title          TEXT NOT NULL,
                description    TEXT,
                category       TEXT,
                resource_type  TEXT NOT NULL,
                resource_url   TEXT NOT NULL,
                thumbnail_url  TEXT,
                language       TEXT DEFAULT 'English',
                created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resource_usage (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER NOT NULL,
                resource_id  INTEGER NOT NULL,
                viewed_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE
            )
        """)

        # Phase 7: Peer Support Community Forum
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS forum_posts (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER NOT NULL,
                title        TEXT NOT NULL,
                content      TEXT NOT NULL,
                category     TEXT NOT NULL,
                is_anonymous INTEGER DEFAULT 0,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS forum_comments (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id      INTEGER NOT NULL,
                user_id      INTEGER NOT NULL,
                content      TEXT NOT NULL,
                is_anonymous INTEGER DEFAULT 0,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES forum_posts(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS forum_reactions (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id       INTEGER NOT NULL,
                user_id       INTEGER NOT NULL,
                reaction_type TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES forum_posts(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(post_id, user_id, reaction_type)
            )
        """)

        # Add a dummy counselor profile for testing if there's a counselor user
        cursor.execute("SELECT id FROM users WHERE role = 'counselor' LIMIT 1")
        c_row = cursor.fetchone()
        if c_row:
            cursor.execute("SELECT id FROM counselor_profiles WHERE user_id = ?", (c_row['id'],))
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO counselor_profiles (user_id, specialization, availability) VALUES (?, ?, ?)",
                    (c_row['id'], "Anxiety & Stress Management", "Mon-Fri 9AM-5PM")
                )

        connection.commit()
        logger.info("Database initialized successfully.")
        return True

    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
        connection.rollback()
        return False

    finally:
        connection.close()


# ---------------------------------------------------------------------------
# Utility: execute a query and return all rows
# ---------------------------------------------------------------------------

def execute_query(query: str, params: tuple = (), db_path: str = None):
    """
    Execute a SELECT query and return all matching rows.

    Args:
        query:   SQL SELECT statement.
        params:  Tuple of parameters for parameterised queries.
        db_path: Optional database path override.

    Returns:
        List of sqlite3.Row objects, or an empty list on failure.
    """
    connection = create_connection(db_path)
    if connection is None:
        return []
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    except sqlite3.Error as e:
        logger.error(f"Query execution error: {e}")
        return []
    finally:
        connection.close()


def execute_insert(query: str, params: tuple = (), db_path: str = None):
    """
    Execute an INSERT/UPDATE/DELETE query.

    Args:
        query:   SQL statement.
        params:  Tuple of parameters.
        db_path: Optional database path override.

    Returns:
        lastrowid on success, None on failure.
    """
    connection = create_connection(db_path)
    if connection is None:
        return None
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        logger.error(f"Insert/update error: {e}")
        connection.rollback()
        return None
    finally:
        connection.close()
