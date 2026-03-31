"""ExpenseWise CLI entry point."""

import csv
import os
from datetime import date
from typing import List, Optional, Tuple

from tabulate import tabulate

from src.expense import Expense
from src.report import ReportGenerator
from src.tracker import ExpenseTracker
from src.utils import (
    ALLOWED_CATEGORIES,
    format_currency,
    format_date,
    parse_date,
    parse_optional_date,
    validate_category,
    validate_non_empty_text,
    validate_positive_amount,
)


def print_menu() -> None:
    """Display main menu options."""
    print("\n===== ExpenseWise Menu =====")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Delete Expense")
    print("4. Set Monthly Budget")
    print("5. Generate Spending Report")
    print("6. Export Current Month to CSV")
    print("7. Exit")


def prompt_choice() -> int:
    """Prompt user for a valid menu choice."""
    choice_text = input("Enter your choice (1-7): ").strip()
    if not choice_text.isdigit():
        raise ValueError("Menu choice must be a number.")

    choice = int(choice_text)
    if choice < 1 or choice > 7:
        raise ValueError("Menu choice must be between 1 and 7.")
    return choice


def build_expense_from_input() -> Expense:
    """Collect input and construct a validated Expense object."""
    amount_text = input("Enter amount: ")
    amount = validate_positive_amount(amount_text)

    print(f"Categories: {', '.join(ALLOWED_CATEGORIES)}")
    category = validate_category(input("Enter category: "))

    description = validate_non_empty_text(input("Enter description: "), "Description")

    date_text = input("Enter date (YYYY-MM-DD) or press Enter for today: ")
    expense_date = parse_optional_date(date_text)

    return Expense(
        amount=amount,
        category=category,
        description=description,
        expense_date=expense_date,
    )


def render_expenses_table(expenses: List[Expense]) -> None:
    """Display expense entries in a formatted table."""
    if not expenses:
        print("[WARNING] No expenses found.")
        return

    table_rows = []
    for idx, item in enumerate(expenses, start=1):
        table_rows.append(
            [
                idx,
                format_date(item.expense_date),
                item.category,
                item.description,
                format_currency(item.amount),
            ]
        )

    print(
        tabulate(
            table_rows,
            headers=["Index", "Date", "Category", "Description", "Amount"],
            tablefmt="grid",
        )
    )


def prompt_view_filter() -> Tuple[Optional[str], Optional[date], Optional[date], str]:
    """Collect filter criteria for expense listing."""
    print("\nView Filters")
    print("1. No filter")
    print("2. By category")
    print("3. By date range")
    print("4. Current week")
    print("5. Current month")

    filter_choice = input("Choose filter option (1-5): ").strip()
    if filter_choice == "1":
        return None, None, None, "all"
    if filter_choice == "2":
        category = validate_category(input("Enter category: "))
        return category, None, None, "all"
    if filter_choice == "3":
        start_text = input("Start date (YYYY-MM-DD): ")
        end_text = input("End date (YYYY-MM-DD): ")
        start_date = parse_date(start_text)
        end_date = parse_date(end_text)
        if start_date > end_date:
            raise ValueError("Start date cannot be after end date.")
        return None, start_date, end_date, "all"
    if filter_choice == "4":
        return None, None, None, "week"
    if filter_choice == "5":
        return None, None, None, "month"

    raise ValueError("Invalid filter choice.")


def handle_view_expenses(tracker: ExpenseTracker) -> None:
    """Handle expense listing flow with optional filters."""
    category, start_date, end_date, mode = prompt_view_filter()
    if mode == "week":
        expenses = tracker.get_current_week_expenses()
    elif mode == "month":
        expenses = tracker.get_current_month_expenses()
    else:
        expenses = tracker.list_expenses(
            category=category,
            start_date=start_date,
            end_date=end_date,
        )
    render_expenses_table(expenses)


def handle_delete_expense(tracker: ExpenseTracker) -> None:
    """Display expenses and delete selected index."""
    expenses = tracker.list_expenses()
    render_expenses_table(expenses)
    if not expenses:
        return

    index_text = input("Enter index to delete: ").strip()
    if not index_text.isdigit():
        raise ValueError("Index must be a number.")

    deleted = tracker.delete_expense_by_index(int(index_text))
    print(
        "[SUCCESS] Deleted expense: "
        f"{deleted.description} ({format_currency(deleted.amount)})"
    )


def handle_set_budget(tracker: ExpenseTracker) -> None:
    """Prompt and persist monthly budget."""
    budget_text = input("Enter monthly budget amount: ")
    budget_amount = validate_positive_amount(budget_text)
    tracker.set_monthly_budget(budget_amount)
    print(f"[SUCCESS] Monthly budget set to {format_currency(budget_amount)}")


def handle_add_expense(tracker: ExpenseTracker) -> None:
    """Prompt for expense details and add the record."""
    expense = build_expense_from_input()
    status = tracker.add_expense(expense)
    print("[SUCCESS] Expense added successfully.")
    if status.level in {"WARNING", "ALERT"}:
        print(status.message)


def handle_generate_report(tracker: ExpenseTracker) -> None:
    """Generate and display monthly report for current month."""
    generator = ReportGenerator()
    today = date.today()
    report = generator.generate_monthly_report(
        expenses=tracker.list_expenses(),
        reference_date=today,
        budget=tracker.get_monthly_budget(),
    )

    print("\n===== Monthly Spending Report =====")
    print(f"Total spent this month: {format_currency(report.total_spent)}")
    print(f"Average daily spending: {format_currency(report.average_daily_spending)}")

    if report.budget is None:
        print("Budget comparison: No monthly budget set.")
    else:
        print(f"Budget: {format_currency(report.budget)}")
        print(
            f"Budget comparison: {report.budget_status} by "
            f"{format_currency(report.budget_difference or 0.0)}"
        )

    if report.breakdown:
        breakdown_rows = [
            [
                item.category,
                format_currency(item.amount),
                f"{item.percentage:.2f}%",
            ]
            for item in report.breakdown
        ]
        print("\nCategory Breakdown")
        print(
            tabulate(
                breakdown_rows,
                headers=["Category", "Amount", "Share"],
                tablefmt="grid",
            )
        )
    else:
        print("\nNo category spending for this month yet.")

    print("\nASCII Chart")
    print(report.ascii_chart)


def export_current_month_expenses_to_csv(tracker: ExpenseTracker) -> str:
    """Export current month expenses into CSV and return output path."""
    today = date.today()
    expenses = tracker.get_current_month_expenses(today)

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    data_dir = os.path.join(project_root, "data")
    os.makedirs(data_dir, exist_ok=True)

    file_name = f"expenses_{today.strftime('%Y_%m')}.csv"
    output_path = os.path.join(data_dir, file_name)

    with open(output_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Date", "Category", "Description", "Amount"])
        for item in expenses:
            writer.writerow(
                [
                    format_date(item.expense_date),
                    item.category,
                    item.description,
                    f"{item.amount:.2f}",
                ]
            )

    return output_path


def run_cli() -> None:
    """Run interactive CLI loop until user exits."""
    tracker = ExpenseTracker()
    print("Welcome to ExpenseWise - Smart Daily Expense Tracker")

    while True:
        print_menu()
        try:
            choice = prompt_choice()

            if choice == 1:
                handle_add_expense(tracker)
            elif choice == 2:
                handle_view_expenses(tracker)
            elif choice == 3:
                handle_delete_expense(tracker)
            elif choice == 4:
                handle_set_budget(tracker)
            elif choice == 5:
                handle_generate_report(tracker)
            elif choice == 6:
                csv_path = export_current_month_expenses_to_csv(tracker)
                print(f"[SUCCESS] Exported current month expenses to {csv_path}")
            elif choice == 7:
                print("Thank you for using ExpenseWise. Goodbye!")
                break
        except (ValueError, IndexError) as exc:
            print(f"[ERROR] {exc}")


def main() -> None:
    """Program entry point for module execution."""
    run_cli()


if __name__ == "__main__":
    main()
