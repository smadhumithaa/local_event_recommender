from src.data_manager.database import SessionLocal, init_db
from src.data_manager.models import Event
from src.location.geoutils import get_user_location_ip, filter_events_by_radius
from src.location.map_view import create_map, save_map
import os

def demo():
    # 1. Get User Location (Simulated if IP fails or returns remote location)
    print("Detecting user location...")
    user_loc = get_user_location_ip()
    if not user_loc:
        print("Could not detect location. Using default (NYC).")
        user_loc = (40.7128, -74.0060)
    else:
        print(f"User location detected: {user_loc}")
        
    # Override for demo purposes if the IP location has no events (likely)
    # Since our synthetic data is random world-wide, we might find nothing.
    # Let's pick a venue from DB to be 'near'
    session = SessionLocal()
    try:
        if session.query(Event).count() == 0:
            print("No events in DB. Please run populate_data.py first.")
            return

        # Pick a center point from an existing event to ensure we show something
        first_event = session.query(Event).join(Event.venue).first()
        if first_event:
            user_loc = (first_event.venue.latitude, first_event.venue.longitude)
            print(f"Simulating user at event location: {user_loc} to ensure matches.")
            
        all_events = session.query(Event).all()
        
        # 2. Filter Events (Radius 500km to catch broad fake data)
        radius = 5000 
        print(f"Filtering events within {radius}km...")
        nearby_events = filter_events_by_radius(user_loc, all_events, radius)
        print(f"Found {len(nearby_events)} nearby events.")
        
        # 3. Generate Map
        print("Generating map...")
        m = create_map(user_loc[0], user_loc[1], nearby_events)
        
        # Save to Artifacts folder for easy opening (or project root)
        output_path = os.path.join(os.getcwd(), "nearby_events_map.html")
        save_map(m, output_path)
        print(f"Map saved to {output_path}")
        
    finally:
        session.close()

if __name__ == "__main__":
    demo()
