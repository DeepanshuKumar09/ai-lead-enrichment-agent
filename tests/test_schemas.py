
import pytest
from pydantic import ValidationError

from app.intelligence.schemas import (
    CompanyIntelligence,
    LeadershipMember,
)


def valid_company_data():
    return {
        "domain": "postman.com",
        "company_overview": (
            "Postman is an API development and testing platform. "
            "It helps developers build, test, and manage APIs."
        ),
        "target_audience": ["Developers", "QA Engineers"],
        "contact_points": ["support@example.com"],
        "leadership": [
            {
                "name": "John Doe",
                "role": "CEO",
                "linkedin_url": "https://www.linkedin.com/in/johndoe",
            }
        ],
        "confidence_score": 0.95,
        "sources": ["https://postman.com"],
        "status": "success",
        "error": None,
    }


def test_valid_company_data():
    company = CompanyIntelligence(**valid_company_data())

    assert company.domain == "postman.com"
    assert company.confidence_score == 0.95
    assert company.status == "success"


def test_domain_normalization():
    data = valid_company_data()
    data["domain"] = "  POSTMAN.COM  "

    company = CompanyIntelligence(**data)

    assert company.domain == "postman.com"


def test_invalid_email_rejected():
    data = valid_company_data()
    data["contact_points"] = ["invalid-email"]

    with pytest.raises(ValidationError):
        CompanyIntelligence(**data)


def test_confidence_score_above_range_rejected():
    data = valid_company_data()
    data["confidence_score"] = 1.5

    with pytest.raises(ValidationError):
        CompanyIntelligence(**data)


def test_confidence_score_below_range_rejected():
    data = valid_company_data()
    data["confidence_score"] = -0.1

    with pytest.raises(ValidationError):
        CompanyIntelligence(**data)


def test_invalid_linkedin_url_rejected():
    with pytest.raises(ValidationError):
        LeadershipMember(
            name="John Doe",
            role="CEO",
            linkedin_url="https://example.com/johndoe",
        )


def test_missing_optional_fields():
    company = CompanyIntelligence(
        domain="example.com",
        company_overview="Example company overview.",
        confidence_score=0.5,
    )

    assert company.target_audience == []
    assert company.contact_points == []
    assert company.leadership == []


def test_invalid_domain_rejected():
    data = valid_company_data()
    data["domain"] = "invalid domain"

    with pytest.raises(ValidationError):
        CompanyIntelligence(**data)
