"""
🔔 Notifications — Email alerts via Gmail SMTP.
Sends notifications for new jobs found and application status updates.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from dotenv import load_dotenv

from utils.logger import setup_logger

logger = setup_logger("notifications")
load_dotenv()


def send_email(subject: str, body: str, to_email: Optional[str] = None) -> bool:
    """
    Send an email notification via Gmail SMTP.

    Args:
        subject: Email subject line
        body: Email body content (HTML supported)
        to_email: Recipient email (defaults to NOTIFY_EMAIL in .env)

    Returns:
        True if email sent successfully
    """
    gmail_email = os.getenv("GMAIL_EMAIL")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    recipient = to_email or os.getenv("NOTIFY_EMAIL", gmail_email)

    if not gmail_email or not gmail_password:
        logger.warning("Gmail credentials not configured — skipping notification")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = gmail_email
        msg["To"] = recipient

        html_part = MIMEText(body, "html")
        msg.attach(html_part)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_email, gmail_password)
            server.sendmail(gmail_email, recipient, msg.as_string())

        logger.info(f"📧 Email sent: {subject}")
        return True

    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False


def notify_new_jobs(jobs: list[dict]) -> bool:
    """
    Send notification about newly found matching jobs.

    Args:
        jobs: List of job dicts to notify about

    Returns:
        True if notification sent
    """
    if not jobs:
        return False

    subject = f"🤖 AI Job Applier: {len(jobs)} New Matching Jobs Found!"

    rows = ""
    for job in jobs[:10]:  # Limit to top 10
        rows += f"""
        <tr>
            <td>{job.get('title', 'N/A')}</td>
            <td>{job.get('company', 'N/A')}</td>
            <td>{job.get('location', 'N/A')}</td>
            <td>{job.get('match_score', 0)}%</td>
            <td><a href="{job.get('url', '#')}">View</a></td>
        </tr>
        """

    body = f"""
    <html>
    <body>
        <h2>🎯 New Matching Jobs Found!</h2>
        <p>Found <strong>{len(jobs)}</strong> jobs matching your profile:</p>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr>
                <th>Title</th>
                <th>Company</th>
                <th>Location</th>
                <th>Match</th>
                <th>Link</th>
            </tr>
            {rows}
        </table>
        <p><em>— AI Job Applier Bot</em></p>
    </body>
    </html>
    """

    return send_email(subject, body)


def notify_application_status(job: dict, status: str) -> bool:
    """
    Send notification about application status change.

    Args:
        job: Job dict with details
        status: New status of the application

    Returns:
        True if notification sent
    """
    subject = f"📋 Application Update: {job.get('title', 'Job')} — {status.upper()}"

    body = f"""
    <html>
    <body>
        <h2>📋 Application Status Update</h2>
        <p><strong>Job:</strong> {job.get('title', 'N/A')}</p>
        <p><strong>Company:</strong> {job.get('company', 'N/A')}</p>
        <p><strong>Status:</strong> <span style="color:blue">{status.upper()}</span></p>
        <p><strong>Portal:</strong> {job.get('portal', 'N/A')}</p>
        <p><a href="{job.get('url', '#')}">View Job Posting</a></p>
        <p><em>— AI Job Applier Bot</em></p>
    </body>
    </html>
    """

    return send_email(subject, body)