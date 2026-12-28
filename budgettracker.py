from datetime import date
import json
from pathlib import Path


class Expense:
    def __init__(self, amount, category, note="", spent_date=None):
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("Amount must be a positive integer. (MMK)")

        clean_category = str(category).strip().title()

        if not clean_category:
            raise ValueError("Category cannot be empty.")

        self.amount = amount
        self.category = clean_category
        self.note = str(note).strip() or "-"
        self.date = spent_date or date.today().isoformat()

    def format_row(self):
        return f"{self.date} | {self.category} | {self.amount} MMK | {self.note}"

    def to_dict(self):
        return {
            "amount": self.amount,
            "category": self.category,
            "note": self.note,
            "date": self.date
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["amount"],
            data["category"],
            data["note"],
            data["date"]
        )


class BudgetTracker:
    def __init__(self):
        self.expenses = []

    def add_expense(self, amount, category, note="", spent_date=None):
        expense = Expense(amount, category, note, spent_date)
        self.expenses.append(expense)
        return expense

    def list_expenses(self):
        return list(self.expenses)

    def total_spent(self):
        return sum(expense.amount for expense in self.expenses)

    def filter_by_category(self, category):
        target = str(category).strip().lower()

        return [
            expense for expense in self.expenses
            if expense.category.lower() == target
        ]

    def category_summary(self):
        summary = {}

        for expense in self.expenses:
            category = expense.category
            summary[category] = summary.get(category, 0) + expense.amount

        return summary

    def save_to_file(self, filepath="expenses.json"):
        data = [expense.to_dict() for expense in self.expenses]

        Path(filepath).write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )

    def load_from_file(self, filepath="expenses.json"):
        path = Path(filepath)

        if not path.exists():
            return 0

        raw = json.loads(path.read_text(encoding="utf-8"))

        self.expenses = [
            Expense.from_dict(item) for item in raw
        ]

        return len(self.expenses)


def read_amount(prompt="Amount (MMK): "):
    while True:
        raw = input(prompt).strip().replace(",", "")

        try:
            amount = int(raw)

            if amount <= 0:
                print("Amount must be greater than 0 MMK.")
                continue

            return amount

        except ValueError:
            print("Numbers only (e.g. 3500).")


def read_non_empty(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("Input cannot be empty.")


def print_expenses(expenses):
    if not expenses:
        print("No expenses found.")
    else:
        for expense in expenses:
            print(expense.format_row())


def run_cli():
    tracker = BudgetTracker()
    tracker.load_from_file()

    while True:
        print("\n=== Personal Budget Tracker (MMK) ===")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Filter by Category")
        print("4. Spending Summary")
        print("5. Exit")

        choice = input("Choose (1-5): ").strip()

        if choice == "1":
            amount = read_amount()
            category = read_non_empty("Category: ")
            note = input("Note (optional): ").strip()

            expense = tracker.add_expense(amount, category, note)
            print(f"Saved: {expense.format_row()}")

        elif choice == "2":
            print_expenses(tracker.list_expenses())

        elif choice == "3":
            category = read_non_empty("Filter category: ")
            print_expenses(tracker.filter_by_category(category))

        elif choice == "4":
            summary = tracker.category_summary()

            if not summary:
                print("No expenses found.")
            else:
                print("\n-- Spending Summary --")

                for category, amount in summary.items():
                    print(f"{category}: {amount:,} MMK")

                print(f"TOTAL: {tracker.total_spent():,} MMK")

        elif choice == "5":
            tracker.save_to_file()
            print("Expenses saved successfully.")
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Enter 1 to 5.")


if __name__ == "__main__":
    run_cli()