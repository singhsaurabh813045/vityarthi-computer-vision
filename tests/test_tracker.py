"""Unit tests for expense tracker logic."""

import os
import tempfile
import unittest
from datetime import date

from src.expense import Expense
from src.storage import StorageManager
from src.tracker import ExpenseTracker


class TestExpenseTracker(unittest.TestCase):
    """Test core tracker behavior."""

    def setUp(self) -> None:
        """Set up temporary storage-backed tracker."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = os.path.join(self.temp_dir.name, "expenses.json")
        self.storage = StorageManager(self.storage_path)
        self.tracker = ExpenseTracker(self.storage)

    def tearDown(self) -> None:
        """Clean up temporary directory."""
        self.temp_dir.cleanup()

    def test_add_expense_increases_count(self) -> None:
        """Adding an expense should increase tracker count."""
        self.assertEqual(len(self.tracker.list_expenses()), 0)
        self.tracker.add_expense(Expense(20, "Food", "Chai", date(2026, 3, 10)))
        self.assertEqual(len(self.tracker.list_expenses()), 1)

    def test_delete_expense_by_index(self) -> None:
        """Deleting by index should remove selected expense."""
        self.tracker.add_expense(Expense(35, "Transport", "Auto fare", date(2026, 3, 10)))
        removed = self.tracker.delete_expense_by_index(1)
        self.assertEqual(removed.description, "Auto fare")
        self.assertEqual(len(self.tracker.list_expenses()), 0)

    def test_delete_invalid_index_raises(self) -> None:
        """Out-of-range delete should fail."""
        with self.assertRaises(IndexError):
            self.tracker.delete_expense_by_index(1)

    def test_filter_by_category(self) -> None:
        """Category filter should return only matching entries."""
        self.tracker.add_expense(Expense(50, "Food", "Lunch", date(2026, 3, 11)))
        self.tracker.add_expense(Expense(100, "Shopping", "Notebook", date(2026, 3, 11)))
        food_expenses = self.tracker.list_expenses(category="Food")
        self.assertEqual(len(food_expenses), 1)
        self.assertEqual(food_expenses[0].category, "Food")

    def test_filter_by_date_range(self) -> None:
        """Date range filter should include bounded expenses."""
        self.tracker.add_expense(Expense(20, "Food", "Tea", date(2026, 3, 1)))
        self.tracker.add_expense(Expense(200, "Entertainment", "Movie", date(2026, 3, 15)))
        results = self.tracker.list_expenses(
            start_date=date(2026, 3, 10),
            end_date=date(2026, 3, 20),
        )
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].description, "Movie")


if __name__ == "__main__":
    unittest.main()
