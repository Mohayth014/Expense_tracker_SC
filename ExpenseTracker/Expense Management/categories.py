import streamlit as st
import sys
import os
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db

# Predefined categories available to all users
PREDEFINED_CATEGORIES = ["Food", "Transport", "Utilities", "Entertainment", "Health", "Shopping", "Other"]

def get_all_user_categories(username):
    """Returns a list of all categories (predefined + custom) for a user."""
    custom_cats = db.get_custom_categories(username)
    custom_cat_names = [cat['name'] for cat in custom_cats]
    # Combine and deduplicate just in case, though we try to prevent duplicates on insert
    return sorted(list(set(PREDEFINED_CATEGORIES + custom_cat_names)))

def view_predefined_categories():
    st.subheader("Predefined Categories")
    st.write("These categories are available by default:")
    
    # Display nicely using columns or pills if available, but simple text works too
    cols = st.columns(4)
    for i, cat in enumerate(PREDEFINED_CATEGORIES):
        cols[i % 4].info(cat)

def create_custom_category():
    st.subheader("Create Custom Category")
    with st.form("custom_category_form"):
        new_category = st.text_input("Category Name")
        submit = st.form_submit_button("Add Category")
        
        if submit:
            if not new_category.strip():
                st.error("Category name cannot be empty.")
            elif new_category.strip().lower() in [c.lower() for c in PREDEFINED_CATEGORIES]:
                st.warning("This category already exists as a predefined category.")
            else:
                cat_data = {
                    "username": st.session_state['username'],
                    "name": new_category.strip()
                }
                if db.add_custom_category(cat_data):
                    st.success(f"Category '{new_category}' added successfully!")
                else:
                    st.error("Category already exists or an error occurred.")

def filter_expenses_by_category():
    st.subheader("Filter Expenses by Category")
    username = st.session_state['username']
    all_categories = get_all_user_categories(username)
    
    selected_category = st.selectbox("Select Category to Filter", ["All"] + all_categories)
    
    expenses = db.get_user_expenses(username)
    
    if not expenses:
        st.info("No expenses found.")
        return

    # Filter based on selection
    if selected_category != "All":
        filtered_expenses = [exp for exp in expenses if exp.get('category') == selected_category]
    else:
        filtered_expenses = expenses
        
    if filtered_expenses:
        # Convert to dataframe for nice display
        df = pd.DataFrame(filtered_expenses)
        # Format date if exists, select specific columns
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date']).dt.date
        
        display_df = df[['date', 'category', 'description', 'amount']]
        display_df.columns = ['Date', 'Category', 'Description', 'Amount (₹)']
        
        st.dataframe(display_df, use_container_width=True)
        
        # Show total
        total = sum(exp.get('amount', 0) for exp in filtered_expenses)
        st.write(f"**Total for {selected_category}:** ₹{total:.2f}")
    else:
        st.info(f"No expenses found for category: {selected_category}")

def show_categories_ui():
    tab1, tab2, tab3 = st.tabs(["View Categories", "Create Custom", "Filter Expenses"])
    
    with tab1:
        view_predefined_categories()
        st.divider()
        st.subheader("Your Custom Categories")
        custom_cats = db.get_custom_categories(st.session_state['username'])
        if custom_cats:
            cols = st.columns(4)
            for i, cat in enumerate(custom_cats):
                cols[i % 4].success(cat['name'])
        else:
            st.write("You haven't created any custom categories yet.")
            
    with tab2:
        create_custom_category()
        
    with tab3:
        filter_expenses_by_category()
