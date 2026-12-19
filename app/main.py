import json

from app.pipeline import enrich_company
from app.utils.config import settings
from app.utils.logger import logger
from app.utils.cost_tracker import cost_tracker


COMPANY_DOMAINS = [
    "postman.com",
    "supabase.com",
    "vapi.ai"
]


def load_existing_data():
    """Load previous results so successful companies can be skipped."""

    if not settings.OUTPUT_FILE.exists():
        return {}, {}

    try:
        with open(settings.OUTPUT_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        results = {
            item["domain"]: item
            for item in data.get("results", [])
            if isinstance(item, dict) and item.get("domain")
        }

        previous_costs = data.get("cost_summary", {})

        return results, previous_costs

    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Could not load previous output: %s", exc)
        return {}, {}


def merge_cost_summaries(previous: dict, current: dict) -> dict:
    """Preserve previous costs and add costs from the current run."""

    domains = {}

    previous_domains = previous.get("domains", {})
    current_domains = current.get("domains", {})

    for domain in set(previous_domains) | set(current_domains):
        old = previous_domains.get(domain, {})
        new = current_domains.get(domain, {})

        input_tokens = old.get("input_tokens", 0) + new.get("input_tokens", 0)
        output_tokens = old.get("output_tokens", 0) + new.get("output_tokens", 0)

        domains[domain] = {
            "domain": domain,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "estimated_cost_usd": round(
                old.get("estimated_cost_usd", 0.0)
                + new.get("estimated_cost_usd", 0.0),
                8
            )
        }

    total_input = sum(item["input_tokens"] for item in domains.values())
    total_output = sum(item["output_tokens"] for item in domains.values())
    total_cost = sum(
        item["estimated_cost_usd"] for item in domains.values()
    )

    return {
        "total_input_tokens": total_input,
        "total_output_tokens": total_output,
        "total_tokens": total_input + total_output,
        "total_estimated_cost_usd": round(total_cost, 8),
        "domains": domains
    }


def save_results(results: list[dict], cost_summary: dict):
    """Save results and cumulative cost information."""

    settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_data = {
        "results": results,
        "cost_summary": cost_summary
    }

    with open(settings.OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output_data, file, indent=4, ensure_ascii=False)

    logger.info("Results saved to %s", settings.OUTPUT_FILE)


def main():
    """Run or resume lead enrichment for all configured companies."""

    settings.validate()

    logger.info("Starting Autonomous Lead Enrichment Agent")

    existing_results, previous_costs = load_existing_data()

    results = []

    for domain in COMPANY_DOMAINS:

        existing = existing_results.get(domain)

        if existing and existing.get("status") == "success":
            logger.info(
                "Skipping %s because it is already successful",
                domain
            )
            results.append(existing)
            continue

        logger.info("Processing company: %s", domain)

        result = enrich_company(domain)

        existing_results[domain] = result

        results = [
            existing_results[d]
            for d in COMPANY_DOMAINS
            if d in existing_results
        ]

        cumulative_costs = merge_cost_summaries(
            previous_costs,
            cost_tracker.get_summary()
        )

        save_results(results, cumulative_costs)

    results = [
        existing_results[d]
        for d in COMPANY_DOMAINS
        if d in existing_results
    ]

    cumulative_costs = merge_cost_summaries(
        previous_costs,
        cost_tracker.get_summary()
    )

    save_results(results, cumulative_costs)

    successful = sum(
        result.get("status") == "success" for result in results
    )

    failed = sum(
        result.get("status") == "failed" for result in results
    )

    partial = sum(
        result.get("status") == "partial" for result in results
    )

    print("\n" + "=" * 55)
    print("LEAD ENRICHMENT SUMMARY")
    print("=" * 55)

    print(f"Total companies: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Partial: {partial}")
    print(f"Failed: {failed}")

    print("\nCUMULATIVE COST SUMMARY")
    print(json.dumps(cumulative_costs, indent=4))

    print(f"\nOutput saved to: {settings.OUTPUT_FILE}")


if __name__ == "__main__":
    main()
