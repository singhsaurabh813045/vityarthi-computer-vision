"""Unit tests for budget management logic."""

import unittest

from src.budget import BudgetManager


class TestBudgetManager(unittest.TestCase):
    """Test cases for budget threshold evaluation."""

    def test_set_budget_positive(self) -> None:
        """Setting a positive budget should succeed."""
        manager = BudgetManager()
        result = manager.set_budget(5000)
        self.assertEqual(result, 5000.0)

    def test_set_budget_non_positive_raises(self) -> None:
        """Budget must be greater than zero."""
        manager = BudgetManager()
        with self.assertRaises(ValueError):
            manager.set_budget(0)

    def test_no_budget_status(self) -> None:
        """No budget should return NONE status."""
        manager = BudgetManager(None)
        status = manager.evaluate(500)
        self.assertEqual(status.level, "NONE")

    def test_warning_at_eighty_percent(self) -> None:
        """Exactly 80 percent should trigger warning."""
        manager = BudgetManager(1000)
        status = manager.evaluate(800)
        self.assertEqual(status.level, "WARNING")

    def test_alert_at_hundred_percent(self) -> None:
        """Exactly 100 percent should trigger alert."""
        manager = BudgetManager(1000)
        status = manager.evaluate(1000)
        self.assertEqual(status.level, "ALERT")

    def test_ok_below_eighty_percent(self) -> None:
        """Below 80 percent should remain OK."""
        manager = BudgetManager(1000)
        status = manager.evaluate(450)
        self.assertEqual(status.level, "OK")


if __name__ == "__main__":
    unittest.main()
