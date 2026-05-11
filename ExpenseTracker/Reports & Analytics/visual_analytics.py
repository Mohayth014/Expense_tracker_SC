import streamlit as st
import sys
import os
import pandas as pd
import plotly.express as px

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db

def fetch_data(username):
    expenses = db.get_user_expenses(username)
    if not expenses:
        return pd.DataFrame()
    df = pd.DataFrame(expenses)
    df['date'] = pd.to_datetime(df['date'])
    return df

def pie_chart_by_category_ui():
    st.subheader("Spending by Category")
    df = fetch_data(st.session_state['username'])
    
    if df.empty:
        st.info("No data available for visualization.")
        return

    # Aggregate by category
    cat_df = df.groupby('category')['amount'].sum().reset_index()
    
    fig = px.pie(cat_df, values='amount', names='category', title='Total Spending Distribution',
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig, use_container_width=True)

def bar_chart_by_month_ui():
    st.subheader("Monthly Spending Comparison")
    df = fetch_data(st.session_state['username'])
    
    if df.empty:
        st.info("No data available for visualization.")
        return

    # Aggregate by month
    df['month_year'] = df['date'].dt.to_period('M').astype(str)
    monthly_df = df.groupby('month_year')['amount'].sum().reset_index()
    monthly_df = monthly_df.sort_values('month_year')

    fig = px.bar(monthly_df, x='month_year', y='amount', title='Monthly Expense Totals',
                 labels={'month_year': 'Month', 'amount': 'Total Spent (₹)'},
                 color_discrete_sequence=['#4CAF50'])
    st.plotly_chart(fig, use_container_width=True)

def spending_trends_ui():
    st.subheader("Spending Trends Over Time")
    df = fetch_data(st.session_state['username'])
    
    if df.empty:
        st.info("No data available for visualization.")
        return

    # Aggregate by date for daily trend
    daily_df = df.groupby(df['date'].dt.date)['amount'].sum().reset_index()
    daily_df = daily_df.sort_values('date')

    fig = px.line(daily_df, x='date', y='amount', title='Daily Spending Trend',
                  labels={'date': 'Date', 'amount': 'Spent (₹)'},
                  markers=True)
    fig.update_traces(line_color='#FF9800')
    st.plotly_chart(fig, use_container_width=True)

def show_visual_analytics_ui():
    tab1, tab2, tab3 = st.tabs(["Pie Chart (Category)", "Bar Chart (Monthly)", "Spending Trends"])
    
    with tab1:
        pie_chart_by_category_ui()
    with tab2:
        bar_chart_by_month_ui()
    with tab3:
        spending_trends_ui()
