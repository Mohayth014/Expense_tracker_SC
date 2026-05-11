import streamlit as st
import sys
import os

# Ensure the parent directory is in the path so we can import database
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db
from auth import hash_password, check_password

def view_profile():
    st.header("My Profile")
    user = db.get_user_by_username(st.session_state['username'])
    if user:
        st.write(f"**Name:** {user.get('name', 'N/A')}")
        st.write(f"**Email:** {user.get('email', 'N/A')}")
        st.write(f"**Username:** {user.get('username')}")
    else:
        st.error("Could not load profile.")

def update_profile():
    st.header("Update Profile")
    user = db.get_user_by_username(st.session_state['username'])
    if user:
        with st.form("update_profile_form"):
            new_name = st.text_input("Full Name", value=user.get('name', ''))
            new_email = st.text_input("Email", value=user.get('email', ''))
            submit = st.form_submit_button("Update Details")

            if submit:
                if not new_name or not new_email:
                    st.error("Name and Email cannot be empty.")
                else:
                    update_data = {"name": new_name, "email": new_email}
                    # Optionally, you might want to check if the new email already exists for another user
                    if db.update_user(st.session_state['username'], update_data):
                        st.success("Profile updated successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to update profile.")
    else:
        st.error("Could not load profile data.")

def change_password():
    st.header("Change Password")
    with st.form("change_password_form"):
        old_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        submit = st.form_submit_button("Change Password")

        if submit:
            user = db.get_user_by_username(st.session_state['username'])
            if user:
                if not check_password(old_password, user['password']):
                    st.error("Current password is incorrect.")
                elif new_password != confirm_password:
                    st.error("New passwords do not match.")
                else:
                    hashed_pw = hash_password(new_password)
                    if db.update_user(st.session_state['username'], {"password": hashed_pw}):
                        st.success("Password changed successfully!")
                    else:
                        st.error("Failed to change password.")
            else:
                st.error("User not found.")

def show_profile_manager():
    tab1, tab2, tab3 = st.tabs(["View Profile", "Update Profile", "Change Password"])
    with tab1:
        view_profile()
    with tab2:
        update_profile()
    with tab3:
        change_password()
