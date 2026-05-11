import streamlit as st
from streamlit_option_menu import option_menu
import sys
import os

# Add the module folders to the python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'User Management'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'Expense Management'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'Budgeting'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'Reports & Analytics'))

from auth import show_auth_tabs, logout
from profile_manager import show_profile_manager
from expense_crud import show_expense_crud_ui
from categories import show_categories_ui
from budget_setup import show_budgeting_ui
from alerts import check_budget_alerts
from expense_reports import show_expense_reports_ui
from visual_analytics import show_visual_analytics_ui
from dashboard_widgets import show_dashboard_summary

# Application Configuration
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a clean and neat UI
st.markdown("""
<style>
    /* Styling for buttons */
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 10px 24px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #45a049;
        box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
    }
    /* Main title styling */
    h1 {
        color: #2E4053;
        font-family: 'Inter', sans-serif;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = None

def main():
    if not st.session_state['logged_in']:
        st.title("Expense Tracker - Welcome")
        st.write("Please login or register to continue.")
        show_auth_tabs()
    else:
        # Sidebar Navigation with option_menu
        with st.sidebar:
            st.title(f"Welcome, {st.session_state['username']}!")
            st.write("---")
            
            menu_selection = option_menu(
                menu_title="Main Menu",
                options=["Dashboard", "Expense CRUD", "Categories", "Budgeting", "Reports & Analytics", "Profile Management"],
                icons=["house", "cash-coin", "tags", "wallet2", "bar-chart", "person"],
                menu_icon="cast",
                default_index=0,
                styles={
                    "container": {"padding": "5!important", "background-color": "transparent"},
                    "icon": {"color": "orange", "font-size": "25px"}, 
                    "nav-link": {"font-size": "16px", "text-align": "left", "margin":"0px", "--hover-color": "#eee"},
                    "nav-link-selected": {"background-color": "#4CAF50"},
                }
            )
            
            st.write("---")
            if st.button("Logout"):
                logout()

        # Main Content Area
        if menu_selection == "Dashboard":
            check_budget_alerts()
            show_dashboard_summary(st.session_state['username'])
            
        elif menu_selection == "Expense CRUD":
            st.title("Expense Management")
            show_expense_crud_ui()
            
        elif menu_selection == "Categories":
            st.title("Category Management")
            show_categories_ui()
            
        elif menu_selection == "Budgeting":
            st.title("Budget Setup & Alerts")
            show_budgeting_ui()
            
        elif menu_selection == "Reports & Analytics":
            st.title("Reports & Visual Analytics")
            report_tab, visual_tab = st.tabs(["Data Reports", "Visual Analytics"])
            with report_tab:
                show_expense_reports_ui()
            with visual_tab:
                show_visual_analytics_ui()

        elif menu_selection == "Profile Management":
            st.title("User Settings")
            show_profile_manager()

if __name__ == "__main__":
    main()

