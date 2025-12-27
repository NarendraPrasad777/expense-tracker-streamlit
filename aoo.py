import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

# ------------------ CONFIG ------------------
st.set_page_config(page_title="Smart Expense Tracker", layout="wide")

DATA_FILE = "expenses.csv"

# ------------------ LOAD / SAVE ------------------
def load_data():
    try:
        return pd.read_csv(DATA_FILE)
    except FileNotFoundError:
        return pd.DataFrame(columns=["Date", "Category", "Amount", "Description"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

df = load_data()

# ------------------ SIDEBAR ------------------
st.sidebar.title("💰 Expense Tracker")
menu = st.sidebar.radio("Navigation", ["Add Expense", "Dashboard", "Download Report"])

monthly_budget = st.sidebar.number_input("Set Monthly Budget ₹", min_value=0, value=5000)

# ------------------ ADD EXPENSE ------------------
if menu == "Add Expense":
    st.title("➕ Add New Expense")

    col1, col2 = st.columns(2)

    with col1:
        expense_date = st.date_input("Date", date.today())
        category = st.selectbox(
            "Category",
            ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Education", "Health", "Other"]
        )

    with col2:
        amount = st.number_input("Amount ₹", min_value=0.0, format="%.2f")
        description = st.text_input("Description")

    if st.button("Add Expense"):
        new_data = {
            "Date": expense_date,
            "Category": category,
            "Amount": amount,
            "Description": description
        }

        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
        save_data(df)
        st.success("✅ Expense Added Successfully!")

# ------------------ DASHBOARD ------------------
elif menu == "Dashboard":
    st.title("📊 Expense Dashboard")

    if df.empty:
        st.warning("No expenses added yet!")
    else:
        df["Date"] = pd.to_datetime(df["Date"])
        df["Month"] = df["Date"].dt.to_period("M")

        # ------------------ FILTER ------------------
        selected_month = st.selectbox(
            "Select Month",
            sorted(df["Month"].astype(str).unique())
        )

        month_df = df[df["Month"].astype(str) == selected_month]

        total_expense = month_df["Amount"].sum()

        # ------------------ METRICS ------------------
        col1, col2 = st.columns(2)
        col1.metric("💸 Total Expense", f"₹ {total_expense:.2f}")
        col2.metric("📅 Month", selected_month)

        # ------------------ BUDGET ALERT ------------------
        if total_expense > monthly_budget:
            st.error("🚨 Budget Exceeded!")
        else:
            st.success("✅ Within Budget")

        # ------------------ TABLE ------------------
        st.subheader("🧾 Expense Records")
        st.dataframe(month_df)

        # ------------------ CHARTS ------------------
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🥧 Category Distribution")
            category_sum = month_df.groupby("Category")["Amount"].sum()

            fig1, ax1 = plt.subplots()
            ax1.pie(category_sum, labels=category_sum.index, autopct="%1.1f%%", startangle=90)
            ax1.axis("equal")
            st.pyplot(fig1)

        with col2:
            st.subheader("📊 Category Wise Expense")
            fig2, ax2 = plt.subplots()
            category_sum.plot(kind="bar", ax=ax2)
            ax2.set_ylabel("Amount ₹")
            st.pyplot(fig2)

# ------------------ DOWNLOAD ------------------
elif menu == "Download Report":
    st.title("⬇️ Download Expense Report")

    if df.empty:
        st.warning("No data available")
    else:
        st.download_button(
            label="Download CSV",
            data=df.to_csv(index=False),
            file_name="expense_report.csv",
            mime="text/csv"
        )
