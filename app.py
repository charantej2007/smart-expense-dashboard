import streamlit as st
import pandas as pd
from datetime import date, datetime
import os

# CSV file
DATA_FILE = "expenses.csv"

# Load existing expenses
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE)
else:
    df = pd.DataFrame(columns=["ID", "Date", "Amount", "Category", "Description"])
    df.to_csv(DATA_FILE, index=False)

# Auto-increment ID
if "last_id" not in st.session_state:
    st.session_state.last_id = df["ID"].max() if not df.empty else 0

# App title
st.title("💰 Smart Expense Tracker Dashboard")

# ---------- Sidebar: Add Expense ----------
st.sidebar.header("Add New Expense")
expense_date = st.sidebar.date_input("Date", value=date.today())
expense_amount = st.sidebar.number_input("Amount", min_value=0.0, step=0.01)
expense_category = st.sidebar.text_input("Category", "Misc")
expense_desc = st.sidebar.text_input("Description", "")

if st.sidebar.button("Add Expense"):
    st.session_state.last_id += 1
    new_expense = pd.DataFrame({
        "ID": [st.session_state.last_id],
        "Date": [expense_date],
        "Amount": [expense_amount],
        "Category": [expense_category],
        "Description": [expense_desc]
    })
    df = pd.concat([df, new_expense], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)
    st.success(f"Expense added: ₹{expense_amount:.2f} for {expense_category} on {expense_date}")

# ---------- Main Dashboard ----------
st.header("All Expenses")
st.dataframe(df)

# ---------- Filter by Month & Year ----------
st.header("Filter Expenses")
col1, col2 = st.columns(2)
month = col1.selectbox("Month", list(range(1, 13)), index=date.today().month-1)
year_options = sorted(df['Date'].apply(lambda x: int(str(x)[:4])).unique())
if not year_options:
    year_options = [date.today().year]
year = col2.selectbox("Year", year_options)

filtered_df = df[pd.to_datetime(df['Date']).dt.month == month]
filtered_df = filtered_df[pd.to_datetime(filtered_df['Date']).dt.year == year]
st.dataframe(filtered_df)

# ---------- Monthly Total ----------
monthly_total = filtered_df['Amount'].sum()
st.metric("💵 Monthly Total", f"₹{monthly_total:.2f}")

# ---------- Category-wise Totals ----------
st.header("Category-wise Totals")
category_totals = filtered_df.groupby("Category")["Amount"].sum().reset_index()
st.table(category_totals)

# Bar chart for categories
st.subheader("📊 Spending by Category")
if not category_totals.empty:
    st.bar_chart(data=category_totals.set_index("Category"))

# ---------- Delete Expense ----------
st.header("Delete Expense")
if not df.empty:
    delete_id = st.number_input("Enter Expense ID to delete", min_value=int(df["ID"].min()), step=1)
    if st.button("Delete Expense"):
        if int(delete_id) in df["ID"].values:
            df = df[df["ID"] != int(delete_id)]
            df.to_csv(DATA_FILE, index=False)
            st.success(f"Expense with ID {delete_id} deleted successfully!")
        else:
            st.error("Expense ID not found.")
else:
    st.info("No expenses to delete.")
