import streamlit as st
from src.user.user_manager import UserManager

def render_auth_view():
    st.header("Login / Register")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    um = UserManager()
    
    with tab1:
        st.subheader("Login")
        l_username = st.text_input("Username", key="l_username")
        
        if st.button("Login"):
            user = um.get_user_by_username(l_username)
            if user:
                st.session_state['user'] = user
                st.session_state['user_id'] = user.id
                st.success(f"Welcome back, {user.username}!")
                st.rerun()
            else:
                st.error("User not found.")
                
    with tab2:
        st.subheader("Register")
        r_username = st.text_input("Username", key="r_username")
        r_email = st.text_input("Email", key="r_email")
        
        if st.button("Register"):
            if r_username and r_email:
                user = um.create_user(r_username, r_email)
                if user:
                    st.session_state['user'] = user
                    st.session_state['user_id'] = user.id
                    st.success("Account created successfully!")
                    st.rerun()
                else:
                    st.error("Username or Email already exists.")
            else:
                st.error("Please fill all fields.")
