from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

from app.scraper.browser import BrowserManager
from app.utils.config import settings
from app.utils.logger import logger


IMPORTANT_KEYWORDS = [
    "about",
    "company",
    "leadership",
    "team",
    "people",
    "contact",
    "pricing",
    "who-we-are",
    "our-story",
]

PRIORITY_KEYWORDS = {
    "about": 10,
    "company": 9,
    "leadership": 8,
    "team": 7,
    "people": 6,
    "contact": 5,
    "pricing": 4,
    "who-we-are": 3,
    "our-story": 2,
}


class WebsiteCrawler:

    def __init__(self):
        self.max_pages = settings.MAX_PAGES_PER_DOMAIN

    def normalize_domain(self, domain: str) -> str:
        domain = domain.strip().lower()

        if not domain.startswith(("http://", "https://")):
            domain = "https://" + domain

        return domain.rstrip("/")

    def is_same_domain(self, base_url: str, target_url: str) -> bool:
        base_domain = (
            urlparse(base_url)
            .netloc.lower()
            .removeprefix("www.")
        )

        target_domain = (
            urlparse(target_url)
            .netloc.lower()
            .removeprefix("www.")
        )

        return base_domain == target_domain

    def discover_links(self, html: str, base_url: str) -> list[str]:
        soup = BeautifulSoup(html, "html.parser")
        discovered = set()

        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()

            if not href or href.startswith(
                ("#", "mailto:", "tel:", "javascript:")
            ):
                continue

            absolute_url = urljoin(base_url, href).split("#")[0]
            parsed = urlparse(absolute_url)

            if parsed.scheme not in ("http", "https"):
                continue

            if not self.is_same_domain(base_url, absolute_url):
                continue

            if parsed.path.lower().endswith(
                (
                    ".pdf",
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".svg",
                    ".zip",
                )
            ):
                continue

            discovered.add(absolute_url.rstrip("/"))

        return list(discovered)

    def rank_links(self, links: list[str]) -> list[str]:

        def score(url):
            path = urlparse(url).path.lower()

            return max(
                (
                    priority
                    for keyword, priority in PRIORITY_KEYWORDS.items()
                    if keyword in path
                ),
                default=0,
            )

        return sorted(
            links,
            key=lambda url: (-score(url), url)
        )

    def crawl(self, domain: str) -> list[dict]:
        base_url = self.normalize_domain(domain)

        pages = []
        visited = set()

        try:
            with BrowserManager() as browser:

                # Crawl homepage first.
                homepage = browser.fetch_page(base_url)
                visited.add(base_url)

                if homepage["success"]:
                    pages.append(homepage)

                    # Discover internal links.
                    links = self.discover_links(
                        homepage["html"],
                        base_url
                    )

                    # Prioritize important company pages.
                    prioritized_links = self.rank_links(links)

                    for url in prioritized_links:

                        if len(pages) >= self.max_pages:
                            break

                        if url in visited:
                            continue

                        visited.add(url)

                        page_result = browser.fetch_page(url)

                        if page_result["success"]:
                            pages.append(page_result)

                else:
                    logger.warning(
                        "Homepage could not be crawled: %s",
                        base_url
                    )

        except Exception:
            logger.exception(
                "Crawler failed for domain %s",
                domain
            )

        logger.info(
            "Crawling completed for %s. Pages collected: %s",
            domain,
            len(pages)
        )

        return pages


website_crawler = WebsiteCrawler()
