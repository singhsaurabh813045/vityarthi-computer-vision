"""Unit tests for expense data model."""

import unittest
from datetime import date

from src.expense import Expense


class TestExpense(unittest.TestCase):
    """Test cases for Expense dataclass behavior."""

    def test_create_valid_expense(self) -> None:
        """Expense should initialize with valid data."""
        expense = Expense(120.0, "Food", "Lunch", date(2026, 3, 10))
        self.assertEqual(expense.amount, 120.0)
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.description, "Lunch")

    def test_invalid_negative_amount_raises(self) -> None:
        """Negative amount should raise ValueError."""
        with self.assertRaises(ValueError):
            Expense(-50.0, "Food", "Snack", date(2026, 3, 10))

    def test_invalid_category_raises(self) -> None:
        """Unknown category should raise ValueError."""
        with self.assertRaises(ValueError):
            Expense(30.0, "Travel", "Cab", date(2026, 3, 10))

    def test_empty_description_raises(self) -> None:
        """Blank description should raise ValueError."""
        with self.assertRaises(ValueError):
            Expense(30.0, "Transport", "   ", date(2026, 3, 10))

    def test_rounds_amount_to_two_decimals(self) -> None:
        """Amount should be rounded to two decimals."""
        expense = Expense(99.999, "Shopping", "Notebook", date(2026, 3, 11))
        self.assertEqual(expense.amount, 100.0)

    def test_to_dict_and_from_dict_roundtrip(self) -> None:
        """Serialized and deserialized expense should preserve core values."""
        source = Expense(45.5, "Food", "Chai and snack", date(2026, 3, 11))
        payload = source.to_dict()
        target = Expense.from_dict(payload)
        self.assertEqual(source, target)


if __name__ == "__main__":
    unittest.main()
