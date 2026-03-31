"""Core expense tracking logic."""

from datetime import date
from typing import List, Optional

from src.budget import BudgetManager, BudgetStatus
from src.expense import Expense
from src.storage import StorageManager
from src.utils import ensure_in_range, get_month_range, get_week_range


class ExpenseTracker:
    """Coordinates expense CRUD, filtering, and budget checks."""

    def __init__(self, storage: Optional[StorageManager] = None) -> None:
        """Initialize tracker with storage dependency."""
        self.storage = storage or StorageManager()
        self.expenses = self.storage.load_expenses()
        self.budget_manager = BudgetManager(self.storage.get_monthly_budget())

    def _save(self) -> None:
        """Persist current in-memory expense list."""
        self.storage.save_expenses(self.expenses)

    def add_expense(self, expense: Expense) -> BudgetStatus:
        """Add expense, persist it, and return updated budget status."""
        self.expenses.append(expense)
        self._save()
        return self.check_budget_for_month(expense.expense_date)

    def delete_expense_by_index(self, index: int) -> Expense:
        """Delete expense by 1-based index from sorted expense view."""
        sorted_expenses = self.list_expenses()
        if index < 1 or index > len(sorted_expenses):
            raise IndexError("Expense index out of range.")

        to_remove = sorted_expenses[index - 1]
        self.expenses.remove(to_remove)
        self._save()
        return to_remove

    def list_expenses(
        self,
        category: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[Expense]:
        """Return sorted expenses with optional category and date-range filters."""
        filtered = self.expenses

        if category:
            normalized = category.strip().title()
            filtered = [item for item in filtered if item.category == normalized]

        filtered = [
            item
            for item in filtered
            if ensure_in_range(item.expense_date, start_date, end_date)
        ]

        return sorted(filtered, key=lambda item: (item.expense_date, item.category, item.amount))

    def get_current_week_expenses(self, reference_date: Optional[date] = None) -> List[Expense]:
        """Return expenses within current week."""
        today = reference_date or date.today()
        week_start, week_end = get_week_range(today)
        return self.list_expenses(start_date=week_start, end_date=week_end)

    def get_current_month_expenses(self, reference_date: Optional[date] = None) -> List[Expense]:
        """Return expenses within current month."""
        today = reference_date or date.today()
        month_start, month_end = get_month_range(today)
        return self.list_expenses(start_date=month_start, end_date=month_end)

    def set_monthly_budget(self, amount: float) -> float:
        """Set monthly budget and persist the setting."""
        budget_value = self.budget_manager.set_budget(amount)
        self.storage.set_monthly_budget(budget_value)
        return budget_value

    def get_monthly_budget(self) -> Optional[float]:
        """Get currently configured monthly budget."""
        return self.budget_manager.get_budget()

    def check_budget_for_month(self, reference_date: Optional[date] = None) -> BudgetStatus:
        """Evaluate budget status for month containing reference date."""
        month_expenses = self.get_current_month_expenses(reference_date)
        month_total = round(sum(item.amount for item in month_expenses), 2)
        return self.budget_manager.evaluate(month_total)
