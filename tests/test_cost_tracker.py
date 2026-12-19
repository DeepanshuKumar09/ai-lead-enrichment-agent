
import pytest

from app.utils.cost_tracker import CostTracker


@pytest.fixture
def tracker():
    return CostTracker()


def test_initial_cost_is_zero(tracker):
    summary = tracker.get_summary()

    assert summary["total_estimated_cost_usd"] == 0
    assert summary["total_input_tokens"] == 0
    assert summary["total_output_tokens"] == 0


def test_add_usage_calculates_cost(tracker):
    tracker.add_usage(
        domain="postman.com",
        input_tokens=1000,
        output_tokens=500,
    )

    summary = tracker.get_summary()

    expected_cost = (
        (1000 / 1_000_000) * tracker.INPUT_PRICE_PER_MILLION
        + (500 / 1_000_000) * tracker.OUTPUT_PRICE_PER_MILLION
    )

    assert summary["total_estimated_cost_usd"] == pytest.approx(expected_cost)


def test_multiple_usage_records(tracker):
    tracker.add_usage("postman.com", 1000, 500)
    tracker.add_usage("supabase.com", 2000, 1000)

    summary = tracker.get_summary()

    assert summary["total_input_tokens"] == 3000
    assert summary["total_output_tokens"] == 1500
    assert summary["total_tokens"] == 4500


def test_domain_usage(tracker):
    tracker.add_usage("postman.com", 1000, 500)
    tracker.add_usage("supabase.com", 2000, 1000)

    usage = tracker.get_domain_usage("postman.com")

    assert usage["input_tokens"] == 1000
    assert usage["output_tokens"] == 500


def test_unknown_domain_usage(tracker):
    usage = tracker.get_domain_usage("unknown.com")

    assert usage["input_tokens"] == 0
    assert usage["output_tokens"] == 0
