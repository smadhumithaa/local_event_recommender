import streamlit as st
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event
from src.user.feedback_manager import FeedbackManager
from src.user.preference_manager import PreferenceManager
from sqlalchemy.orm import joinedload

def render_details_view():
    event_id = st.session_state.get('selected_event_id')
    if not event_id:
        st.error("No event selected.")
        if st.button("Go Back"):
            st.session_state['current_page'] = "Explore"
            st.rerun()
        return

    session = SessionLocal()
    event = session.query(Event).options(
        joinedload(Event.category),
        joinedload(Event.venue)
    ).get(event_id)
    
    if not event:
        st.error("Event not found.")
        session.close()
        return

    # Log View History
    pm = PreferenceManager()
    pm.log_history(st.session_state['user_id'], event.id, 'viewed')

    if st.button("← Back"):
        st.session_state['current_page'] = "Explore" # Or previous page logic
        st.rerun()

    st.title(event.title)
    st.subheader(event.category.name if event.category else "Uncategorized")
    
    col1, col2 = st.columns(2)
    with col1:
        st.image("https://via.placeholder.com/600x400?text=Event+Image", use_container_width=True)
    with col2:
        st.write(f"**Date:** {event.start_time.strftime('%A, %d %B %Y')}")
        st.write(f"**Time:** {event.start_time.strftime('%H:%M')} - {event.end_time.strftime('%H:%M')}")
        st.write(f"**Venue:** {event.venue.name if event.venue else 'Unknown'}")
        st.write(f"**Address:** {event.venue.address if event.venue else ''}")
        st.write(f"**Price:** ${event.price}")
        
    st.markdown("### Description")
    st.write(event.description)

    st.markdown("---")
    
    # Actions
    fm = FeedbackManager()
    user_id = st.session_state['user_id']
    
    # Analytics / Social Proof
    from src.analytics.analytics_manager import AnalyticsManager
    am = AnalyticsManager()
    stats = am.get_event_stats(event.id)
    st.info(f"🔥 Popularity: {stats['views']} views")

    col_act1, col_act2, col_act3 = st.columns(3)
    
    with col_act1:
        # Check if favorite
        favs = fm.get_favorites(user_id)
        is_fav = any(e.id == event.id for e in favs)
        
        if st.button("♥ Remove Favorite" if is_fav else "♡ Add to Favorites"):
            fm.toggle_favorite(user_id, event.id)
            st.rerun()
            
    with col_act2:
        if st.button("Check-in / Attend"):
            pm.log_history(user_id, event.id, 'attended')
            st.success("You are checked in!")

    # Ratings
    st.subheader("Rate this Event")
    rating = st.slider("Rating", 1, 5, 5)
    comment = st.text_area("Comment")
    if st.button("Submit Rating"):
        fm.add_rating(user_id, event.id, rating, comment)
        st.success("Rating submitted!")

    session.close()
