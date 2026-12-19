from app.agents.graph import lead_enrichment_graph
from app.utils.logger import logger


def enrich_company(domain: str) -> dict:
    """Run the complete lead enrichment workflow for one company."""

    logger.info("=" * 50)
    logger.info("Starting enrichment for %s", domain)

    initial_state = {
        "domain": domain,
        "discovered_urls": [],
        "scraped_pages": [],
        "website_content": "",
        "company_intelligence": None,
        "status": "processing",
        "error": None,
        "retry_count": 0,
        "confidence_score": 0.0,
        "input_tokens": 0,
        "output_tokens": 0,
        "sources": []
    }

    try:
        final_state = lead_enrichment_graph.invoke(initial_state)

        result = final_state.get("company_intelligence")

        if result:
            logger.info("Enrichment successful for %s", domain)
            return result

        logger.warning("Enrichment failed for %s", domain)

        return {
            "domain": domain,
            "company_overview": "",
            "target_audience": [],
            "contact_points": [],
            "leadership": [],
            "confidence_score": 0.0,
            "sources": final_state.get("discovered_urls", []),
            "status": "failed",
            "error": final_state.get("error") or "Enrichment failed."
        }

    except Exception as exc:
        logger.exception("Pipeline failed for %s", domain)

        return {
            "domain": domain,
            "company_overview": "",
            "target_audience": [],
            "contact_points": [],
            "leadership": [],
            "confidence_score": 0.0,
            "sources": [],
            "status": "failed",
            "error": str(exc)
        }
