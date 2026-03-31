"""Unit tests for JSON storage operations."""

import os
import tempfile
import unittest
from datetime import date

from src.expense import Expense
from src.storage import StorageManager


class TestStorageManager(unittest.TestCase):
    """Test persistence and corruption handling."""

    def setUp(self) -> None:
        """Set up temporary storage path for each test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = os.path.join(self.temp_dir.name, "expenses.json")
        self.storage = StorageManager(self.storage_path)

    def tearDown(self) -> None:
        """Dispose temporary filesystem resources."""
        self.temp_dir.cleanup()

    def test_auto_creates_json_file(self) -> None:
        """Storage should create missing file on init."""
        self.assertTrue(os.path.exists(self.storage_path))

    def test_save_and_load_expenses(self) -> None:
        """Saved expenses should be retrievable from JSON."""
        expenses = [Expense(20, "Food", "Chai", date(2026, 3, 2))]
        self.storage.save_expenses(expenses)
        loaded = self.storage.load_expenses()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].description, "Chai")

    def test_set_and_get_monthly_budget(self) -> None:
        """Budget values should persist in config section."""
        self.storage.set_monthly_budget(4500)
        self.assertEqual(self.storage.get_monthly_budget(), 4500.0)

    def test_corrupt_json_is_backed_up_and_reset(self) -> None:
        """Corrupt JSON should be replaced with fresh payload."""
        with open(self.storage_path, "w", encoding="utf-8") as handle:
            handle.write("{corrupt json")

        payload = self.storage.load_payload()
        self.assertEqual(payload["expenses"], [])
        backup_files = [
            name
            for name in os.listdir(self.temp_dir.name)
            if ".corrupt_" in name and name.endswith(".bak")
        ]
        self.assertTrue(backup_files)


if __name__ == "__main__":
    unittest.main()
