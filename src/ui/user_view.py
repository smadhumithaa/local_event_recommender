import streamlit as st
from src.user.preference_manager import PreferenceManager
from src.user.feedback_manager import FeedbackManager
from src.data_manager.database import SessionLocal
from src.data_manager.models import Category

def render_user_view():
    st.header("My Profile")
    user = st.session_state['user']
    st.write(f"**Username:** {user.username}")
    st.write(f"**Email:** {user.email}")
    
    tab1, tab2, tab3 = st.tabs(["My Interests", "Favorites", "Social"])
    
    pm = PreferenceManager()
    fm = FeedbackManager()
    user_id = st.session_state['user_id']

    with tab1:
        st.subheader("Manage Preferences")
        session = SessionLocal()
        categories = session.query(Category).all()
        cat_names = [c.name for c in categories]
        session.close()
        
        current_prefs = pm.get_user_preferences(user_id)
        
        # Display current weights slider
        updates = {}
        for cat in cat_names:
            weight = current_prefs.get(cat, 0.5) # Default 0.5
            new_val = st.slider(f"{cat}", 0.0, 5.0, float(weight), key=f"pref_{cat}")
            if new_val != weight:
                updates[cat] = new_val
                
        if st.button("Save Preferences"):
            for cat, val in updates.items():
                pm.set_preference(user_id, cat, val)
            st.success("Preferences updated!")
            
    with tab2:
        st.subheader("My Favorites")
        favorites = fm.get_favorites(user_id)
        if favorites:
            for event in favorites:
                col_f1, col_f2 = st.columns([4, 1])
                with col_f1:
                    st.write(f"**{event.title}**")
                with col_f2:
                    if st.button("Details", key=f"fav_{event.id}"):
                        st.session_state['selected_event_id'] = event.id
                        st.session_state['current_page'] = "Details"
                        st.rerun()
        else:
            st.write("No favorites yet.")

    with tab3:
        st.subheader("My Connections")
        st.info("Social graph features coming soon! (Mockup)")
        st.write("**Friends:** 0")
        st.button("Find Friends")
