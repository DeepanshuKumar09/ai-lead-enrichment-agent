
from unittest.mock import patch

from app.pipeline import enrich_company


def test_pipeline_handles_failed_company():
    with patch(
        "app.pipeline.lead_enrichment_graph.invoke",
        side_effect=Exception("Website unavailable")
    ):
        result = enrich_company("invalid-company.example")

    assert result["domain"] == "invalid-company.example"
    assert result["status"] == "failed"
    assert result["error"] == "Website unavailable"


def test_pipeline_returns_failed_result_without_crashing():
    with patch(
        "app.pipeline.lead_enrichment_graph.invoke",
        side_effect=TimeoutError("Request timed out")
    ):
        result = enrich_company("timeout-company.example")

    assert isinstance(result, dict)
    assert result["status"] == "failed"
    assert result["confidence_score"] == 0.0
    assert "Request timed out" in result["error"]


def test_pipeline_handles_empty_result():
    with patch(
        "app.pipeline.lead_enrichment_graph.invoke",
        return_value={
            "domain": "empty-company.example",
            "company_intelligence": None,
            "discovered_urls": [],
            "error": "No content found",
            "status": "failed",
        }
    ):
        result = enrich_company("empty-company.example")

    assert result["domain"] == "empty-company.example"
    assert result["status"] == "failed"
    assert result["error"] == "No content found"
    assert result["confidence_score"] == 0.0
