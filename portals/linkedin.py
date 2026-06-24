"""
💼 LinkedIn Portal — Job search and Easy Apply automation.
Handles LinkedIn login, job searching, and application submission.
"""

import os
from typing import Optional

from dotenv import load_dotenv

from portals.base_portal import BasePortal
from utils.logger import setup_logger

logger = setup_logger("linkedin")
load_dotenv()

# LinkedIn URL constants
LINKEDIN_LOGIN_URL = "https://www.linkedin.com/login"
LINKEDIN_JOBS_URL = "https://www.linkedin.com/jobs/search/"


class LinkedInPortal(BasePortal):
    """LinkedIn job search and Easy Apply automation."""

    def __init__(self):
        super().__init__("linkedin")
        self.email = os.getenv("LINKEDIN_EMAIL", "")
        self.password = os.getenv("LINKEDIN_PASSWORD", "")

    def login(self) -> bool:
        """Log into LinkedIn."""
        if not self.email or not self.password:
            logger.error("LinkedIn credentials not found in .env file")
            return False

        try:
            self._init_browser(headless=False)
            self.page.goto(LINKEDIN_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
            self._random_delay(3, 5)

            # Wait for login form to appear (element may be behind overlay)
            self.page.wait_for_selector('input[autocomplete="username"]', state="attached", timeout=30000)
            self._random_delay(1, 2)

            # Dismiss any overlay popups (e.g., Google Sign-in prompt)
            try:
                self.page.keyboard.press("Escape")
                self._random_delay(1, 2)
            except Exception:
                pass

            # Focus and fill email using dispatchEvent with native setter for React compatibility
            self.page.evaluate(
                """(creds) => {
                    function setNativeValue(element, value) {
                        const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
                            window.HTMLInputElement.prototype, 'value'
                        ).set;
                        nativeInputValueSetter.call(element, value);
                        element.dispatchEvent(new Event('input', { bubbles: true }));
                        element.dispatchEvent(new Event('change', { bubbles: true }));
                    }
                    const emailInput = document.querySelector('input[autocomplete="username"]');
                    const passInput = document.querySelector('input[autocomplete="current-password"]');
                    if (emailInput) {
                        emailInput.focus();
                        setNativeValue(emailInput, creds.email);
                    }
                    if (passInput) {
                        passInput.focus();
                        setNativeValue(passInput, creds.password);
                    }
                }""",
                {"email": self.email, "password": self.password},
            )
            self._random_delay(1, 2)

            # Click the Sign in button - use Playwright locator with force since overlay might interfere
            try:
                self.page.locator('button:has-text("Sign in")').first.click(force=True)
            except Exception:
                # Fallback to JS click
                self.page.evaluate("""
                    () => {
                        const buttons = document.querySelectorAll('button');
                        for (const btn of buttons) {
                            if (btn.textContent.trim() === 'Sign in') {
                                btn.click();
                                break;
                            }
                        }
                    }
                """)
            self._random_delay(5, 8)

            # Wait for navigation after login
            try:
                self.page.wait_for_url("**/feed**", timeout=15000)
            except Exception:
                pass

            # Check for CAPTCHA
            self._check_captcha()

            # Handle checkpoint/security challenge
            current_url = self.page.url
            if "checkpoint" in current_url or "challenge" in current_url:
                logger.warning(
                    "🛑 LinkedIn security checkpoint detected! "
                    "Please complete the verification in the browser."
                )
                input("Press Enter after completing the security verification...")
                self._random_delay(2, 3)
                current_url = self.page.url

            # Verify login success
            logger.info(f"🔗 Post-login URL: {current_url}")

            if "feed" in current_url or "mynetwork" in current_url or "jobs" in current_url:
                self.is_logged_in = True
                logger.info("✅ LinkedIn login successful")
                return True
            elif "login" not in current_url and "checkpoint" not in current_url:
                # May have landed on some other authenticated page
                self.is_logged_in = True
                logger.info("✅ LinkedIn login appears successful")
                return True
            else:
                logger.warning(f"⚠️ LinkedIn login may have failed — URL: {current_url}")
                return False

        except Exception as e:
            logger.error(f"LinkedIn login failed: {e}")
            if self.page:
                try:
                    self.page.screenshot(path="debug_login_fail.png")
                    logger.info("📸 Debug screenshot saved: debug_login_fail.png")
                except Exception:
                    pass
            return False

    def search_jobs(
        self, keywords: str, location: str, **kwargs
    ) -> list[dict]:
        """Search for jobs on LinkedIn."""
        if not self.is_logged_in:
            logger.error("Not logged into LinkedIn")
            return []

        jobs = []
        try:
            # Navigate to jobs search
            search_url = (
                f"{LINKEDIN_JOBS_URL}?keywords={keywords}&location={location}"
                f"&f_AL=true"  # Easy Apply filter
            )
            self.page.goto(search_url, timeout=30000)
            self._random_delay(3, 5)
            self._scroll_page(3)

            # Extract job cards
            job_cards = self.page.query_selector_all(
                ".job-card-container, .jobs-search-results__list-item"
            )

            for card in job_cards[:20]:  # Limit to 20 per search
                try:
                    title_el = card.query_selector(
                        ".job-card-list__title, .job-card-container__link"
                    )
                    company_el = card.query_selector(
                        ".job-card-container__primary-description, "
                        ".job-card-container__company-name"
                    )
                    location_el = card.query_selector(
                        ".job-card-container__metadata-item"
                    )
                    link_el = card.query_selector("a")

                    job = {
                        "title": title_el.inner_text().strip() if title_el else "",
                        "company": company_el.inner_text().strip() if company_el else "",
                        "location": location_el.inner_text().strip() if location_el else location,
                        "url": link_el.get_attribute("href") if link_el else "",
                        "portal": "linkedin",
                        "description": "",
                    }

                    if job["title"] and job["url"]:
                        # Get full job description
                        card.click()
                        self._random_delay(2, 3)
                        desc_el = self.page.query_selector(
                            ".jobs-description__content, .jobs-box__html-content"
                        )
                        if desc_el:
                            job["description"] = desc_el.inner_text().strip()

                        jobs.append(job)

                except Exception as e:
                    logger.debug(f"Failed to parse job card: {e}")
                    continue

            logger.info(f"🔍 Found {len(jobs)} jobs on LinkedIn for '{keywords}'")

        except Exception as e:
            logger.error(f"LinkedIn search failed: {e}")

        return jobs

    def get_job_details(self, job_url: str) -> dict:
        """Get detailed job information from LinkedIn."""
        try:
            self.page.goto(job_url, timeout=30000)
            self._random_delay(2, 4)

            title = self.page.query_selector("h1")
            company = self.page.query_selector(
                ".jobs-unified-top-card__company-name"
            )
            description = self.page.query_selector(
                ".jobs-description__content"
            )

            return {
                "title": title.inner_text().strip() if title else "",
                "company": company.inner_text().strip() if company else "",
                "description": description.inner_text().strip() if description else "",
                "url": job_url,
                "portal": "linkedin",
            }
        except Exception as e:
            logger.error(f"Failed to get job details: {e}")
            return {}

    def apply(self, job: dict) -> bool:
        """Apply to a job using LinkedIn Easy Apply."""
        try:
            self.page.goto(job["url"], timeout=30000)
            self._random_delay(2, 4)

            # Look for Easy Apply button
            easy_apply_btn = self.page.query_selector(
                'button.jobs-apply-button, button:has-text("Easy Apply")'
            )

            if not easy_apply_btn:
                logger.warning(f"No Easy Apply button found for: {job['title']}")
                return False

            easy_apply_btn.click()
            self._random_delay(2, 3)

            # Check for CAPTCHA
            self._check_captcha()

            # Handle multi-step application (simplified)
            max_steps = 5
            for step in range(max_steps):
                # Look for Next or Submit button
                submit_btn = self.page.query_selector(
                    'button:has-text("Submit application"), '
                    'button:has-text("Submit")'
                )
                next_btn = self.page.query_selector(
                    'button:has-text("Next"), button:has-text("Continue")'
                )

                if submit_btn:
                    submit_btn.click()
                    self._random_delay(2, 3)
                    logger.info(f"✅ Applied to: {job['title']} @ {job['company']}")
                    return True
                elif next_btn:
                    next_btn.click()
                    self._random_delay(1, 2)
                else:
                    break

            logger.warning(f"⚠️ Could not complete application for: {job['title']}")
            return False

        except Exception as e:
            logger.error(f"Failed to apply on LinkedIn: {e}")
            return False