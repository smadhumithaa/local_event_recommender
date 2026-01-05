import streamlit as st
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, Category
from src.location.geoutils import filter_events_by_radius, get_user_location_ip
from src.location.map_view import create_map
from sqlalchemy.orm import joinedload
from streamlit_folium import st_folium

def render_explore_view():
    st.header("Explore Events")
    
    session = SessionLocal()
    categories = session.query(Category).all()
    cat_names = ["All"] + [c.name for c in categories]
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        search_term = st.text_input("Search", placeholder="Event title...")
    with col2:
        selected_cat = st.selectbox("Category", cat_names)
    with col3:
        radius = st.slider("Radius (km)", 5, 100, 50)
        
    # Data Fetching
    query = session.query(Event).options(joinedload(Event.category), joinedload(Event.venue))
    
    if selected_cat != "All":
        query = query.join(Category).filter(Category.name == selected_cat)
        
    if search_term:
        query = query.filter(Event.title.ilike(f"%{search_term}%"))
        
    events = query.all()
    
    # Location Filter
    # In a real app, we'd persist this location or ask user permission from browser
    # Here we re-detect or use stored session location
    if 'location' not in st.session_state:
        loc = get_user_location_ip()
        st.session_state['location'] = loc if loc else (40.7128, -74.0060) # Default NYC
    
    user_loc = st.session_state['location']
    
    # Apply Radius Filter
    filtered_events = filter_events_by_radius(user_loc, events, radius)
    
    # Map View
    st.subheader("Map View")
    if filtered_events:
        m = create_map(user_loc[0], user_loc[1], filtered_events)
        st_data = st_folium(m, width=700, height=400)
    else:
        st.warning("No events found in this area.")

    # List View
    st.subheader(f"Events Found ({len(filtered_events)})")
    for event in filtered_events:
        col_list1, col_list2 = st.columns([3, 1])
        with col_list1:
            st.write(f"**{event.title}** ({event.category.name if event.category else 'General'})")
            st.write(f"{event.venue.address if event.venue else 'Unknown location'}")
        with col_list2:
            if st.button("Details", key=f"exp_{event.id}"):
                 st.session_state['selected_event_id'] = event.id
                 st.session_state['current_page'] = "Details"
                 st.rerun()

    session.close()
