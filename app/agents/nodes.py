from app.scraper.crawler import website_crawler
from app.scraper.extractor import content_extractor
from app.intelligence.llm import gemini_extractor
from app.utils.logger import logger

def crawl_node(state: dict) -> dict:
    """Discover and crawl relevant company pages."""

    domain = state["domain"]

    logger.info("Starting crawling node for %s", domain)

    try:
        pages = website_crawler.crawl(domain)

        if not pages:
            return {
                "scraped_pages": [],
                "discovered_urls": [],
                "status": "failed",
                "error": "No website pages could be collected."
            }

        return {
            "scraped_pages": pages,
            "discovered_urls": [
                page["url"] for page in pages
            ],
            "status": "processing",
            "error": None
        }

    except Exception as exc:
        logger.exception("Crawling node failed for %s", domain)

        return {
            "status": "failed",
            "error": str(exc)
        }

def extraction_node(state: dict) -> dict:
    """Convert crawled HTML into clean website text."""

    domain = state["domain"]

    logger.info("Starting extraction node for %s", domain)

    try:
        extracted_pages = content_extractor.extract_pages(
            state.get("scraped_pages", [])
        )

        combined_content = content_extractor.combine_content(
            extracted_pages
        )

        if not combined_content.strip():
            return {
                "website_content": "",
                "status": "failed",
                "error": "No readable website content was extracted."
            }

        return {
            "website_content": combined_content,
            "discovered_urls": [
                page["url"] for page in extracted_pages
            ],
            "status": "processing",
            "error": None
        }

    except Exception as exc:
        logger.exception("Extraction node failed for %s", domain)

        return {
            "status": "failed",
            "error": str(exc)
        }

def intelligence_node(state: dict) -> dict:
    """Generate structured company intelligence using Gemini."""

    domain = state["domain"]

    logger.info("Starting intelligence node for %s", domain)

    try:
        result = gemini_extractor().extract(
            domain=domain,
            website_content=state["website_content"],
            sources=state.get("discovered_urls", [])
        )

        return {
            "company_intelligence": result.model_dump(),
            "confidence_score": result.confidence_score,
            "status": "success",
            "error": None
        }

    except Exception as exc:
        logger.exception(
            "Intelligence generation failed for %s",
            domain
        )

        return {
            "status": "failed",
            "error": str(exc)
        }
