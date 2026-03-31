"""Expense data model."""

from dataclasses import dataclass
from datetime import date
from typing import Any, Dict

from src.utils import format_date, parse_date, validate_category, validate_non_empty_text


@dataclass(frozen=True)
class Expense:
    """Represents a single expense entry."""

    amount: float
    category: str
    description: str
    expense_date: date

    def __post_init__(self) -> None:
        """Validate immutable dataclass fields after initialization."""
        if self.amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        object.__setattr__(self, "amount", round(float(self.amount), 2))

        normalized_category = validate_category(self.category)
        object.__setattr__(self, "category", normalized_category)

        normalized_description = validate_non_empty_text(self.description, "Description")
        object.__setattr__(self, "description", normalized_description)

        if not isinstance(self.expense_date, date):
            raise ValueError("expense_date must be a datetime.date instance.")

    def to_dict(self) -> Dict[str, Any]:
        """Convert expense object to JSON-serializable dictionary."""
        return {
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": format_date(self.expense_date),
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, Any]) -> "Expense":
        """Build Expense object from dictionary payload."""
        return cls(
            amount=float(payload["amount"]),
            category=str(payload["category"]),
            description=str(payload["description"]),
            expense_date=parse_date(str(payload["date"])),
        )
