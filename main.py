# Aiden Ballard - 7/8/2026

from datetime import datetime
from datetime import date
import calendar

# Class for the payments
class payments:
    # Keeps track of the total payments
    total = 0
    def __init__(self, amount, date_of, type):
        self.amount = amount
        self.date_of = date_of
        self.type = type
        payments.total += amount
    def __str__(self):
        return f"{self.__class__.__name__} - {self.amount:,.2f}  - {self.date_of} - {self.type}"

# Class for the expenses
class expenses:
    # Keeps track of the total expenses
    total = 0
    def __init__(self, amount, date_of, monthly, yearly):
        self.amount = amount
        self.date_of = date_of
        self.monthly = monthly
        self.yearly = yearly
        expenses.total += amount
    def __str__(self):
        return f"{self.__class__.__name__} - {self.amount:,.2f}  - {self.date_of} - {self.monthly} - {self.yearly}"

# Class for the monthly report
class monthly_report:
    def __init__(self, month):
        self.month = month
        self.income = get_monthly_income(month)
        self.monthly_expenses, self.yearly_expenses, self.other_expenses, self.total_expenses = get_monthly_expenses(month)

    def __str__(self):
        today = date.today()

        if self.month == today.month:
            return (
                f"{self.__class__.__name__} - Month: {self.month}\n"
                f"Income: {self.income:,.2f}\n"
                f"Monthly Expenses: {self.monthly_expenses:,.2f}\n"
                f"Yearly Expenses: {self.yearly_expenses:,.2f}\n"
                f"Other Expenses: {self.other_expenses:,.2f}\n"
                f"Total Expenses: {self.total_expenses:,.2f}\n"
                f"Today's Date: {today}"
            )
        else:
            last_day = calendar.monthrange(today.year, self.month)[1]
            difference = round(self.income - self.total_expenses, 2)
            return (
                f"{self.__class__.__name__} - Month: {self.month}\n"
                f"Income: {self.income:,.2f}\n"
                f"Monthly Expenses: {self.monthly_expenses:,.2f} - Expected: {self.income * 0.5:,.2f}\n"
                f"Yearly Expenses: {self.yearly_expenses:,.2f}\n"
                f"Other Expenses: {self.other_expenses:,.2f} - Expected: {self.income * 0.3:,.2f}\n"
                f"Total Expenses: {self.total_expenses:,.2f}\n"
                f"Savings: {difference:,.2f} - Expected: {self.income * 0.2:,.2f}\n"
                f"Last Day of Month: {today.year}-{self.month:02d}-{last_day:02d}"
            )

# The list of created objects and queries
created_object_list = []
queries = []

# Helper method to parse raw data into a class instance
def parse_data(class_name, raw_data):
    parsed = []
    for f in raw_data:
        if f == "True":
            parsed.append(True)
        elif f == "False":
            parsed.append(False)
        else:
            try:
                parsed.append(float(f))
            except ValueError:
                try:
                    parsed.append(datetime.strptime(f, "%Y-%m-%d").date())
                except ValueError:
                    parsed.append(f)
    cls = globals()[class_name]
    return cls(*parsed)

# Method to add objects and queries to the database
def add_object(class_name, data):
    cls = globals()[class_name]
    obj = cls(*data)
    created_object_list.append(obj)

def add_query(class_name, data):
    cls = globals()[class_name]
    obj = cls(*data)
    queries.append(obj)

# Reads objects from the data file
def read_objects(filter_func=None):
    results = []
    with open("data.txt", "r") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            parts = line.split(" - ")
            class_name, raw_data = parts[0], parts[1:]
            if class_name not in globals():
                continue
            obj = parse_data(class_name, raw_data)
            if filter_func is None or filter_func(class_name, obj):
                results.append(obj)
    return results

def get_monthly_income(month):
    matches = read_objects(lambda name, obj: name == "payments" and obj.date_of.month == month)
    return round(sum(obj.amount for obj in matches), 2)

def get_monthly_expenses(month):
    matches = read_objects(lambda name, obj: name == "expenses" and obj.date_of.month == month)
    monthly_total = round(sum(obj.amount for obj in matches if obj.monthly), 2)
    yearly_total = round(sum(obj.amount for obj in matches if obj.yearly), 2)
    other_total = round(sum(obj.amount for obj in matches if not obj.monthly and not obj.yearly), 2)
    total = round(monthly_total + yearly_total + other_total, 2)
    return monthly_total, yearly_total, other_total, total

# Writes things in lists to data files
def write_objects():
    with open("data.txt", "a") as file:
        for obj in created_object_list:
            file.write(str(obj) + "\n")
    created_object_list.clear()

    with open("commands.py", "w") as file:
        file.write("from main import add_object, add_query, write_objects, write_queries\n")
        file.write("from datetime import date")


def write_queries():
    with open("results.txt", "a") as file:
        for query in queries:
            file.write(str(query) + "\n" + "\n")
    queries.clear()

    with open("commands.py", "w") as file:
        file.write("from main import add_object, add_query, write_objects, write_queries\n")
        file.write("from datetime import date")
