from faker import Faker
import random
from datetime import datetime, timedelta
from .models import Event, Category, Venue, Base
from .database import engine, SessionLocal, init_db

fake = Faker()

CATEGORIES = [
    "Music", "Sports", "Arts", "Food & Drink", "Technology",
    "Networking", "Workshops", "Entertainment"
]

def populate_categories(session):
    print("Populating Categories...")
    categories = []
    for name in CATEGORIES:
        category = Category(name=name)
        session.add(category)
        categories.append(category)
    session.commit()
    return categories

def populate_venues(session, count=10):
    print(f"Populating {count} Venues...")
    venues = []
    for _ in range(count):
        venue = Venue(
            name=fake.company(),
            address=fake.address(),
            latitude=float(fake.latitude()),
            longitude=float(fake.longitude()),
            capacity=random.randint(50, 5000),
            accessibility_info=fake.sentence()
        )
        session.add(venue)
        venues.append(venue)
    session.commit()
    return venues

def populate_events(session, categories, venues, count=100):
    print(f"Populating {count} Events...")
    for _ in range(count):
        start_time = fake.future_datetime(end_date="+30d")
        duration = random.randint(1, 5)
        end_time = start_time + timedelta(hours=duration)
        
        venue = random.choice(venues)
        category = random.choice(categories)
        
        event = Event(
            title=fake.catch_phrase(),
            description=fake.text(),
            start_time=start_time,
            end_time=end_time,
            location=venue.address, # keeping redundant field for now as per schema
            price=round(random.uniform(0, 200), 2),
            organizer=fake.company(),
            venue_id=venue.id,
            category_id=category.id
        )
        session.add(event)
    session.commit()

def main():
    init_db()
    session = SessionLocal()
    
    # Check if data already exists
    if session.query(Event).count() > 0:
        print("Database already populated.")
        session.close()
        return

    try:
        categories = populate_categories(session)
        venues = populate_venues(session)
        populate_events(session, categories, venues)
        print("Data population complete!")
    except Exception as e:
        print(f"Error populating data: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    main()
