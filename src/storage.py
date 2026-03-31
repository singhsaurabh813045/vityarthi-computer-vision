"""JSON storage layer for ExpenseWise."""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.expense import Expense


def default_payload() -> Dict[str, Any]:
    """Return default storage payload structure."""
    return {
        "expenses": [],
        "config": {"monthly_budget": None},
    }


class StorageManager:
    """Handles file-backed storage operations for expenses and config."""

    def __init__(self, file_path: Optional[str] = None) -> None:
        """Initialize storage manager with optional custom JSON file path."""
        if file_path is None:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            data_dir = os.path.join(project_root, "data")
            file_path = os.path.join(data_dir, "expenses.json")

        self.file_path = file_path
        self._ensure_file()

    def _ensure_file(self) -> None:
        """Ensure storage directory and JSON file exist."""
        directory = os.path.dirname(self.file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        if not os.path.exists(self.file_path):
            self.save_payload(default_payload())

    def backup_corrupt_file(self) -> str:
        """Create timestamped backup for a corrupt JSON file and return path."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{self.file_path}.corrupt_{timestamp}.bak"
        os.replace(self.file_path, backup_path)
        return backup_path

    def load_payload(self) -> Dict[str, Any]:
        """Load full payload, recovering safely from malformed content."""
        self._ensure_file()

        try:
            with open(self.file_path, "r", encoding="utf-8") as handle:
                payload = json.load(handle)
        except json.JSONDecodeError:
            self.backup_corrupt_file()
            payload = default_payload()
            self.save_payload(payload)
            return payload

        if not isinstance(payload, dict):
            payload = default_payload()

        payload.setdefault("expenses", [])
        payload.setdefault("config", {})
        payload["config"].setdefault("monthly_budget", None)
        return payload

    def save_payload(self, payload: Dict[str, Any]) -> None:
        """Persist full payload to JSON file."""
        with open(self.file_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def load_expenses(self) -> List[Expense]:
        """Load expense records and convert them to Expense objects."""
        payload = self.load_payload()
        expenses: List[Expense] = []
        for expense_record in payload.get("expenses", []):
            try:
                expenses.append(Expense.from_dict(expense_record))
            except (KeyError, ValueError, TypeError):
                continue
        return expenses

    def save_expenses(self, expenses: List[Expense]) -> None:
        """Save only expenses while preserving config section."""
        payload = self.load_payload()
        payload["expenses"] = [expense.to_dict() for expense in expenses]
        self.save_payload(payload)

    def get_monthly_budget(self) -> Optional[float]:
        """Return configured monthly budget if set."""
        payload = self.load_payload()
        budget_value: Any = payload.get("config", {}).get("monthly_budget")
        if budget_value is None:
            return None
        try:
            numeric_budget = float(budget_value)
        except (TypeError, ValueError):
            return None
        if numeric_budget <= 0:
            return None
        return round(numeric_budget, 2)

    def set_monthly_budget(self, amount: Optional[float]) -> None:
        """Update monthly budget in config section."""
        payload = self.load_payload()
        if amount is None:
            payload["config"]["monthly_budget"] = None
        else:
            payload["config"]["monthly_budget"] = round(float(amount), 2)
        self.save_payload(payload)
