from faker import Faker
import random
from datetime import datetime, timedelta
from .models import Event, Category, Venue, Base
from .database import engine, SessionLocal, init_db

fake = Faker()

# Curated Data to make the app feel "Real"
REALISTIC_CATEGORIES = [
    "Music", "Technology", "Food & Drink", "Arts & Culture", 
    "Sports & Wellness", "Business", "Nightlife"
]

REALISTIC_VENUES = [
    {"name": "Grand Convention Center", "address": "100 Main St, Downtown", "lat": 40.7128, "lon": -74.0060},
    {"name": "Sunset Park Amphitheater", "address": "500 Park Ave, Westside", "lat": 40.7200, "lon": -74.0100},
    {"name": "The Blue Note Jazz Club", "address": "131 W 3rd St, Village", "lat": 40.7300, "lon": -74.0030},
    {"name": "TechHub Coworking Space", "address": "42 Innovation Dr, Tech District", "lat": 40.7400, "lon": -73.9900},
    {"name": "City Art Gallery", "address": "88 Museum Mile, Uptown", "lat": 40.7800, "lon": -73.9600},
    {"name": "Downtown Arena", "address": "1 Arena Pl, Sports District", "lat": 40.7500, "lon": -73.9900},
    {"name": "Riverside Community Hall", "address": "20 River Rd, Riverside", "lat": 40.7600, "lon": -74.0200},
    {"name": "The Gourmet Market", "address": "77 Culinary Way, Market District", "lat": 40.7150, "lon": -74.0050},
]

EVENT_TEMPLATES = {
    "Music": [
        ("Jazz under the Stars", "An evening of smooth jazz and relaxation in the open air.", 45.00),
        ("City Rock Festival", "The biggest rock bands in the city gather for one loud night.", 120.00),
        ("Symphony Orchestra Night", "Classical masterpieces performed by the City Symphony.", 80.00),
        ("Indie Music Showcase", "Discover the best up-and-coming local bands.", 20.00),
        ("Electronic Dance Party", "All-night DJ sets and light shows.", 30.00)
    ],
    "Technology": [
        ("AI & Future Summit", "Leading experts discuss the future of Artificial Intelligence.", 250.00),
        ("Web Dev Bootcamp", "A hands-on workshop for modern web development.", 50.00),
        ("Hackathon 2026", "Build amazing projects in 24 hours. Prizes included!", 0.00),
        ("Startup Mixer", "Network with founders, investors, and engineers.", 15.00),
        ("Cybersecurity Workshop", "Learn how to protect your digital assets.", 40.00)
    ],
    "Food & Drink": [
        ("Street Food Carnival", "Taste dishes from over 50 local vendors.", 10.00),
        ("Wine Tasting Gala", "Sample exquisite wines from around the world.", 60.00),
        ("Vegan Food Market", "Delicious plant-based treats and eco-friendly products.", 5.00),
        ("Craft Beer Festival", "Local breweries showcase their best IPAs and Stouts.", 35.00)
    ],
    "Arts & Culture": [
        ("Modern Art Gallery Opening", "Grand opening featuring contemporary local artists.", 0.00),
        ("Shakespeare in the Park", "A classic performance of Hamlet under the stars.", 25.00),
        ("Photography Workshop", "Learn street photography with professional guides.", 75.00),
        ("Stand-up Comedy Night", "Hilarious sets from the city's top comedians.", 20.00)
    ],
    "Sports & Wellness": [
        ("City Marathon 2026", "Join thousands of runners in the annual city run.", 90.00),
        ("Yoga at Sunrise", "Start your day with peace and mindfulness in the park.", 15.00),
        ("Amateur Tennis Championship", "Watch or compete in the local tennis open.", 30.00),
        ("CrossFit Challenge", "Test your limits in this high-intensity competition.", 40.00)
    ],
    "Business": [
        ("Small Business Expo", "Resources and networking for local entrepreneurs.", 0.00),
        ("Marketing Strategies 101", "Master the art of digital marketing.", 100.00),
        ("Real Estate Investment Seminar", "Learn where to invest in the current market.", 50.00)
    ],
    "Nightlife": [
        ("Rooftop Social", "Cocktails and views from the city's highest bar.", 0.00),
        ("Retro 80s Night", "Dance to the best hits of the 80s.", 15.00),
        ("Salsa Dancing Night", "Learn to dance salsa with free lessons.", 10.00)
    ]
}

def populate_categories(session):
    print("Populating Categories...")
    category_map = {}
    for name in REALISTIC_CATEGORIES:
        category = Category(name=name)
        session.add(category)
        session.flush() # flush to get ID
        category_map[name] = category
    session.commit()
    return category_map

def populate_venues(session):
    print("Populating Venues...")
    venue_objs = []
    for v_data in REALISTIC_VENUES:
        venue = Venue(
            name=v_data["name"],
            address=v_data["address"],
            latitude=v_data["lat"],
            longitude=v_data["lon"],
            capacity=random.randint(100, 2000),
            accessibility_info="Wheelchair accessible"
        )
        session.add(venue)
        venue_objs.append(venue)
    session.commit()
    return venue_objs

def populate_events(session, category_map, venues, count=50):
    print("Populating Realistic Events...")
    
    # We will generate events by picking templates
    # We loop to create 'count' events, randomly picking a template and date
    
    for _ in range(count):
        cat_name = random.choice(list(EVENT_TEMPLATES.keys()))
        template = random.choice(EVENT_TEMPLATES[cat_name])
        
        title, desc, base_price = template
        
        # Randomize date: within next 60 days
        start_time = datetime.now() + timedelta(days=random.randint(1, 60), hours=random.randint(9, 20))
        duration = random.randint(2, 4)
        end_time = start_time + timedelta(hours=duration)
        
        venue = random.choice(venues)
        category = category_map[cat_name]
        
        event = Event(
            title=title,
            description=desc,
            start_time=start_time,
            end_time=end_time,
            location=venue.address,
            price=base_price,
            organizer=fake.company(), # Company names are usually fine being fake/generic
            venue_id=venue.id,
            category_id=category.id
        )
        session.add(event)
    session.commit()

def main():
    init_db()
    session = SessionLocal()
    
    if session.query(Event).count() > 0:
        print("Database already populated.")
        session.close()
        return

    try:
        cat_map = populate_categories(session)
        venues = populate_venues(session)
        populate_events(session, cat_map, venues, count=60) # Generate 60 realistic events
        print("Realistic data population complete!")
    except Exception as e:
        print(f"Error populating data: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    main()
