# ExpenseWise 💰

## Problem Statement
College students often spend small amounts throughout the day on food, travel, and entertainment without noticing how quickly the total grows. Because these expenses are frequent and low in value, they are easy to ignore until the monthly allowance is almost exhausted. ExpenseWise solves this by providing a simple daily logging workflow with budget alerts.

## What It Does
- Adds daily expenses with amount, category, description, and optional custom date.
- Stores all data locally in JSON for offline, privacy-friendly tracking.
- Displays expenses in a formatted table using category and date-based filters.
- Deletes expenses by index from the listed expense view.
- Sets and persists a monthly budget.
- Shows budget warnings at 80% usage and alerts at or above 100%.
- Generates a monthly spending report with totals, percentages, averages, and ASCII bar chart.
- Exports current month expense records to CSV in the data folder.
- Recovers gracefully from corrupt JSON by creating a backup and reinitializing data.

## Demo
```text
Welcome to ExpenseWise - Smart Daily Expense Tracker

===== ExpenseWise Menu =====
1. Add Expense
2. View Expenses
3. Delete Expense
4. Set Monthly Budget
5. Generate Spending Report
6. Export Current Month to CSV
7. Exit
Enter your choice (1-7): 4
Enter monthly budget amount: 5000
[SUCCESS] Monthly budget set to ₹5000.00

Enter your choice (1-7): 1
Enter amount: 20
Categories: Food, Transport, Entertainment, Shopping, Utilities, Other
Enter category: Food
Enter description: Chai
Enter date (YYYY-MM-DD) or press Enter for today:
[SUCCESS] Expense added successfully.

Enter your choice (1-7): 1
Enter amount: 35
Categories: Food, Transport, Entertainment, Shopping, Utilities, Other
Enter category: Transport
Enter description: Auto fare
Enter date (YYYY-MM-DD) or press Enter for today: 2026-03-14
[SUCCESS] Expense added successfully.

Enter your choice (1-7): 2

View Filters
1. No filter
2. By category
3. By date range
4. Current week
5. Current month
Choose filter option (1-5): 1
+---------+------------+------------+-------------+----------+
|   Index | Date       | Category   | Description | Amount   |
+=========+============+============+=============+==========+
|       1 | 2026-03-14 | Food       | Chai        | ₹20.00   |
+---------+------------+------------+-------------+----------+
|       2 | 2026-03-14 | Transport  | Auto fare   | ₹35.00   |
+---------+------------+------------+-------------+----------+

Enter your choice (1-7): 5

===== Monthly Spending Report =====
Total spent this month: ₹55.00
Average daily spending: ₹3.67
Budget: ₹5000.00
Budget comparison: Under budget by ₹4945.00

Category Breakdown
+------------+----------+--------+
| Category   | Amount   | Share  |
+============+==========+========+
| Transport  | ₹35.00   | 63.64% |
+------------+----------+--------+
| Food       | ₹20.00   | 36.36% |
+------------+----------+--------+

ASCII Chart
Transport       | ############################## ₹35.00 (63.64%)
Food            | #################              ₹20.00 (36.36%)
```

## Tech Stack
- Python 3.8+
- tabulate (for formatted table output)
- Standard library: json, csv, datetime, unittest

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/ExpenseWise.git
cd ExpenseWise
pip install -r requirements.txt
```

## Usage

```bash
python -m src.main
```

Menu options:
1. Add Expense
2. View Expenses
3. Delete Expense
4. Set Monthly Budget
5. Generate Spending Report
6. Export Current Month to CSV
7. Exit

## Running Tests

```bash
python -m pytest tests/
# or
python -m unittest discover tests/
```

## Project Structure
```text
ExpenseWise/
├── README.md
├── PROJECT_REPORT.md
├── requirements.txt
├── setup.py
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── expense.py
│   ├── tracker.py
│   ├── budget.py
│   ├── storage.py
│   ├── report.py
│   └── utils.py
├── tests/
│   ├── __init__.py
│   ├── test_expense.py
│   ├── test_tracker.py
│   ├── test_budget.py
│   ├── test_storage.py
│   └── test_report.py
└── data/
    └── .gitkeep
```

## Design Decisions
- JSON over SQLite: lightweight setup, easy portability, human-readable files, and no DB dependency for a student project.
- CLI over web app: faster development cycle, minimal infrastructure, and direct demonstration of Python fundamentals.
- Dataclass for Expense: cleaner model definition, built-in equality for tests, and simpler serialization.
- Modular architecture: each module owns one concern, making code easier to test and maintain.
- Plain text status markers: avoids terminal color dependencies while still providing clear user feedback.

## Future Improvements
- Build a GUI version using Tkinter or a modern web frontend.
- Add visual charts using matplotlib for richer monthly insights.
- Support multiple users with profile-based data separation.
- Add recurring expense templates and reminders.

## Author
- Name: Saurabh Singh
- Registration Number: 23BAI11000

## License
MIT
