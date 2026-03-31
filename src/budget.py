"""Budget setting and threshold warning logic."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class BudgetStatus:
    """Represents budget progress status for the current month."""

    spent: float
    budget: Optional[float]
    level: str
    message: str


class BudgetManager:
    """Encapsulates monthly budget operations."""

    def __init__(self, monthly_budget: Optional[float] = None) -> None:
        """Initialize manager with optional budget value."""
        self._monthly_budget = monthly_budget

    def set_budget(self, amount: float) -> float:
        """Set monthly budget and return normalized value."""
        if amount <= 0:
            raise ValueError("Monthly budget must be greater than zero.")
        self._monthly_budget = round(float(amount), 2)
        return self._monthly_budget

    def get_budget(self) -> Optional[float]:
        """Get configured monthly budget."""
        return self._monthly_budget

    def evaluate(self, current_month_spent: float) -> BudgetStatus:
        """Evaluate spending progress and return warning or alert markers."""
        spent = round(float(current_month_spent), 2)
        budget = self._monthly_budget

        if budget is None:
            return BudgetStatus(
                spent=spent,
                budget=None,
                level="NONE",
                message="No monthly budget set.",
            )

        if spent >= budget:
            over_by = spent - budget
            return BudgetStatus(
                spent=spent,
                budget=budget,
                level="ALERT",
                message=f"[ALERT] You have exceeded your monthly budget by ₹{over_by:.2f}.",
            )

        if spent >= 0.8 * budget:
            used_percentage = (spent / budget) * 100
            return BudgetStatus(
                spent=spent,
                budget=budget,
                level="WARNING",
                message=(
                    f"[WARNING] You have used {used_percentage:.1f}% "
                    "of your monthly budget."
                ),
            )

        remaining = budget - spent
        return BudgetStatus(
            spent=spent,
            budget=budget,
            level="OK",
            message=f"[SUCCESS] You are within budget. Remaining: ₹{remaining:.2f}.",
        )
