from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)

from app.utils.config import settings
from app.utils.logger import logger

class BrowserManager:
    """Manages Chromium browser automation using Playwright."""

    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None

    def start(self):
        """Initialize Chromium browser."""

        try:
            self.playwright = sync_playwright().start()

            self.browser = self.playwright.chromium.launch(
                headless=settings.BROWSER_HEADLESS
            )

            self.context = self.browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
                viewport={"width": 1366, "height": 768}
            )

            logger.info("Chromium browser initialized successfully")

            return self

        except Exception:
            logger.exception("Failed to initialize Chromium")
            self.close()
            raise

    def fetch_page(self, url: str) -> dict:
        """
        Navigate to a URL and retrieve rendered page content.
        """

        page = None

        try:
            page = self.context.new_page()

            page.set_default_timeout(
                settings.BROWSER_TIMEOUT
            )

            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=settings.BROWSER_TIMEOUT
            )

            # Allow common asynchronous content to render.
            page.wait_for_timeout(1500)

            status_code = (
                response.status if response else None
            )

            if status_code is not None and status_code >= 400:
                logger.warning(
                    "HTTP %s received for %s",
                    status_code,
                    url
                )

                return {
                    "url": url,
                    "status_code": status_code,
                    "html": "",
                    "success": False,
                    "error": f"HTTP {status_code}"
                }

            html = page.content()

            logger.info("Successfully fetched %s", url)

            return {
                "url": url,
                "status_code": status_code,
                "html": html,
                "success": True,
                "error": None
            }

        except PlaywrightTimeoutError:
            logger.warning("Timeout while loading %s", url)

            return {
                "url": url,
                "status_code": None,
                "html": "",
                "success": False,
                "error": "Page navigation timed out"
            }

        except Exception as exc:
            logger.exception("Failed to fetch %s", url)

            return {
                "url": url,
                "status_code": None,
                "html": "",
                "success": False,
                "error": str(exc)
            }

        finally:
            if page:
                page.close()

    def close(self):
        """Close browser resources safely."""

        try:
            if self.context:
                self.context.close()

            if self.browser:
                self.browser.close()

            if self.playwright:
                self.playwright.stop()

            logger.info("Browser resources closed")

        except Exception:
            logger.exception("Error while closing browser")

        finally:
            self.context = None
            self.browser = None
            self.playwright = None

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False
