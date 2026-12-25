# Python Expense Tracker

A personal finance dashboard built with **Python**, **Streamlit**, **SQLite**, and **Pandas**. Track income and expenses, review spending patterns, and export records to CSV.

## Features

- Record income and expense transactions
- Categorize transactions and add descriptions
- Dashboard with income, expenses, and current balance
- Visualize expenses by category and daily spending
- Filter transaction history by type and category
- Export filtered transactions as CSV
- Delete incorrect records with a confirmation step
- Persistent local SQLite storage

## Getting started

Requires Python 3.9 or newer.

```bash
git clone https://github.com/Abdulmalik2k23cse7-cmd/Python-Expense-Tracker.git
cd Python-Expense-Tracker
python -m venv .venv
```

Activate the virtual environment:

- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

Install and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app creates `expenses.db` automatically in the project folder.

## Project structure

```
Python-Expense-Tracker/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Built with

- Python
- Streamlit
- SQLite
- Pandas

## Ideas for future development

- Monthly budgets and budget alerts
- Recurring transactions
- Multi-currency support
- Password-protected user accounts
- PDF reports and month-to-month comparisons

## License

Educational and portfolio project.
