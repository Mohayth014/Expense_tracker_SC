import streamlit as st
import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db

def check_budget_alerts():
    """
    Checks the user's current month budget and expenses.
    Returns early if not logged in or no budget set.
    Displays warnings directly to the Streamlit UI.
    """
    if not st.session_state.get('logged_in'):
        return
        
    username = st.session_state.get('username')
    current_month_str = datetime.today().strftime("%Y-%m")
    
    budget_limit = db.get_monthly_budget(username, current_month_str)
    if budget_limit is None:
        return # No budget set, so no alerts to show
        
    total_spent = db.get_monthly_expenses_total(username, current_month_str)
    
    if budget_limit > 0:
        percentage_used = (total_spent / budget_limit) * 100
        
        if percentage_used > 100:
            st.error(f"🚨 **Budget Exceeded Alert:** You have spent **₹{total_spent:.2f}** this month, which exceeds your budget of **₹{budget_limit:.2f}** by **₹{(total_spent - budget_limit):.2f}**!")
        elif percentage_used >= 80:
            st.warning(f"⚠️ **Budget Warning Notification:** You have spent **₹{total_spent:.2f}** ({percentage_used:.1f}%) of your **₹{budget_limit:.2f}** monthly budget. Slow down!")
