"""
🔄 Deduplicator — Prevent duplicate job entries and applications.
Checks by URL and title+company combination.
"""

import sqlite3
from pathlib import Path

from utils.logger import setup_logger

logger = setup_logger("deduplicator")

DB_PATH = Path("data/jobs.db")


def _get_connection() -> sqlite3.Connection:
    """Get database connection."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def is_duplicate(job_url: str = "", title: str = "", company: str = "") -> bool:
    """
    Check if a job already exists in the database.

    Args:
        job_url: The job posting URL
        title: Job title (used with company for secondary check)
        company: Company name (used with title for secondary check)

    Returns:
        True if the job is a duplicate
    """
    if not DB_PATH.exists():
        return False

    conn = _get_connection()
    cursor = conn.cursor()

    try:
        # Check by URL first (most reliable)
        if job_url:
            cursor.execute("SELECT id FROM jobs WHERE url = ?", (job_url,))
            if cursor.fetchone():
                logger.debug(f"Duplicate found (URL): {job_url}")
                return True

        # Check by title + company combination
        if title and company:
            cursor.execute(
                "SELECT id FROM jobs WHERE title = ? AND company = ?",
                (title, company),
            )
            if cursor.fetchone():
                logger.debug(f"Duplicate found (title+company): {title} @ {company}")
                return True

        return False
    except sqlite3.Error as e:
        logger.error(f"Dedup check failed: {e}")
        return False
    finally:
        conn.close()


def mark_as_seen(job_url: str) -> None:
    """Mark a job URL as seen (even if not fully stored)."""
    logger.debug(f"Marked as seen: {job_url}")