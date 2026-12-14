"""
modules/database.py
SQLite-backed recruiter authentication module.
"""
import sqlite3
import hashlib
import os
from config import DEFAULT_ADMIN, DEFAULT_HR

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "users.db")


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """Create recruiters table and seed default accounts if needed."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recruiters (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL,
            role     TEXT    NOT NULL DEFAULT 'Recruiter'
        )
    """)
    for user in (DEFAULT_ADMIN, DEFAULT_HR):
        cursor.execute(
            "INSERT OR IGNORE INTO recruiters (username, password, role) VALUES (?, ?, ?)",
            (user["username"], _hash(user["password"]), user["role"])
        )
    conn.commit()
    conn.close()


def authenticate(username: str, password: str) -> dict | None:
    """Return user dict on success, None on failure."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, role FROM recruiters WHERE username = ? AND password = ?",
        (username.strip(), _hash(password))
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "username": row[1], "role": row[2]}
    return None


def add_recruiter(username: str, password: str, role: str = "Recruiter") -> bool:
    """Add a new recruiter account. Returns False if username taken."""
    init_db()
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO recruiters (username, password, role) VALUES (?, ?, ?)",
            (username.strip(), _hash(password), role)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def list_recruiters() -> list[dict]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT id, username, role FROM recruiters").fetchall()
    conn.close()
    return [{"id": r[0], "username": r[1], "role": r[2]} for r in rows]