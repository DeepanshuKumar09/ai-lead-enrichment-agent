
from typing import Any, Optional, TypedDict


class LeadEnrichmentState(TypedDict):
    """
    Shared state for the Autonomous Lead Enrichment Agent.
    """

    # Company information
    domain: str

    # Website crawling
    discovered_urls: list[str]
    scraped_pages: list[dict[str, Any]]

    # Extracted website content
    website_content: str

    # AI extraction
    company_intelligence: Optional[dict[str, Any]]

    # Workflow control
    status: str
    error: Optional[str]
    retry_count: int

    # Execution metadata
    confidence_score: float
    input_tokens: int
    output_tokens: int

    # Source tracking
    sources: list[str]
