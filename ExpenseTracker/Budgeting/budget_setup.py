import streamlit as st
import sys
import os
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

def set_budget_ui():
    st.subheader("Set or Edit Monthly Budget")
    username = st.session_state['username']
    
    # Let user select month, default to current
    current_year = datetime.today().year
    current_month = datetime.today().month
    
    col1, col2 = st.columns(2)
    with col1:
        sel_year = st.selectbox("Year", range(current_year - 1, current_year + 3), index=1)
    with col2:
        sel_month = st.selectbox("Month", range(1, 13), index=current_month - 1, format_func=lambda x: calendar.month_name[x])
        
    target_month_str = f"{sel_year}-{sel_month:02d}"
    display_month = f"{calendar.month_name[sel_month]} {sel_year}"
    
    # Check if budget already exists
    existing_budget = db.get_monthly_budget(username, target_month_str)
    
    if existing_budget is not None:
        st.info(f"Current budget for {display_month} is **₹{existing_budget:.2f}**")
    else:
        st.info(f"No budget set for {display_month}")
        
    with st.form("set_budget_form"):
        new_limit = st.number_input(
            "Budget Limit (₹)", 
            min_value=0.0, 
            value=float(existing_budget) if existing_budget else 1000.0,
            step=50.0,
            format="%.2f"
        )
        submit = st.form_submit_button("Save Budget")
        
        if submit:
            if new_limit <= 0:
                st.error("Budget must be greater than zero.")
            else:
                if db.set_monthly_budget(username, target_month_str, new_limit):
                    st.success(f"Budget for {display_month} saved successfully!")
                    st.rerun()
                else:
                    st.error("Failed to save budget.")

def track_budget_ui():
    st.subheader("Track Remaining Budget")
    username = st.session_state['username']
    
    current_month_str = get_current_month_str()
    display_month = format_month_str(current_month_str)
    
    budget_limit = db.get_monthly_budget(username, current_month_str)
    
    if budget_limit is None:
        st.warning(f"You have not set a budget for {display_month}. Please set one first.")
        return
        
    total_spent = db.get_monthly_expenses_total(username, current_month_str)
    remaining = budget_limit - total_spent
    
    # Calculate percentage
    percentage_used = min(100, max(0, (total_spent / budget_limit) * 100))
    
    st.write(f"### Overview for {display_month}")
    
    # Use columns for nice metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Budget Limit", f"₹{budget_limit:.2f}")
    m2.metric("Total Spent", f"₹{total_spent:.2f}")
    
    # Color remaining amount based on status
    if remaining < 0:
        m3.metric("Remaining", f"₹{remaining:.2f}", delta="Exceeded", delta_color="inverse")
    elif percentage_used >= 80:
        m3.metric("Remaining", f"₹{remaining:.2f}", delta="Warning", delta_color="off")
    else:
        m3.metric("Remaining", f"₹{remaining:.2f}", delta="On Track")
        
    # Visual progress bar
    st.write("---")
    st.write("**Budget Usage:**")
    
    # Streamlit progress bar accepts 0.0 to 1.0
    progress_val = percentage_used / 100.0
    
    # Color code progress bar via markdown/HTML if we want, but Streamlit native is easiest
    if percentage_used >= 100:
        st.error(f"You have exceeded your budget by ₹{abs(remaining):.2f}!")
        st.progress(1.0)
    elif percentage_used >= 80:
        st.warning(f"You have used {percentage_used:.1f}% of your budget. Be careful!")
        st.progress(progress_val)
    else:
        st.success(f"You have used {percentage_used:.1f}% of your budget. Looking good!")
        st.progress(progress_val)

def show_budgeting_ui():
    tab1, tab2 = st.tabs(["Set Monthly Budget", "Track Remaining Budget"])
    
    with tab1:
        set_budget_ui()
    with tab2:
        track_budget_ui()
