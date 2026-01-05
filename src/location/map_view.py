import folium
from folium.plugins import MarkerCluster

def create_map(center_lat, center_lon, events, zoom_start=12):
    """
    Create a Folium map centered at (center_lat, center_lon) with event markers.
    Returns the Folium map object.
    """
    m = folium.Map(location=[center_lat, center_lon], zoom_start=zoom_start)
    
    # User marker
    folium.Marker(
        location=[center_lat, center_lon],
        popup="You are here",
        icon=folium.Icon(color="red", icon="user")
    ).add_to(m)
    
    marker_cluster = MarkerCluster().add_to(m)
    
    for event in events:
        if not event.venue:
            continue
            
        lat = event.venue.latitude
        lon = event.venue.longitude
        
        popup_content = f"""
        <b>{event.title}</b><br>
        <i>{event.category.name if event.category else 'Event'}</i><br>
        Venue: {event.venue.name}<br>
        Time: {event.start_time.strftime('%Y-%m-%d %H:%M')}<br>
        Price: ${event.price}
        """
        
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_content, max_width=300),
            tooltip=event.title,
            icon=folium.Icon(color="blue", icon="info-sign")
        ).add_to(marker_cluster)
        
    return m

def save_map(map_obj, filename="event_map.html"):
    """
    Save the map to an HTML file.
    """
    map_obj.save(filename)
    return filename
