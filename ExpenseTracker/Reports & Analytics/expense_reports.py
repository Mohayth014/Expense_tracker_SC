import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db

def fetch_and_prepare_data(username):
    expenses = db.get_user_expenses(username)
    if not expenses:
        return pd.DataFrame()
        
    df = pd.DataFrame(expenses)
    df['date'] = pd.to_datetime(df['date'])
    df['month_year'] = df['date'].dt.to_period('M').astype(str)
    df['year'] = df['date'].dt.year.astype(str)
    return df

def monthly_summary_ui():
    st.subheader("Monthly Summary")
    df = fetch_and_prepare_data(st.session_state['username'])
    
    if df.empty:
        st.info("No expenses found to generate a report.")
        return
        
    # Group by month and calculate totals
    monthly_totals = df.groupby('month_year')['amount'].sum().reset_index()
    monthly_totals.columns = ['Month', 'Total Spent (₹)']
    monthly_totals = monthly_totals.sort_values(by='Month', ascending=False)
    
    st.dataframe(monthly_totals, use_container_width=True, hide_index=True)
    
    # Show detailed breakdown for a selected month
    st.write("---")
    selected_month = st.selectbox("View details for month:", monthly_totals['Month'].tolist())
    
    month_data = df[df['month_year'] == selected_month]
    category_totals = month_data.groupby('category')['amount'].sum().reset_index()
    category_totals.columns = ['Category', 'Amount Spent (₹)']
    
    st.write(f"**Category Breakdown for {selected_month}**")
    st.dataframe(category_totals, use_container_width=True, hide_index=True)

def yearly_summary_ui():
    st.subheader("Yearly Summary")
    df = fetch_and_prepare_data(st.session_state['username'])
    
    if df.empty:
        st.info("No expenses found to generate a report.")
        return
        
    # Group by year and calculate totals
    yearly_totals = df.groupby('year')['amount'].sum().reset_index()
    yearly_totals.columns = ['Year', 'Total Spent (₹)']
    yearly_totals = yearly_totals.sort_values(by='Year', ascending=False)
    
    st.dataframe(yearly_totals, use_container_width=True, hide_index=True)

def filter_by_date_range_ui():
    st.subheader("Filter Reports by Date Range")
    df = fetch_and_prepare_data(st.session_state['username'])
    
    if df.empty:
        st.info("No expenses found to generate a report.")
        return
        
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=datetime.today().replace(day=1))
    with col2:
        end_date = st.date_input("End Date", value=datetime.today())
        
    if start_date > end_date:
        st.error("Start Date must be before End Date.")
        return
        
    # Convert input dates to pandas datetime for filtering
    start_dt = pd.to_datetime(start_date)
    end_dt = pd.to_datetime(end_date)
    
    # Filter dataframe
    mask = (df['date'] >= start_dt) & (df['date'] <= end_dt)
    filtered_df = df.loc[mask].copy()
    
    if filtered_df.empty:
        st.info(f"No expenses found between {start_date} and {end_date}.")
        return
        
    st.write(f"### Report: {start_date} to {end_date}")
    
    total_spent = filtered_df['amount'].sum()
    st.metric("Total Spent in Period", f"₹{total_spent:.2f}")
    
    st.write("**Expense Records**")
    display_df = filtered_df[['date', 'category', 'description', 'amount']].copy()
    display_df['date'] = display_df['date'].dt.date
    display_df.columns = ['Date', 'Category', 'Description', 'Amount (₹)']
    st.dataframe(display_df.sort_values(by='Date', ascending=False), use_container_width=True, hide_index=True)

def show_expense_reports_ui():
    tab1, tab2, tab3 = st.tabs(["Monthly Summary", "Yearly Summary", "Filter by Date"])
    
    with tab1:
        monthly_summary_ui()
    with tab2:
        yearly_summary_ui()
    with tab3:
        filter_by_date_range_ui()
