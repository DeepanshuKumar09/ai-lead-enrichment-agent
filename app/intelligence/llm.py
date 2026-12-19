from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import ValidationError

from app.intelligence.prompts import (
    SYSTEM_PROMPT,
    build_extraction_prompt
)
from app.intelligence.schemas import CompanyIntelligence
from app.utils.config import settings
from app.utils.logger import logger
from app.utils.cost_tracker import cost_tracker


class GeminiExtractor:

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is missing in .env")

        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0,
            max_retries=4,
            timeout=120
        )

        self.structured_llm = self.llm.with_structured_output(
            CompanyIntelligence,
            include_raw=True
        )

    def extract(
        self,
        domain: str,
        website_content: str,
        sources: list[str]
    ) -> CompanyIntelligence:

        try:
            user_prompt = build_extraction_prompt(
                domain=domain,
                website_content=website_content
            )

            response = self.structured_llm.invoke([
                ("system", SYSTEM_PROMPT),
                ("human", user_prompt)
            ])

            parsed_result = response.get("parsed")

            if parsed_result is None:
                raise ValueError(
                    f"Gemini returned invalid structured output: "
                    f"{response.get('parsing_error')}"
                )

            if not isinstance(parsed_result, CompanyIntelligence):
                parsed_result = CompanyIntelligence.model_validate(
                    parsed_result
                )

            # Keep only URLs actually collected by the crawler.
            parsed_result.sources = list(dict.fromkeys(sources))

            # Estimate token usage from model response metadata.
            raw_response = response.get("raw")
            usage = (
                raw_response.usage_metadata
                if raw_response and hasattr(raw_response, "usage_metadata")
                else {}
            )

            input_tokens = usage.get("input_tokens", 0) if usage else 0
            output_tokens = usage.get("output_tokens", 0) if usage else 0

            cost_tracker.add_usage(
                domain=domain,
                input_tokens=input_tokens,
                output_tokens=output_tokens
            )

            parsed_result.status = "success"
            parsed_result.error = None

            logger.info(
                "Gemini extraction completed for %s",
                domain
            )

            return parsed_result

        except (ValidationError, ValueError):
            logger.exception(
                "Structured extraction failed for %s",
                domain
            )
            raise

        except Exception:
            logger.exception(
                "Gemini API request failed for %s",
                domain
            )
            raise

gemini_extractor = GeminiExtractor
