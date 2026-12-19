import re
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

class LeadershipMember(BaseModel):
    """Information about a company leader or team member."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        description="Full name of the leadership or team member."
    )

    role: str = Field(
        description="Job title or position in the company."
    )

    linkedin_url: Optional[str] = Field(
        default=None,
        description="Public LinkedIn profile URL, if available."
    )

    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin_url(cls, value):
        if value is None:
            return value

        if not value.startswith(("http://", "https://")):
            raise ValueError("LinkedIn URL must be a valid HTTP URL.")

        if "linkedin.com/" not in value.lower():
            raise ValueError("URL must belong to LinkedIn.")

        return value


class CompanyIntelligence(BaseModel):
    """Structured intelligence extracted from a company website."""

    model_config = ConfigDict(extra="forbid")

    domain: str = Field(
        description="Company website domain."
    )

    company_overview: str = Field(
        description="A concise two-sentence explanation of what the company does."
    )

    target_audience: list[str] = Field(
        default_factory=list,
        description="Target customers and ideal customer profiles (ICP)."
    )

    contact_points: list[str] = Field(
        default_factory=list,
        description="Public company email addresses discovered on the website."
    )

    leadership: list[LeadershipMember] = Field(
        default_factory=list,
        description="Leadership and team members discovered on the website."
    )

    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Estimated confidence in the completeness and quality of extracted data."
    )

    sources: list[str] = Field(
        default_factory=list,
        description="Website URLs supporting the extracted information."
    )

    status: Literal[
        "pending",
        "success",
        "partial",
        "failed"
    ] = Field(
        default="pending",
        description="Overall extraction status."
    )

    error: Optional[str] = Field(
        default=None,
        description="Error details if extraction fails or is incomplete."
    )

    @field_validator("contact_points")
    @classmethod
    def validate_emails(cls, emails):
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        for email in emails:
            if not re.match(email_pattern, email):
                raise ValueError(
                    f"Invalid email address: {email}"
                )

        return emails

    @field_validator("domain")
    @classmethod
    def validate_domain(cls, value):
        value = value.strip().lower()

        if not value or " " in value:
            raise ValueError("Invalid company domain.")

        return value
