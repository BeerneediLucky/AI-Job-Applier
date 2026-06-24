"""
🌐 Browser Utils — Playwright browser setup with anti-detection.
Provides shared browser instances for all portal modules.
"""

import random
from typing import Optional

from utils.logger import setup_logger

logger = setup_logger("browser")

# Random user agents to rotate
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
]

# Random viewport sizes
VIEWPORTS = [
    {"width": 1920, "height": 1080},
    {"width": 1366, "height": 768},
    {"width": 1536, "height": 864},
    {"width": 1440, "height": 900},
    {"width": 1280, "height": 720},
]


def create_browser(headless: bool = False):
    """
    Create a Playwright browser instance with anti-detection measures.

    Args:
        headless: Run browser in headless mode (invisible)

    Returns:
        Playwright Browser instance
    """
    try:
        from playwright.sync_api import sync_playwright

        playwright = sync_playwright().start()

        browser = playwright.chromium.launch(
            headless=headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--window-size=1920,1080",
            ],
        )

        logger.info(f"🌐 Browser created (headless={headless})")
        return browser

    except ImportError:
        logger.error(
            "Playwright not installed. Run:\n"
            "  pip install playwright\n"
            "  playwright install chromium"
        )
        raise
    except Exception as e:
        logger.error(f"Failed to create browser: {e}")
        raise


def create_page(browser):
    """
    Create a new browser page with randomized fingerprint.

    Args:
        browser: Playwright Browser instance

    Returns:
        Playwright Page instance
    """
    viewport = random.choice(VIEWPORTS)
    user_agent = random.choice(USER_AGENTS)

    context = browser.new_context(
        viewport=viewport,
        user_agent=user_agent,
        locale="en-US",
        timezone_id="Asia/Kolkata",
        java_script_enabled=True,
        ignore_https_errors=True,
    )

    # Mask webdriver detection
    page = context.new_page()
    page.add_init_script("""
        // Hide webdriver flag
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });

        // Fake languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en', 'hi']
        });

        // Fake plugins (Chrome normally has plugins)
        Object.defineProperty(navigator, 'plugins', {
            get: () => [
                { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer' },
                { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai' },
                { name: 'Native Client', filename: 'internal-nacl-plugin' }
            ]
        });

        // Fake permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
            Promise.resolve({ state: Notification.permission }) :
            originalQuery(parameters)
        );

        // Fake chrome runtime
        window.chrome = {
            runtime: {},
            loadTimes: function() { return {}; },
            csi: function() { return {}; },
            app: { isInstalled: false }
        };

        // Fake WebGL vendor and renderer
        const getParameter = WebGLRenderingContext.prototype.getParameter;
        WebGLRenderingContext.prototype.getParameter = function(parameter) {
            if (parameter === 37445) return 'Intel Inc.';
            if (parameter === 37446) return 'Intel Iris OpenGL Engine';
            return getParameter.call(this, parameter);
        };
    """)

    logger.info(
        f"📄 Page created — viewport={viewport['width']}x{viewport['height']}, "
        f"UA={user_agent[:50]}..."
    )
    return page


def close_browser(browser) -> None:
    """
    Close the browser instance and clean up resources.

    Args:
        browser: Playwright Browser instance to close
    """
    try:
        if browser:
            browser.close()
            logger.info("🌐 Browser closed")
    except Exception as e:
        logger.error(f"Error closing browser: {e}")


def random_delay(page, min_ms: int = 500, max_ms: int = 2000) -> None:
    """
    Wait a random time to simulate human behavior.

    Args:
        page: Playwright Page instance
        min_ms: Minimum delay in milliseconds
        max_ms: Maximum delay in milliseconds
    """
    delay = random.randint(min_ms, max_ms)
    page.wait_for_timeout(delay)


def safe_click(page, selector: str, timeout: int = 10000) -> bool:
    """
    Safely click an element, waiting for it to be visible first.

    Args:
        page: Playwright Page instance
        selector: CSS selector of the element to click
        timeout: Max wait time in milliseconds

    Returns:
        True if click was successful, False otherwise
    """
    try:
        page.wait_for_selector(selector, state="visible", timeout=timeout)
        page.click(selector)
        return True
    except Exception as e:
        logger.warning(f"Could not click '{selector}': {e}")
        return False


def safe_fill(page, selector: str, value: str, timeout: int = 10000) -> bool:
    """
    Safely fill an input field, waiting for it to be visible first.

    Args:
        page: Playwright Page instance
        selector: CSS selector of the input field
        value: Text to fill in
        timeout: Max wait time in milliseconds

    Returns:
        True if fill was successful, False otherwise
    """
    try:
        page.wait_for_selector(selector, state="visible", timeout=timeout)
        page.fill(selector, value)
        return True
    except Exception as e:
        logger.warning(f"Could not fill '{selector}': {e}")
        return False


def wait_for_navigation(page, timeout: int = 30000) -> bool:
    """
    Wait for page navigation to complete.

    Args:
        page: Playwright Page instance
        timeout: Max wait time in milliseconds

    Returns:
        True if navigation completed, False on timeout
    """
    try:
        page.wait_for_load_state("networkidle", timeout=timeout)
        return True
    except Exception as e:
        logger.warning(f"Navigation timeout: {e}")
        return False


def take_screenshot(page, path: str = "screenshot.png") -> Optional[str]:
    """
    Take a screenshot of the current page (useful for debugging).

    Args:
        page: Playwright Page instance
        path: File path to save the screenshot

    Returns:
        Path to the saved screenshot, or None on failure
    """
    try:
        page.screenshot(path=path, full_page=True)
        logger.info(f"📸 Screenshot saved: {path}")
        return path
    except Exception as e:
        logger.error(f"Screenshot failed: {e}")
        return None