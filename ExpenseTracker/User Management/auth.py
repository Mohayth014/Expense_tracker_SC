import streamlit as st
import bcrypt
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from database import db

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def login():
    st.header("Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

        if submit:
            user = db.get_user_by_username(username)
            if user and check_password(password, user['password']):
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.success("Logged in successfully!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

def register():
    st.header("Register")
    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submit = st.form_submit_button("Register")

        if submit:
            if not name or not email or not username or not password:
                st.error("All fields are required!")
            elif password != confirm_password:
                st.error("Passwords do not match!")
            else:
                hashed_pw = hash_password(password)
                user_data = {
                    "name": name,
                    "email": email,
                    "username": username,
                    "password": hashed_pw
                }
                if db.insert_user(user_data):
                    st.success("Registration successful! Please login.")
                else:
                    st.error("Username or Email already exists.")

def logout():
    st.session_state['logged_in'] = False
    st.session_state['username'] = None
    st.success("Logged out successfully!")
    st.rerun()

def password_reset():
    st.header("Password Reset")
    st.write("Enter your registered email and username to reset your password.")
    with st.form("reset_form"):
        email = st.text_input("Email")
        username = st.text_input("Username")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        submit = st.form_submit_button("Reset Password")

        if submit:
            user = db.get_user_by_username(username)
            if user and user.get("email") == email:
                if new_password != confirm_password:
                    st.error("Passwords do not match!")
                else:
                    hashed_pw = hash_password(new_password)
                    if db.update_user(username, {"password": hashed_pw}):
                        st.success("Password reset successfully! You can now login.")
                    else:
                        st.error("Failed to reset password.")
            else:
                st.error("Invalid email or username.")

def show_auth_tabs():
    tab1, tab2, tab3 = st.tabs(["Login", "Register", "Reset Password"])
    with tab1:
        login()
    with tab2:
        register()
    with tab3:
        password_reset()
