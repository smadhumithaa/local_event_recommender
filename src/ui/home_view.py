import streamlit as st
from src.recommendation.recommender import RecommendationEngine
from src.recommendation.trending import get_trending_events
from src.user.preference_manager import PreferenceManager

def render_home_view():
    st.header(f"Welcome, {st.session_state['user'].username}!")
    
    re = RecommendationEngine()
    pm = PreferenceManager()
    
    # User Preferences Check
    user_id = st.session_state['user_id']
    prefs = pm.get_user_preferences(user_id)
    if not prefs:
        st.info("Tip: Go to 'Profile' to set your interests for better recommendations!")

    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Recommended for You")
        # Simulating location for now or using default
        recommendations = re.get_recommendations(user_id, top_n=5)
        
        if recommendations:
            for event in recommendations:
                with st.expander(f"{event.title} - {event.category.name if event.category else 'Event'}", expanded=True):
                    st.write(event.description[:100] + "...")
                    st.write(f"**Venue:** {event.venue.name if event.venue else 'Unknown'}")
                    st.write(f"**Price:** ${event.price}")
                    if st.button("View Details", key=f"rec_{event.id}"):
                        st.session_state['selected_event_id'] = event.id
                        st.session_state['current_page'] = "Details"
                        st.rerun()
        else:
            st.write("No specific recommendations yet. Explore more events!")

    with col2:
        st.subheader("Trending Now")
        trending = get_trending_events(limit=5)
        for event in trending:
            st.metric(label=event.category.name if event.category else "Event", value=event.title)
            if st.button("Check it out", key=f"trend_{event.id}"):
                st.session_state['selected_event_id'] = event.id
                st.session_state['current_page'] = "Details"
                st.rerun()
