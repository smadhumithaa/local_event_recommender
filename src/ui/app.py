import streamlit as st
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.ui.auth_view import render_auth_view
from src.ui.home_view import render_home_view
from src.ui.explore_view import render_explore_view
from src.ui.details_view import render_details_view
from src.ui.user_view import render_user_view

st.set_page_config(page_title="Local Event Recommender", page_icon="📍", layout="wide")

# Session State Initialization
if 'user' not in st.session_state:
    st.session_state['user'] = None
if 'current_page' not in st.session_state:
    st.session_state['current_page'] = "Home"

def main():
    # Sidebar Navigation
    st.sidebar.title("📍 Event Recommender")
    
    if st.session_state['user']:
        menu = ["Home", "Explore", "Profile", "Logout"]
        selection = st.sidebar.radio("Navigation", menu)
        
        if selection == "Logout":
            st.session_state['user'] = None
            st.session_state['user_id'] = None
            st.session_state['current_page'] = "Home"
            st.rerun()
        elif selection != st.session_state.get('nav_selection'): # Only update if changed via sidebar
             st.session_state['current_page'] = selection
             st.session_state['nav_selection'] = selection

        # Main Content Routing
        page = st.session_state['current_page']
        
        if page == "Home":
            render_home_view()
        elif page == "Explore":
            render_explore_view()
        elif page == "Profile":
            render_user_view()
        elif page == "Details":
            render_details_view()
            
    else:
        render_auth_view()

if __name__ == "__main__":
    main()
