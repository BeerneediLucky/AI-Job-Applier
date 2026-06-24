"""
🌐 Base Portal — Abstract base class for all job portal integrations.
Provides common functionality: rate limiting, anti-ban, browser management.
"""

import random
import time
from abc import ABC, abstractmethod
from typing import Optional

from utils.browser import create_browser, create_page, close_browser
from utils.logger import setup_logger

logger = setup_logger("portal")


class BasePortal(ABC):
    """Abstract base class for job portal scrapers and appliers."""

    def __init__(self, portal_name: str):
        """
        Initialize the portal.

        Args:
            portal_name: Name of the portal (e.g., 'linkedin', 'naukri')
        """
        self.portal_name = portal_name
        self.browser = None
        self.page = None
        self.is_logged_in = False

    @abstractmethod
    def login(self) -> bool:
        """Log into the portal. Returns True if successful."""
        pass

    @abstractmethod
    def search_jobs(
        self, keywords: str, location: str, **kwargs
    ) -> list[dict]:
        """
        Search for jobs on the portal.

        Args:
            keywords: Job title or keywords to search
            location: Location to search in

        Returns:
            List of job dicts with keys: title, company, location, url, description, portal
        """
        pass

    @abstractmethod
    def get_job_details(self, job_url: str) -> dict:
        """
        Get detailed job information from a job URL.

        Args:
            job_url: URL of the job posting

        Returns:
            Dict with full job details including description
        """
        pass

    @abstractmethod
    def apply(self, job: dict) -> bool:
        """
        Apply to a specific job.

        Args:
            job: Job dict with required info

        Returns:
            True if application was successful
        """
        pass

    def logout(self) -> None:
        """Log out and close the browser."""
        try:
            if self.browser:
                close_browser(self.browser)
                self.browser = None
                self.page = None
                self.is_logged_in = False
                logger.info(f"👋 Logged out of {self.portal_name}")
        except Exception as e:
            logger.error(f"Error during logout: {e}")

    def _init_browser(self, headless: bool = False) -> None:
        """Initialize the browser and page."""
        self.browser = create_browser(headless=headless)
        self.page = create_page(self.browser)
        logger.info(f"🌐 Browser initialized for {self.portal_name}")

    def _random_delay(
        self, min_seconds: float = 2.0, max_seconds: float = 6.0
    ) -> None:
        """
        Add a random delay to mimic human behavior.

        Args:
            min_seconds: Minimum delay in seconds
            max_seconds: Maximum delay in seconds
        """
        delay = random.uniform(min_seconds, max_seconds)
        logger.debug(f"⏳ Waiting {delay:.1f}s...")
        time.sleep(delay)

    def _human_type(self, selector: str, text: str) -> None:
        """
        Type text with random delays between keystrokes (human-like).

        Args:
            selector: CSS selector of the input field
            text: Text to type
        """
        if self.page:
            self.page.click(selector)
            for char in text:
                self.page.type(selector, char, delay=random.randint(50, 150))

    def _scroll_page(self, times: int = 3) -> None:
        """Scroll the page to load more content."""
        if self.page:
            for _ in range(times):
                self.page.evaluate("window.scrollBy(0, window.innerHeight)")
                self._random_delay(1.0, 2.5)

    def _check_captcha(self) -> bool:
        """
        Check if a CAPTCHA is present on the page.

        Returns:
            True if CAPTCHA detected
        """
        if not self.page:
            return False

        captcha_indicators = [
            "captcha",
            "recaptcha",
            "hcaptcha",
            "challenge",
            "verify you are human",
            "security check",
        ]

        page_content = self.page.content().lower()

        for indicator in captcha_indicators:
            if indicator in page_content:
                logger.warning(
                    f"🛑 CAPTCHA detected on {self.portal_name}! "
                    "Please solve it manually."
                )
                input("Press Enter after solving the CAPTCHA...")
                return True

        return False