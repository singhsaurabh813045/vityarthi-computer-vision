"""Spending report generation utilities."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Dict, List, Optional, Tuple

from src.expense import Expense
from src.utils import get_month_range


@dataclass
class CategoryBreakdown:
    """Represents a category amount and share of total spend."""

    category: str
    amount: float
    percentage: float


@dataclass
class MonthlyReport:
    """Represents computed monthly reporting metrics."""

    total_spent: float
    average_daily_spending: float
    breakdown: List[CategoryBreakdown]
    budget: Optional[float]
    budget_difference: Optional[float]
    budget_status: str
    ascii_chart: str


class ReportGenerator:
    """Builds spending summaries from expense records."""

    def generate_monthly_report(
        self,
        expenses: List[Expense],
        reference_date: date,
        budget: Optional[float] = None,
    ) -> MonthlyReport:
        """Generate monthly analytics for the month of reference_date."""
        month_expenses = self._filter_month(expenses, reference_date)
        total_spent = round(sum(item.amount for item in month_expenses), 2)

        days_elapsed = max(reference_date.day, 1)
        average_daily_spending = round(total_spent / days_elapsed, 2)

        category_totals = self._group_by_category(month_expenses)
        breakdown = self._compute_breakdown(category_totals, total_spent)
        ascii_chart = self._build_ascii_chart(breakdown)

        budget_status, budget_difference = self._budget_comparison(total_spent, budget)

        return MonthlyReport(
            total_spent=total_spent,
            average_daily_spending=average_daily_spending,
            breakdown=breakdown,
            budget=budget,
            budget_difference=budget_difference,
            budget_status=budget_status,
            ascii_chart=ascii_chart,
        )

    def _filter_month(self, expenses: List[Expense], reference_date: date) -> List[Expense]:
        """Return expenses that belong to reference month."""
        month_start, month_end = get_month_range(reference_date)
        return [
            item
            for item in expenses
            if month_start <= item.expense_date <= month_end
        ]

    def _group_by_category(self, expenses: List[Expense]) -> Dict[str, float]:
        """Aggregate expense amounts by category."""
        category_totals: Dict[str, float] = defaultdict(float)
        for item in expenses:
            category_totals[item.category] += item.amount

        return {key: round(value, 2) for key, value in category_totals.items()}

    def _compute_breakdown(
        self,
        category_totals: Dict[str, float],
        total_spent: float,
    ) -> List[CategoryBreakdown]:
        """Compute percentage share per category."""
        if total_spent <= 0:
            return []

        rows = []
        for category, amount in sorted(
            category_totals.items(),
            key=lambda entry: entry[1],
            reverse=True,
        ):
            percentage = round((amount / total_spent) * 100, 2)
            rows.append(CategoryBreakdown(category=category, amount=amount, percentage=percentage))
        return rows

    def _budget_comparison(
        self,
        total_spent: float,
        budget: Optional[float],
    ) -> Tuple[str, Optional[float]]:
        """Return human-readable budget status and absolute difference."""
        if budget is None:
            return "No monthly budget set.", None

        difference = round(abs(budget - total_spent), 2)
        if total_spent > budget:
            return "Over budget", difference
        return "Under budget", difference

    def _build_ascii_chart(self, breakdown: List[CategoryBreakdown]) -> str:
        """Build proportional ASCII chart for category spending."""
        if not breakdown:
            return "No spending data for chart."

        max_amount = max(item.amount for item in breakdown)
        if max_amount <= 0:
            return "No spending data for chart."

        lines: List[str] = []
        for item in breakdown:
            bar_length = int((item.amount / max_amount) * 30)
            bar = "#" * max(bar_length, 1)
            lines.append(
                f"{item.category:<15} | {bar:<30} ₹{item.amount:.2f} ({item.percentage:.2f}%)"
            )

        return "\n".join(lines)
