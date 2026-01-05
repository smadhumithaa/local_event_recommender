from geopy.distance import geodesic
import geopy.geocoders
from geopy.exc import GeocoderTimedOut
import requests

def get_user_location_ip():
    """
    Get user location based on IP address using 'ip-api.com'.
    Returns a tuple (latitude, longitude) or None if failed.
    """
    try:
        response = requests.get('http://ip-api.com/json/', timeout=5)
        data = response.json()
        if data['status'] == 'success':
            return (data['lat'], data['lon'])
    except Exception as e:
        print(f"Error getting location by IP: {e}")
    return None

def calculate_distance(coord1, coord2):
    """
    Calculate distance between two coordinates (lat, lon) in km.
    """
    try:
        return geodesic(coord1, coord2).km
    except ValueError:
        return float('inf')

def filter_events_by_radius(user_location, events, radius_km):
    """
    Filter a list of events to those within radius_km of user_location.
    Events object is expected to have 'venue' attribute with 'latitude' and 'longitude'.
    """
    if not user_location:
        return []

    nearby_events = []
    for event in events:
        if not event.venue:
            continue
        
        event_loc = (event.venue.latitude, event.venue.longitude)
        distance = calculate_distance(user_location, event_loc)
        
        if distance <= radius_km:
            # We can optionally attach the distance to the event object for sorting later
            event.distance = distance 
            nearby_events.append(event)
            
    return nearby_events

def get_city_from_coords(lat, lon):
    """
    Reverse geocode to get city name.
    """
    geolocator = geopy.geocoders.Nominatim(user_agent="local_event_recommender")
    try:
        location = geolocator.reverse((lat, lon), language='en')
        if location:
            address = location.raw.get('address', {})
            return address.get('city') or address.get('town') or address.get('village')
    except (GeocoderTimedOut, Exception) as e:
        print(f"Geocoding error: {e}")
    return None
