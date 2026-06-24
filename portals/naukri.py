"""
🏢 Naukri Portal — Job search and apply automation.
Handles Naukri.com login, job searching, and application.
"""

import os
from typing import Optional

from dotenv import load_dotenv

from portals.base_portal import BasePortal
from utils.logger import setup_logger

logger = setup_logger("naukri")
load_dotenv()

# Naukri URL constants
NAUKRI_LOGIN_URL = "https://www.naukri.com/nlogin/login"
NAUKRI_JOBS_URL = "https://www.naukri.com/jobapi/v3/search"
NAUKRI_SEARCH_URL = "https://www.naukri.com"


class NaukriPortal(BasePortal):
    """Naukri.com job search and apply automation."""

    def __init__(self):
        super().__init__("naukri")
        self.email = os.getenv("NAUKRI_EMAIL", "")
        self.password = os.getenv("NAUKRI_PASSWORD", "")

    def login(self) -> bool:
        """Log into Naukri.com."""
        if not self.email or not self.password:
            logger.error("Naukri credentials not found in .env file")
            return False

        try:
            self._init_browser(headless=False)
            self.page.goto(NAUKRI_LOGIN_URL, timeout=30000)
            self._random_delay(2, 4)

            # Enter credentials
            self._human_type('input[placeholder*="Email"]', self.email)
            self._random_delay(0.5, 1.5)
            self._human_type('input[placeholder*="Password"], input[type="password"]', self.password)
            self._random_delay(0.5, 1.0)

            # Click login
            self.page.click('button[type="submit"], button:has-text("Login")')
            self._random_delay(3, 5)

            self._check_captcha()

            self.is_logged_in = True
            logger.info("✅ Naukri login successful")
            return True

        except Exception as e:
            logger.error(f"Naukri login failed: {e}")
            return False

    def search_jobs(
        self, keywords: str, location: str, **kwargs
    ) -> list[dict]:
        """Search for jobs on Naukri.com."""
        if not self.is_logged_in:
            logger.error("Not logged into Naukri")
            return []

        jobs = []
        try:
            search_url = (
                f"{NAUKRI_SEARCH_URL}/{keywords.replace(' ', '-')}-jobs-in-{location.lower()}"
            )
            self.page.goto(search_url, timeout=30000)
            self._random_delay(3, 5)
            self._scroll_page(3)

            job_cards = self.page.query_selector_all(
                ".srp-jobtuple-wrapper, .jobTupleHeader, article.jobTuple"
            )

            for card in job_cards[:20]:
                try:
                    title_el = card.query_selector(
                        ".title, a.title, .row1 a"
                    )
                    company_el = card.query_selector(
                        ".comp-name, .subTitle a, .row2 .comp-dtls-wrap a"
                    )
                    location_el = card.query_selector(
                        ".loc-wrap, .locWrap, .row2 .loc-wrap span"
                    )
                    link_el = card.query_selector("a.title, a")

                    job = {
                        "title": title_el.inner_text().strip() if title_el else "",
                        "company": company_el.inner_text().strip() if company_el else "",
                        "location": location_el.inner_text().strip() if location_el else location,
                        "url": link_el.get_attribute("href") if link_el else "",
                        "portal": "naukri",
                        "description": "",
                    }

                    if job["title"] and job["url"]:
                        jobs.append(job)

                except Exception as e:
                    logger.debug(f"Failed to parse Naukri job card: {e}")
                    continue

            logger.info(f"🔍 Found {len(jobs)} jobs on Naukri for '{keywords}'")

        except Exception as e:
            logger.error(f"Naukri search failed: {e}")

        return jobs

    def get_job_details(self, job_url: str) -> dict:
        """Get detailed job information from Naukri."""
        try:
            self.page.goto(job_url, timeout=30000)
            self._random_delay(2, 4)

            title = self.page.query_selector("h1, .jd-header-title")
            company = self.page.query_selector(
                ".jd-header-comp-name a, .comp-name"
            )
            description = self.page.query_selector(
                ".job-desc, .dang-inner-html, .jd-desc"
            )

            return {
                "title": title.inner_text().strip() if title else "",
                "company": company.inner_text().strip() if company else "",
                "description": description.inner_text().strip() if description else "",
                "url": job_url,
                "portal": "naukri",
            }
        except Exception as e:
            logger.error(f"Failed to get Naukri job details: {e}")
            return {}

    def apply(self, job: dict) -> bool:
        """Apply to a job on Naukri.com."""
        try:
            self.page.goto(job["url"], timeout=30000)
            self._random_delay(2, 4)

            # Look for Apply button
            apply_btn = self.page.query_selector(
                'button:has-text("Apply"), button:has-text("Apply on company site"), '
                '.apply-button, #apply-button'
            )

            if not apply_btn:
                logger.warning(f"No Apply button found for: {job['title']}")
                return False

            apply_btn.click()
            self._random_delay(2, 3)

            self._check_captcha()

            logger.info(f"✅ Applied on Naukri: {job['title']} @ {job['company']}")
            return True

        except Exception as e:
            logger.error(f"Failed to apply on Naukri: {e}")
            return False