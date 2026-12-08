"""AI-assisted coding lab: validate and aggregate transaction records.

Run: python -m unittest discover -s data_engineering -p 'test_*.py'
This standalone exercise uses integer cents to avoid floating-point rounding.
"""
from collections import defaultdict
import unittest


def aggregate_transactions(records):
    """Return (totals_by_category, rejected_count) without mutating records."""
    totals = defaultdict(int)
    rejected = 0
    for record in records:
        if not isinstance(record, dict):
            rejected += 1
            continue
        category = record.get("category")
        amount = record.get("amount_cents")
        if (
            not isinstance(category, str)
            or not category.strip()
            or type(amount) is not int
        ):
            rejected += 1
            continue
        totals[category.strip().lower()] += amount
    return dict(totals), rejected


class TestAggregateTransactions(unittest.TestCase):
    def test_normalization_and_refund(self):
        records = [
            {"category": " Food ", "amount_cents": 1200},
            {"category": "food", "amount_cents": -200},
            {"category": "Travel", "amount_cents": 500},
        ]
        self.assertEqual(aggregate_transactions(records), ({"food": 1000, "travel": 500}, 0))

    def test_invalid_records(self):
        records = [
            None, {},
            {"category": "food", "amount_cents": True},
            {"category": " ", "amount_cents": 200},
            {"category": "food", "amount_cents": 1.5},
        ]
        self.assertEqual(aggregate_transactions(records), ({}, 5))

    def test_empty_input(self):
        self.assertEqual(aggregate_transactions([]), ({}, 0))


if __name__ == "__main__":
    unittest.main()
