"""
🗃️ Database Module — SQLite ORM for job tracking.
Handles all database operations for jobs and applications.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional

from utils.logger import setup_logger

logger = setup_logger("database")

DB_PATH = Path("data/jobs.db")


def _get_connection() -> sqlite3.Connection:
    """Get a database connection with row factory."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def create_tables() -> None:
    """Create database tables if they don't exist."""
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT,
            portal TEXT NOT NULL,
            url TEXT UNIQUE NOT NULL,
            description TEXT,
            match_score REAL DEFAULT 0.0,
            status TEXT DEFAULT 'matched',
            applied_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            portal TEXT NOT NULL,
            status TEXT DEFAULT 'applied',
            cover_letter_path TEXT,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs (id)
        )
    """)

    conn.commit()
    conn.close()
    logger.info("✅ Database tables initialized")


def insert_job(job: dict) -> int:
    """Insert a new job into the database. Returns the job ID."""
    conn = _get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT OR IGNORE INTO jobs (title, company, location, portal, url, description, match_score, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                job.get("title", ""),
                job.get("company", ""),
                job.get("location", ""),
                job.get("portal", ""),
                job.get("url", ""),
                job.get("description", ""),
                job.get("match_score", 0.0),
                job.get("status", "matched"),
            ),
        )
        conn.commit()
        job_id = cursor.lastrowid
        logger.debug(f"Inserted job: {job.get('title')} (ID: {job_id})")
        return job_id
    except sqlite3.Error as e:
        logger.error(f"Failed to insert job: {e}")
        return -1
    finally:
        conn.close()


def get_jobs(
    status: Optional[str] = None,
    portal: Optional[str] = None,
    job_id: Optional[int] = None,
    min_score: Optional[float] = None,
) -> list[dict]:
    """Retrieve jobs with optional filters."""
    conn = _get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM jobs WHERE 1=1"
    params = []

    if status:
        query += " AND status = ?"
        params.append(status)
    if portal:
        query += " AND portal = ?"
        params.append(portal)
    if job_id:
        query += " AND id = ?"
        params.append(job_id)
    if min_score is not None:
        query += " AND match_score >= ?"
        params.append(min_score)

    query += " ORDER BY match_score DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def update_job_status(job_id: int, status: str) -> None:
    """Update the status of a job."""
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE jobs SET status = ?, applied_at = ? WHERE id = ?",
        (status, datetime.now().isoformat(), job_id),
    )
    conn.commit()
    conn.close()
    logger.debug(f"Updated job {job_id} status to: {status}")


def insert_application(job_id: int, portal: str, cover_letter_path: str = "") -> int:
    """Record a new application."""
    conn = _get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO applications (job_id, portal, cover_letter_path)
            VALUES (?, ?, ?)
        """,
            (job_id, portal, cover_letter_path),
        )
        conn.commit()
        app_id = cursor.lastrowid
        update_job_status(job_id, "applied")
        logger.info(f"📬 Application recorded (ID: {app_id})")
        return app_id
    except sqlite3.Error as e:
        logger.error(f"Failed to insert application: {e}")
        return -1
    finally:
        conn.close()


def get_applications() -> list[dict]:
    """Get all applications with job details."""
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT a.*, j.title, j.company, j.location, j.match_score, j.url
        FROM applications a
        JOIN jobs j ON a.job_id = j.id
        ORDER BY a.applied_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_stats() -> dict:
    """Get application statistics."""
    conn = _get_connection()
    cursor = conn.cursor()

    stats = {}

    cursor.execute("SELECT COUNT(*) FROM jobs")
    stats["total_jobs"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs WHERE status = 'matched'")
    stats["matched"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM jobs WHERE status = 'applied'")
    stats["applied"] = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(match_score) FROM jobs WHERE match_score > 0")
    result = cursor.fetchone()[0]
    stats["avg_match_score"] = round(result, 2) if result else 0.0

    cursor.execute(
        "SELECT portal, COUNT(*) as count FROM jobs GROUP BY portal"
    )
    stats["by_portal"] = {row[0]: row[1] for row in cursor.fetchall()}

    conn.close()
    return stats