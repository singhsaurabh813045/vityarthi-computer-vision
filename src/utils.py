"""Utility helpers for validation and formatting."""

from datetime import date, datetime
from typing import Iterable, Optional, Tuple

ALLOWED_CATEGORIES = (
    "Food",
    "Transport",
    "Entertainment",
    "Shopping",
    "Utilities",
    "Other",
)
DATE_FORMAT = "%Y-%m-%d"


def parse_date(date_text: str) -> date:
    """Parse an ISO-style date string (YYYY-MM-DD)."""
    return datetime.strptime(date_text.strip(), DATE_FORMAT).date()


def parse_optional_date(date_text: str) -> date:
    """Parse optional date input and default to today when blank."""
    stripped_text = date_text.strip()
    if not stripped_text:
        return date.today()
    return parse_date(stripped_text)


def validate_positive_amount(amount_text: str) -> float:
    """Validate and convert amount input to a positive float."""
    stripped_text = amount_text.strip()
    if not stripped_text:
        raise ValueError("Amount is required.")

    try:
        amount = float(stripped_text)
    except ValueError as exc:
        raise ValueError("Amount must be a valid number.") from exc

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    return round(amount, 2)


def validate_category(category_text: str) -> str:
    """Validate that category is one of the predefined values."""
    category = category_text.strip().title()
    if category not in ALLOWED_CATEGORIES:
        allowed = ", ".join(ALLOWED_CATEGORIES)
        raise ValueError(f"Category must be one of: {allowed}")
    return category


def validate_non_empty_text(value: str, field_name: str) -> str:
    """Ensure a text field is not empty after trimming."""
    stripped_value = value.strip()
    if not stripped_value:
        raise ValueError(f"{field_name} cannot be empty.")
    return stripped_value


def format_date(value: date) -> str:
    """Format a date object in YYYY-MM-DD format."""
    return value.strftime(DATE_FORMAT)


def format_currency(amount: float) -> str:
    """Format numeric amount as INR with rupee symbol."""
    return f"₹{amount:.2f}"


def get_month_range(target_date: date) -> Tuple[date, date]:
    """Return first and last dates for the month of target_date."""
    month_start = target_date.replace(day=1)
    if target_date.month == 12:
        next_month = target_date.replace(year=target_date.year + 1, month=1, day=1)
    else:
        next_month = target_date.replace(month=target_date.month + 1, day=1)
    month_end = next_month.fromordinal(next_month.toordinal() - 1)
    return month_start, month_end


def get_week_range(target_date: date) -> Tuple[date, date]:
    """Return Monday-to-Sunday week range for target_date."""
    weekday = target_date.weekday()
    week_start = date.fromordinal(target_date.toordinal() - weekday)
    week_end = date.fromordinal(week_start.toordinal() + 6)
    return week_start, week_end


def ensure_in_range(
    value: date,
    start_date: Optional[date],
    end_date: Optional[date],
) -> bool:
    """Return True if value is within optional date boundaries."""
    if start_date is not None and value < start_date:
        return False
    if end_date is not None and value > end_date:
        return False
    return True


def sum_amounts(amounts: Iterable[float]) -> float:
    """Sum amounts and round to 2 decimal places."""
    return round(sum(amounts), 2)
