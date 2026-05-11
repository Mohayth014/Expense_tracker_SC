import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime
import calendar

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db

def get_current_month_str():
    return datetime.today().strftime("%Y-%m")

def format_month_str(month_str):
    year, month = month_str.split('-')
    month_name = calendar.month_name[int(month)]
    return f"{month_name} {year}"

def show_dashboard_summary(username):
    current_month_str = get_current_month_str()
    display_month = format_month_str(current_month_str)
    
    # 1. Fetch Budget and Expenses
    budget_limit = db.get_monthly_budget(username, current_month_str)
    total_spent = db.get_monthly_expenses_total(username, current_month_str)
    
    # 2. Key Metrics Row
    st.markdown(f"### 📊 Financial Overview - {display_month}")
    
    m1, m2, m3 = st.columns(3)
    
    # Budget Limit
    if budget_limit is not None:
        m1.metric("Monthly Budget", f"₹{budget_limit:,.2f}")
    else:
        m1.metric("Monthly Budget", "Not Set")
        st.warning(f"No budget set for {display_month}. Go to 'Budgeting' to set one.")
    
    # Total Spent
    m2.metric("Total Spent", f"₹{total_spent:,.2f}")
    
    # Remaining Budget
    if budget_limit is not None:
        remaining = budget_limit - total_spent
        delta_color = "normal" if remaining >= 0 else "inverse"
        status = "Remaining" if remaining >= 0 else "Overspent"
        m3.metric(status, f"₹{abs(remaining):,.2f}", delta=f"{remaining:,.2f}", delta_color=delta_color)
    else:
        m3.metric("Remaining", "N/A")

    st.write("---")

    # 3. Budget Progress Bar
    if budget_limit and budget_limit > 0:
        percentage_used = (total_spent / budget_limit) * 100
        progress_val = min(1.0, total_spent / budget_limit)
        
        st.write(f"**Budget Usage: {percentage_used:.1f}%**")
        if percentage_used >= 100:
            st.error("You have exceeded your monthly budget!")
            st.progress(1.0)
        elif percentage_used >= 80:
            st.warning("Approaching budget limit!")
            st.progress(progress_val)
        else:
            st.progress(progress_val)
    
    # 4. Two Column Layout for Recent Transactions and Insights
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 📝 Recent Transactions")
        expenses = db.get_user_expenses(username)
        if expenses:
            df = pd.DataFrame(expenses)
            df['date'] = pd.to_datetime(df['date'])
            # Sort by date descending
            df = df.sort_values(by='date', ascending=False).head(5)
            
            # Format display
            display_df = df[['date', 'category', 'amount', 'description']].copy()
            display_df['date'] = display_df['date'].dt.strftime('%Y-%m-%d')
            display_df['amount'] = display_df['amount'].apply(lambda x: f"₹{x:,.2f}")
            
            st.table(display_df)
        else:
            st.info("No transactions found. Start by adding some in 'Expense CRUD'!")

    with col2:
        st.markdown("#### 💡 Quick Insights")
        if expenses:
            df = pd.DataFrame(expenses)
            # Filter for current month
            df['date'] = pd.to_datetime(df['date'])
            current_month_df = df[df['date'].dt.strftime('%Y-%m') == current_month_str]
            
            if not current_month_df.empty:
                # Top Category
                top_cat = current_month_df.groupby('category')['amount'].sum().idxmax()
                top_amt = current_month_df.groupby('category')['amount'].sum().max()
                
                st.info(f"**Top Category:**\n{top_cat} (₹{top_amt:,.2f})")
                
                # Average Expense
                avg_exp = current_month_df['amount'].mean()
                st.info(f"**Avg. Transaction:**\n₹{avg_exp:,.2f}")
            else:
                st.info("No data for this month yet.")
        else:
            st.info("No insights available yet.")

if __name__ == "__main__":
    # For testing purposes if run directly
    pass
