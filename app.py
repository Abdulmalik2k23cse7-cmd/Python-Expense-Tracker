"""Personal Expense Tracker: Streamlit + SQLite."""
from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).with_name("expenses.db")
CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Health", "Education", "Entertainment", "Other"]


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize() -> None:
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_type TEXT NOT NULL CHECK(entry_type IN ('Income', 'Expense')),
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                transaction_date TEXT NOT NULL
            )
        """)
        conn.commit()


def add_transaction(entry_type: str, amount: float, category: str, description: str, day: date) -> None:
    with db() as conn:
        conn.execute(
            """INSERT INTO transactions(entry_type, amount, category, description, transaction_date)
               VALUES (?, ?, ?, ?, ?)""",
            (entry_type, amount, category, description.strip(), day.isoformat()),
        )


def load_transactions() -> pd.DataFrame:
    with db() as conn:
        return pd.read_sql_query(
            "SELECT id, entry_type, amount, category, description, transaction_date FROM transactions ORDER BY transaction_date DESC, id DESC",
            conn,
        )


def delete_transaction(transaction_id: int) -> None:
    with db() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))


def main() -> None:
    st.set_page_config(page_title="Expense Tracker", page_icon="💸", layout="wide")
    initialize()
    st.title("💸 Personal Expense Tracker")
    st.caption("Record income and spending, understand your habits, and export your transactions.")

    data = load_transactions()
    income = float(data.loc[data.entry_type == "Income", "amount"].sum()) if not data.empty else 0.0
    expenses = float(data.loc[data.entry_type == "Expense", "amount"].sum()) if not data.empty else 0.0
    balance = income - expenses

    a, b, c = st.columns(3)
    a.metric("Total income", f"{income:,.2f}")
    b.metric("Total expenses", f"{expenses:,.2f}")
    c.metric("Current balance", f"{balance:,.2f}", delta=f"{balance:,.2f}")

    page = st.sidebar.radio("Navigate", ["Dashboard", "Add transaction", "Transactions", "Manage records"])

    if page == "Dashboard":
        st.subheader("Spending overview")
        if data.empty:
            st.info("No transactions yet. Add income or an expense to get started.")
            return
        expenses_data = data[data.entry_type == "Expense"].copy()
        if not expenses_data.empty:
            left, right = st.columns(2)
            with left:
                st.markdown("**Expenses by category**")
                by_category = expenses_data.groupby("category")["amount"].sum().sort_values(ascending=False)
                st.bar_chart(by_category)
            with right:
                st.markdown("**Daily spending**")
                daily = expenses_data.groupby("transaction_date")["amount"].sum()
                st.line_chart(daily)
        else:
            st.info("Add an expense to see spending charts.")
        st.markdown("**Recent activity**")
        st.dataframe(data.head(10), use_container_width=True, hide_index=True)

    elif page == "Add transaction":
        st.subheader("Record a transaction")
        with st.form("transaction_form", clear_on_submit=True):
            entry_type = st.radio("Transaction type", ["Expense", "Income"], horizontal=True)
            amount = st.number_input("Amount", min_value=0.01, value=100.0, step=10.0)
            category = st.selectbox("Category", CATEGORIES if entry_type == "Expense" else ["Salary", "Business", "Gift", "Investment", "Other"])
            description = st.text_input("Description (optional)")
            day = st.date_input("Date", value=date.today(), max_value=date.today())
            submitted = st.form_submit_button("Save transaction", type="primary")
        if submitted:
            add_transaction(entry_type, float(amount), category, description, day)
            st.success("Transaction saved.")
            st.rerun()

    elif page == "Transactions":
        st.subheader("Transaction history")
        if data.empty:
            st.info("No records found.")
        else:
            types = st.multiselect("Filter by type", ["Income", "Expense"], default=["Income", "Expense"])
            categories = sorted(data.category.unique().tolist())
            chosen_categories = st.multiselect("Filter by category", categories, default=categories)
            filtered = data[data.entry_type.isin(types) & data.category.isin(chosen_categories)]
            st.dataframe(filtered, use_container_width=True, hide_index=True)
            st.download_button(
                "Download filtered CSV",
                filtered.to_csv(index=False).encode("utf-8"),
                file_name="transactions.csv",
                mime="text/csv",
            )

    elif page == "Manage records":
        st.subheader("Delete a transaction")
        if data.empty:
            st.info("There are no transactions to manage.")
        else:
            labels = {
                f'#{int(row.id)} | {row.transaction_date} | {row.entry_type} | {row.category} | {row.amount:,.2f}': int(row.id)
                for row in data.itertuples()
            }
            selected = st.selectbox("Select record", list(labels))
            st.warning("Deleting a record cannot be undone.")
            confirm = st.checkbox("I understand and want to delete this record")
            if st.button("Delete selected transaction", disabled=not confirm, type="primary"):
                delete_transaction(labels[selected])
                st.success("Transaction deleted.")
                st.rerun()


if __name__ == "__main__":
    main()
