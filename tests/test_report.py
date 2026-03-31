"""Unit tests for report generation logic."""

import unittest
from datetime import date

from src.expense import Expense
from src.report import ReportGenerator


class TestReportGenerator(unittest.TestCase):
    """Test monthly report metrics and formatting helpers."""

    def setUp(self) -> None:
        """Create generator and sample expenses."""
        self.generator = ReportGenerator()
        self.expenses = [
            Expense(20, "Food", "Chai", date(2026, 3, 1)),
            Expense(35, "Transport", "Auto fare", date(2026, 3, 2)),
            Expense(150, "Entertainment", "Movie ticket", date(2026, 3, 5)),
            Expense(80, "Food", "Dinner", date(2026, 3, 9)),
            Expense(100, "Shopping", "Notebook", date(2026, 2, 20)),
        ]

    def test_total_spent_current_month(self) -> None:
        """Report total should include only current month entries."""
        report = self.generator.generate_monthly_report(self.expenses, date(2026, 3, 10), 500)
        self.assertEqual(report.total_spent, 285.0)

    def test_average_daily_spending(self) -> None:
        """Average should be based on elapsed days in month."""
        report = self.generator.generate_monthly_report(self.expenses, date(2026, 3, 10), 500)
        self.assertEqual(report.average_daily_spending, 28.5)

    def test_breakdown_percentages_sum_approximately_100(self) -> None:
        """Category percentages should sum to about 100."""
        report = self.generator.generate_monthly_report(self.expenses, date(2026, 3, 10), 500)
        total_percentage = round(sum(item.percentage for item in report.breakdown), 2)
        self.assertTrue(99.9 <= total_percentage <= 100.1)

    def test_budget_comparison_under_budget(self) -> None:
        """When spend is lower than budget, status should be under."""
        report = self.generator.generate_monthly_report(self.expenses, date(2026, 3, 10), 500)
        self.assertEqual(report.budget_status, "Under budget")
        self.assertEqual(report.budget_difference, 215.0)

    def test_budget_comparison_over_budget(self) -> None:
        """When spend exceeds budget, status should be over."""
        report = self.generator.generate_monthly_report(self.expenses, date(2026, 3, 10), 200)
        self.assertEqual(report.budget_status, "Over budget")
        self.assertEqual(report.budget_difference, 85.0)

    def test_ascii_chart_contains_category_labels(self) -> None:
        """Chart should include at least one known category label."""
        report = self.generator.generate_monthly_report(self.expenses, date(2026, 3, 10), 500)
        self.assertIn("Food", report.ascii_chart)


if __name__ == "__main__":
    unittest.main()
