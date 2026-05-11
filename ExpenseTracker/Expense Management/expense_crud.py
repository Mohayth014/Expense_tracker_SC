import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db
from categories import get_all_user_categories

def add_expense_ui():
    st.subheader("Add New Expense")
    username = st.session_state['username']
    all_categories = get_all_user_categories(username)
    
    with st.form("add_expense_form"):
        amount = st.number_input("Amount (₹)", min_value=0.01, format="%.2f")
        description = st.text_input("Description (e.g., Lunch at subway)")
        category = st.selectbox("Category", all_categories)
        date = st.date_input("Date", value=datetime.today())
        
        submit = st.form_submit_button("Add Expense")
        
        if submit:
            if not description.strip():
                st.error("Description cannot be empty.")
            else:
                expense_data = {
                    "username": username,
                    "amount": amount,
                    "description": description.strip(),
                    "category": category,
                    "date": datetime.combine(date, datetime.min.time()) # Store as datetime
                }
                if db.insert_expense(expense_data):
                    st.success("Expense added successfully!")
                else:
                    st.error("Failed to add expense.")

def view_expenses_ui():
    st.subheader("Your Expenses")
    username = st.session_state['username']
    expenses = db.get_user_expenses(username)
    
    if not expenses:
        st.info("You have no expenses recorded yet.")
        return
        
    df = pd.DataFrame(expenses)
    # Process dataframe for display
    df['_id'] = df['_id'].astype(str) # Convert ObjectId to string
    df['date'] = pd.to_datetime(df['date']).dt.date
    
    # Reorder and rename columns for display
    display_df = df[['date', 'category', 'description', 'amount']]
    display_df.columns = ['Date', 'Category', 'Description', 'Amount (₹)']
    
    # Display the dataframe
    st.dataframe(display_df, use_container_width=True)
    
    # Simple summary
    total_spent = df['amount'].sum()
    st.write(f"**Total Expenses:** ₹{total_spent:.2f}")

def edit_expense_ui():
    st.subheader("Edit Expense")
    username = st.session_state['username']
    expenses = db.get_user_expenses(username)
    
    if not expenses:
        st.info("No expenses to edit.")
        return
        
    # Create a nice format for selection
    expense_options = {str(exp['_id']): f"{exp['date'].strftime('%Y-%m-%d')} - {exp['category']} - ₹{exp['amount']:.2f} - {exp['description']}" 
                       for exp in expenses}
                       
    selected_id = st.selectbox("Select Expense to Edit", options=list(expense_options.keys()), 
                               format_func=lambda x: expense_options[x])
                               
    if selected_id:
        # Find the selected expense
        selected_exp = next(exp for exp in expenses if str(exp['_id']) == selected_id)
        all_categories = get_all_user_categories(username)
        
        # Ensure the category is in the list (fallback in case category was deleted)
        cat_index = all_categories.index(selected_exp['category']) if selected_exp['category'] in all_categories else 0
        
        with st.form("edit_expense_form"):
            new_amount = st.number_input("Amount (₹)", min_value=0.01, value=float(selected_exp['amount']), format="%.2f")
            new_desc = st.text_input("Description", value=selected_exp['description'])
            new_cat = st.selectbox("Category", all_categories, index=cat_index)
            new_date = st.date_input("Date", value=selected_exp['date'].date() if isinstance(selected_exp['date'], datetime) else pd.to_datetime(selected_exp['date']).date())
            
            submit = st.form_submit_button("Update Expense")
            
            if submit:
                if not new_desc.strip():
                    st.error("Description cannot be empty.")
                else:
                    update_data = {
                        "amount": new_amount,
                        "description": new_desc.strip(),
                        "category": new_cat,
                        "date": datetime.combine(new_date, datetime.min.time())
                    }
                    if db.update_expense(selected_id, update_data):
                        st.success("Expense updated successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to update expense.")

def delete_expense_ui():
    st.subheader("Delete Expense")
    username = st.session_state['username']
    expenses = db.get_user_expenses(username)
    
    if not expenses:
        st.info("No expenses to delete.")
        return
        
    expense_options = {str(exp['_id']): f"{exp['date'].strftime('%Y-%m-%d')} - {exp['category']} - ₹{exp['amount']:.2f} - {exp['description']}" 
                       for exp in expenses}
                       
    selected_id = st.selectbox("Select Expense to Delete", options=list(expense_options.keys()), 
                               format_func=lambda x: expense_options[x])
                               
    if selected_id:
        st.warning("Are you sure you want to delete this expense? This action cannot be undone.")
        if st.button("Delete Expense", type="primary"):
            if db.delete_expense(selected_id):
                st.success("Expense deleted successfully!")
                st.rerun()
            else:
                st.error("Failed to delete expense.")

def show_expense_crud_ui():
    tab1, tab2, tab3, tab4 = st.tabs(["Add Expense", "View Expenses", "Edit Expense", "Delete Expense"])
    
    with tab1:
        add_expense_ui()
    with tab2:
        view_expenses_ui()
    with tab3:
        edit_expense_ui()
    with tab4:
        delete_expense_ui()
