
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class UsageRecord:
    domain: str
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost: float = 0.0


class CostTracker:
    """
    Tracks token usage and estimated LLM API costs.
    """

    # Illustrative Gemini 2.5 Flash pricing in USD per million tokens.
    # Verify current pricing before relying on these estimates.
    INPUT_PRICE_PER_MILLION = 0.30
    OUTPUT_PRICE_PER_MILLION = 2.50

    def __init__(self):
        self.records: Dict[str, UsageRecord] = {}

    def add_usage(
        self,
        domain: str,
        input_tokens: int,
        output_tokens: int
    ):
        """Record token usage for a company."""

        input_tokens = max(0, input_tokens)
        output_tokens = max(0, output_tokens)

        input_cost = (
            input_tokens / 1_000_000
        ) * self.INPUT_PRICE_PER_MILLION

        output_cost = (
            output_tokens / 1_000_000
        ) * self.OUTPUT_PRICE_PER_MILLION

        total_cost = input_cost + output_cost

        if domain not in self.records:
            self.records[domain] = UsageRecord(domain=domain)

        record = self.records[domain]

        record.input_tokens += input_tokens
        record.output_tokens += output_tokens
        record.estimated_cost += total_cost

    def get_domain_usage(self, domain: str) -> dict:
        """Return usage for a particular domain."""

        record = self.records.get(domain)

        if not record:
            return {
                "domain": domain,
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "estimated_cost_usd": 0.0
            }

        return {
            "domain": record.domain,
            "input_tokens": record.input_tokens,
            "output_tokens": record.output_tokens,
            "total_tokens": (
                record.input_tokens + record.output_tokens
            ),
            "estimated_cost_usd": round(
                record.estimated_cost, 8
            )
        }

    def get_summary(self) -> dict:
        """Return overall API usage."""

        input_tokens = sum(
            r.input_tokens for r in self.records.values()
        )

        output_tokens = sum(
            r.output_tokens for r in self.records.values()
        )

        total_cost = sum(
            r.estimated_cost for r in self.records.values()
        )

        return {
            "total_input_tokens": input_tokens,
            "total_output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "total_estimated_cost_usd": round(total_cost, 8),
            "domains": {
                domain: self.get_domain_usage(domain)
                for domain in self.records
            }
        }


# Shared tracker instance
cost_tracker = CostTracker()
