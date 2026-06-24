"""
📋 Job Tracker — Application status management.
Track and manage the lifecycle of job applications.
"""

import csv
from enum import Enum
from pathlib import Path
from datetime import datetime
from typing import Optional

from core.database import (
    insert_application,
    get_applications,
    update_job_status,
    get_stats,
)
from utils.logger import setup_logger

logger = setup_logger("job_tracker")


class ApplicationStatus(Enum):
    """Application lifecycle statuses."""

    MATCHED = "matched"
    REVIEWING = "reviewing"
    APPLIED = "applied"
    VIEWED = "viewed"
    INTERVIEW = "interview"
    OFFERED = "offered"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class JobTracker:
    """Manages job application tracking and reporting."""

    def __init__(self):
        self.export_dir = Path("data/exports")
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def track_application(
        self,
        job_id: int,
        portal: str,
        cover_letter_path: str = "",
    ) -> int:
        """Track a new application."""
        app_id = insert_application(job_id, portal, cover_letter_path)
        logger.info(f"📝 Tracked application #{app_id} for job #{job_id}")
        return app_id

    def update_status(self, job_id: int, status: ApplicationStatus) -> None:
        """Update application status."""
        update_job_status(job_id, status.value)
        logger.info(f"🔄 Job #{job_id} → {status.value}")

    def get_summary(self) -> dict:
        """Get application summary statistics."""
        stats = get_stats()
        logger.info(f"📊 Stats: {stats}")
        return stats

    def export_to_csv(self, format_type: str = "csv") -> str:
        """Export all applications to CSV file."""
        applications = get_applications()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"applications_{timestamp}.csv"
        filepath = self.export_dir / filename

        if not applications:
            logger.warning("No applications to export")
            return str(filepath)

        fieldnames = applications[0].keys()

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(applications)

        logger.info(f"📁 Exported {len(applications)} applications to {filepath}")
        return str(filepath)