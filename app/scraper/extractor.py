import trafilatura

from app.utils.config import settings
from app.utils.logger import logger

class ContentExtractor:

    def extract_text(self, html: str, url: str = "") -> str:
        if not html:
            return ""

        try:
            extracted_text = trafilatura.extract(
                html,
                include_links=True,
                include_tables=True,
                favor_precision=True
            )

            if not extracted_text:
                logger.warning(
                    "Trafilatura could not extract content from %s",
                    url
                )
                return ""

            return extracted_text.strip()

        except Exception:
            logger.exception(
                "Content extraction failed for %s",
                url
            )
            return ""

    def extract_pages(self, pages: list[dict]) -> list[dict]:
        extracted_pages = []

        for page in pages:
            if not page.get("success"):
                continue

            text = self.extract_text(
                html=page.get("html", ""),
                url=page.get("url", "")
            )

            if not text:
                continue

            extracted_pages.append({
                "url": page["url"],
                "text": text
            })

        logger.info(
            "Extracted clean content from %s pages",
            len(extracted_pages)
        )

        return extracted_pages

    def combine_content(self, extracted_pages: list[dict]) -> str:
        sections = []

        for page in extracted_pages:
            sections.append(
                f"SOURCE URL: {page['url']}\n"
                f"CONTENT:\n{page['text']}"
            )

        combined_content = "\n\n".join(sections)

        max_length = settings.MAX_CONTENT_LENGTH

        if len(combined_content) > max_length:
            logger.warning(
                "Combined website content truncated from %s to %s characters",
                len(combined_content),
                max_length
            )

            combined_content = combined_content[:max_length]

        return combined_content


content_extractor = ContentExtractor()
