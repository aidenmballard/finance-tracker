import pandas as pd
from decimal import Decimal, ROUND_HALF_UP
import tkinter as tk
from tkinter import ttk
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

FILE = "payments.csv"

import os

if not os.path.exists(FILE):
    df = pd.DataFrame(columns=["Amount", "Date", "Type", "Method"])
    df.to_csv(FILE, index=False)

def calculate():
    df = pd.read_csv(FILE)

    money = df['Amount'].apply(lambda x: Decimal(str(x)) if pd.notna(x) else Decimal('0'))
    dates = pd.to_datetime(df['Date'], format='%m/%d/%y', errors='coerce')

    now = pd.Timestamp.now()
    current = (dates.dt.month == now.month) & (dates.dt.year == now.year)

    positive = df['Type'] == '+'
    negative = df['Type'] == '-'

    income = money[positive & current].sum()
    expenses = money[negative & current].sum()

    income = Decimal(str(income))
    expenses = Decimal(str(expenses))

    profit = income - expenses

    income = income.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    expenses = expenses.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    profit = profit.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    return income, expenses, profit

def get_monthly_data():
    df = pd.read_csv(FILE)

    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
    df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%y', errors='coerce')

    df['Month'] = df['Date'].dt.to_period('M')

    grouped = df.groupby(['Month', 'Type'])['Amount'].sum().unstack().fillna(0)

    grouped['Profit'] = grouped.get('+', 0) - grouped.get('-', 0)

    grouped = grouped.sort_index()
    grouped = grouped.tail(6)

    return grouped


def draw_graph():
    for widget in graph_frame.winfo_children():
        widget.destroy()

    data = get_monthly_data()

    fig, ax = plt.subplots(figsize=(7, 4))

    x = range(len(data.index))

    income_vals = data.get('+', [])
    profit_vals = data['Profit']

    ax.bar(x, income_vals, width=0.4, label="Income")
    ax.bar([i + 0.4 for i in x], profit_vals, width=0.4, label="Profit")

    months = data.index.to_timestamp()
    labels = [dt.strftime('%b %Y') for dt in months]

    ax.set_xticks([i + 0.2 for i in x])
    ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=10)

    ax.axhline(0, color='black', linewidth=1.5)

    ax.grid(axis='y', linestyle='--', alpha=0.4)

    ax.set_title("Monthly Summary")
    ax.legend()

    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=graph_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)

def save_entry():
    new_data = {
        "Amount": amount_entry.get(),
        "Date": date_entry.get(),
        "Type": type_var.get(),
        "Method": method_var.get()
    }

    df = pd.read_csv(FILE)
    df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
    df.to_csv(FILE, index=False)

    refresh_dashboard()

def set_today():
    today = datetime.now().strftime("%m/%d/%y")
    date_entry.delete(0, tk.END)
    date_entry.insert(0, today)

def refresh_dashboard():
    income, expenses, profit = calculate()

    income_label.config(text=f"Income: ${income}", fg="black")
    expenses_label.config(text=f"Expenses: ${expenses}", fg="red")

    profit_color = "green" if profit >= 0 else "red"
    profit_label.config(text=f"Profit: ${profit}", fg=profit_color)

    draw_graph()

root = tk.Tk()
root.title("Finance Tracker")

notebook = ttk.Notebook(root)
notebook.pack(fill='both', expand=True)

tab1 = tk.Frame(notebook)
notebook.add(tab1, text="Dashboard")

income_label = tk.Label(tab1, font=("Arial", 16))
expenses_label = tk.Label(tab1, font=("Arial", 16))
profit_label = tk.Label(tab1, font=("Arial", 16))

income_label.pack(pady=5)
expenses_label.pack(pady=5)
profit_label.pack(pady=5)

graph_frame = tk.Frame(tab1)
graph_frame.pack(fill='both', expand=True)

tab2 = tk.Frame(notebook)
notebook.add(tab2, text="New Entry")

tk.Label(tab2, text="Amount").pack()
amount_entry = tk.Entry(tab2)
amount_entry.pack()

tk.Label(tab2, text="Type").pack()
type_var = tk.StringVar()
type_dropdown = ttk.Combobox(tab2, textvariable=type_var, values=["+", "-"])
type_dropdown.pack()

tk.Label(tab2, text="Date").pack()
date_entry = tk.Entry(tab2)
date_entry.pack()

tk.Button(tab2, text="Today", command=set_today).pack(pady=5)

tk.Label(tab2, text="Method").pack()
method_var = tk.StringVar()
method_dropdown = ttk.Combobox(tab2, textvariable=method_var,
                              values=["Cash", "Card", "Check", "Other"])
method_dropdown.pack()

tk.Button(tab2, text="Save Entry", command=save_entry).pack(pady=10)

refresh_dashboard()

root.mainloop()
