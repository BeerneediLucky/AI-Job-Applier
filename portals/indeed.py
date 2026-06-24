"""
🔵 Indeed Portal — Job search and apply automation.
Handles Indeed login, job searching, and application.
"""

import os
from typing import Optional

from dotenv import load_dotenv

from portals.base_portal import BasePortal
from utils.logger import setup_logger

logger = setup_logger("indeed")
load_dotenv()

# Indeed URL constants
INDEED_LOGIN_URL = "https://secure.indeed.com/auth"
INDEED_SEARCH_URL = "https://www.indeed.com/jobs"


class IndeedPortal(BasePortal):
    """Indeed job search and apply automation."""

    def __init__(self):
        super().__init__("indeed")
        self.email = os.getenv("INDEED_EMAIL", "")
        self.password = os.getenv("INDEED_PASSWORD", "")

    def login(self) -> bool:
        """Log into Indeed."""
        if not self.email or not self.password:
            logger.error("Indeed credentials not found in .env file")
            return False

        try:
            self._init_browser(headless=False)
            self.page.goto(INDEED_LOGIN_URL, timeout=30000)
            self._random_delay(2, 4)

            # Indeed login flow (email first, then password)
            email_input = self.page.query_selector(
                'input[type="email"], input[name="__email"]'
            )
            if email_input:
                self._human_type(
                    'input[type="email"], input[name="__email"]', self.email
                )
                self._random_delay(0.5, 1.0)

                # Click continue/next
                self.page.click(
                    'button[type="submit"], button:has-text("Continue")'
                )
                self._random_delay(2, 3)

            # Enter password
            pwd_input = self.page.query_selector('input[type="password"]')
            if pwd_input:
                self._human_type('input[type="password"]', self.password)
                self._random_delay(0.5, 1.0)
                self.page.click('button[type="submit"]')
                self._random_delay(3, 5)

            self._check_captcha()

            self.is_logged_in = True
            logger.info("✅ Indeed login successful")
            return True

        except Exception as e:
            logger.error(f"Indeed login failed: {e}")
            return False

    def search_jobs(
        self, keywords: str, location: str, **kwargs
    ) -> list[dict]:
        """Search for jobs on Indeed."""
        if not self.is_logged_in:
            logger.error("Not logged into Indeed")
            return []

        jobs = []
        try:
            search_url = f"{INDEED_SEARCH_URL}?q={keywords}&l={location}"
            self.page.goto(search_url, timeout=30000)
            self._random_delay(3, 5)
            self._scroll_page(3)

            job_cards = self.page.query_selector_all(
                ".job_seen_beacon, .resultContent, .jobsearch-ResultsList > li"
            )

            for card in job_cards[:20]:
                try:
                    title_el = card.query_selector(
                        ".jobTitle a, h2.jobTitle a, .jcs-JobTitle"
                    )
                    company_el = card.query_selector(
                        ".companyName, [data-testid='company-name']"
                    )
                    location_el = card.query_selector(
                        ".companyLocation, [data-testid='text-location']"
                    )

                    job_url = ""
                    if title_el:
                        href = title_el.get_attribute("href")
                        if href:
                            job_url = (
                                f"https://www.indeed.com{href}"
                                if href.startswith("/")
                                else href
                            )

                    job = {
                        "title": title_el.inner_text().strip() if title_el else "",
                        "company": company_el.inner_text().strip() if company_el else "",
                        "location": location_el.inner_text().strip() if location_el else location,
                        "url": job_url,
                        "portal": "indeed",
                        "description": "",
                    }

                    if job["title"] and job["url"]:
                        jobs.append(job)

                except Exception as e:
                    logger.debug(f"Failed to parse Indeed job card: {e}")
                    continue

            logger.info(f"🔍 Found {len(jobs)} jobs on Indeed for '{keywords}'")

        except Exception as e:
            logger.error(f"Indeed search failed: {e}")

        return jobs

    def get_job_details(self, job_url: str) -> dict:
        """Get detailed job information from Indeed."""
        try:
            self.page.goto(job_url, timeout=30000)
            self._random_delay(2, 4)

            title = self.page.query_selector("h1, .jobsearch-JobInfoHeader-title")
            company = self.page.query_selector(
                '[data-testid="inlineHeader-companyName"], .jobsearch-CompanyInfoContainer a'
            )
            description = self.page.query_selector(
                "#jobDescriptionText, .jobsearch-jobDescriptionText"
            )

            return {
                "title": title.inner_text().strip() if title else "",
                "company": company.inner_text().strip() if company else "",
                "description": description.inner_text().strip() if description else "",
                "url": job_url,
                "portal": "indeed",
            }
        except Exception as e:
            logger.error(f"Failed to get Indeed job details: {e}")
            return {}

    def apply(self, job: dict) -> bool:
        """Apply to a job on Indeed."""
        try:
            self.page.goto(job["url"], timeout=30000)
            self._random_delay(2, 4)

            # Look for Apply Now button
            apply_btn = self.page.query_selector(
                'button:has-text("Apply now"), button:has-text("Apply on company site"), '
                '#indeedApplyButton, .jobsearch-IndeedApplyButton-newDesign'
            )

            if not apply_btn:
                logger.warning(f"No Apply button found for: {job['title']}")
                return False

            apply_btn.click()
            self._random_delay(2, 3)

            self._check_captcha()

            # Handle Indeed's multi-step apply (simplified)
            max_steps = 5
            for step in range(max_steps):
                submit_btn = self.page.query_selector(
                    'button:has-text("Submit"), button:has-text("Submit your application")'
                )
                continue_btn = self.page.query_selector(
                    'button:has-text("Continue"), button:has-text("Next")'
                )

                if submit_btn:
                    submit_btn.click()
                    self._random_delay(2, 3)
                    logger.info(f"✅ Applied on Indeed: {job['title']} @ {job['company']}")
                    return True
                elif continue_btn:
                    continue_btn.click()
                    self._random_delay(1, 2)
                else:
                    break

            logger.warning(f"⚠️ Could not complete Indeed application: {job['title']}")
            return False

        except Exception as e:
            logger.error(f"Failed to apply on Indeed: {e}")
            return False