import json
import math
import os
import re
from datetime import date, datetime

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class Expense:
    def __init__(self, amount, category, description, date):
        self.amount = amount
        self.category = category
        self.description = description
        self.date = date

    def to_dict(self):
        return {
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["amount"], data["category"], data["description"], data["date"])

    def __str__(self):
        return f"{self.date} | {self.category:<13} | {self.amount:>10.2f} | {self.description}"


class ExpenseManager:
    def __init__(self, filename="expenses.json"):
        self.filename = filename
        self.expenses = []

    def calculate_total(self):
        return sum(expense.amount for expense in self.expenses)

    def filter_by_category(self, category):
        # Case-insensitive: "food", "Food", and "FOOD" all match.
        return [e for e in self.expenses if e.category.lower() == category.strip().lower()]

    def save_to_file(self):
        with open(self.filename, "w") as f:
            json.dump([e.to_dict() for e in self.expenses], f, indent=2)

    def load_from_file(self):
        if not os.path.exists(self.filename):
            return  # No file yet: start with an empty list.
        try:
            with open(self.filename) as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("Invalid expense file format.")
            self.expenses = [Expense.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError):
            backup = self.filename + ".bak"
            os.replace(self.filename, backup)
            self.expenses = []
            print(f"Warning: saved file was damaged. Moved it to {backup} and starting fresh.")

    def add_expense(self, expense):
        self.expenses.append(expense)

    def view_expenses(self):
        if not self.expenses:
            print("No expenses recorded.")
            return
        for expense in self.expenses:
            print(expense)


def summarize_by_category(expenses):
    # Total spent per category, sorted by category name.
    totals = {}
    for expense in expenses:
        key = expense.category.strip().title()
        totals[key] = totals.get(key, 0) + expense.amount
    return dict(sorted(totals.items()))


def get_amount(prompt):
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("Please enter a number, for example 450.")
            continue
        if not math.isfinite(value) or value <= 0:
            print("Amount must be a number greater than zero.")
            continue
        return value


def get_text(prompt, error_message):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print(error_message)


def get_date():
    while True:
        date_str = input("Date (YYYY-MM-DD, blank for today): ").strip()
        if not date_str:
            return date.today().isoformat()
        if not DATE_PATTERN.match(date_str):
            print("Invalid date. Use YYYY-MM-DD, for example 2026-12-25.")
            continue
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Invalid date. That day does not exist.")


def main():
    manager = ExpenseManager()
    manager.load_from_file()
    print(f"Loaded {len(manager.expenses)} expense(s).")

    while True:
        print("\n1. Add expense")
        print("2. View expenses")
        print("3. Show total")
        print("4. Filter by category")
        print("5. Category summary")
        print("6. Save and exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            amount = get_amount("Amount: ")
            category = get_text("Category: ", "Category cannot be empty.")
            description = get_text("Description: ", "Description cannot be empty.")
            date_str = get_date()
            manager.add_expense(Expense(amount, category, description, date_str))
            print("Expense added.")

        elif choice == "2":
            manager.view_expenses()

        elif choice == "3":
            print(f"Total: {manager.calculate_total():.2f}")

        elif choice == "4":
            category = get_text("Category to search: ", "Search category cannot be empty.")
            results = manager.filter_by_category(category)
            if not results:
                print("No expenses in that category.")
            for expense in results:
                print(expense)

        elif choice == "5":
            totals = summarize_by_category(manager.expenses)
            if not totals:
                print("No expenses recorded.")
            for category, total in totals.items():
                print(f"{category:<13} {total:>10.2f}")

        elif choice == "6":
            manager.save_to_file()
            print("Saved. Goodbye.")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()