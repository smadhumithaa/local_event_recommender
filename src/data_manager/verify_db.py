from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, Venue, Category

def verify_data():
    session = SessionLocal()
    try:
        event_count = session.query(Event).count()
        venue_count = session.query(Venue).count()
        category_count = session.query(Category).count()
        
        print(f"Verification Results:")
        print(f"Events: {event_count}")
        print(f"Venues: {venue_count}")
        print(f"Categories: {category_count}")
        
        print("\nSample Events:")
        events = session.query(Event).limit(3).all()
        for event in events:
            print(f"- {event.title} ({event.category.name}) at {event.venue.name} - Price: ${event.price}")
            
    finally:
        session.close()

if __name__ == "__main__":
    verify_data()
