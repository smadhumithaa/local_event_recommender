import pytest
from src.location.geoutils import calculate_distance, filter_events_by_radius
from unittest.mock import MagicMock

def test_calculate_distance():
    # New York (40.7128, -74.0060) to London (51.5074, -0.1278)
    nyc = (40.7128, -74.0060)
    london = (51.5074, -0.1278)
    distance = calculate_distance(nyc, london)
    assert 5500 < distance < 5600 # Approx 5570 km

def test_calculate_distance_same_point():
    point = (12.9716, 77.5946)
    assert calculate_distance(point, point) == 0.0

def test_filter_events_by_radius():
    user_loc = (40.7128, -74.0060) # NYC
    
    # Mock events
    event_near = MagicMock()
    event_near.venue.latitude = 40.7306
    event_near.venue.longitude = -73.9352 # Long Island City, close
    event_near.title = "Near Event"
    
    event_far = MagicMock()
    event_far.venue.latitude = 34.0522
    event_far.venue.longitude = -118.2437 # LA, far
    event_far.title = "Far Event"
    
    events = [event_near, event_far]
    
    filtered = filter_events_by_radius(user_loc, events, radius_km=10)
    assert len(filtered) == 1
    assert filtered[0].title == "Near Event"

    filtered_all = filter_events_by_radius(user_loc, events, radius_km=5000)
    assert len(filtered_all) == 2
