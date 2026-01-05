from src.recommendation.recommender import RecommendationEngine
from src.recommendation.trending import get_trending_events
from src.user.user_manager import UserManager
from src.user.preference_manager import PreferenceManager
from src.data_manager.database import SessionLocal, init_db
from src.data_manager.models import Event, Category, UserHistory
from datetime import datetime, timedelta
import random

def demo_recommendations():
    print("--- Demo: Recommendation Engine ---")
    
    # Setup
    um = UserManager()
    pm = PreferenceManager()
    re = RecommendationEngine()
    
    # Create/Get Demo User
    username = "rec_demo_user"
    user = um.get_user_by_username(username)
    if not user:
        user = um.create_user(username, "rec@demo.com")
        # Set a clear preference
        pm.set_preference(user.id, "Sports", 5.0) # Loves Sports
        pm.set_preference(user.id, "Arts", 0.1) # Hates Arts
        print("Created user with Sports preference.")
    else:
        print("Using existing demo user.")

    # Generate some history for trending if needed (optional)
    session = SessionLocal()
    events = session.query(Event).limit(5).all()
    if events:
        # Make the first event 'trending'
        trending_event = events[0]
        print(f"Simulating trending event: {trending_event.title}")
        for _ in range(5):
             # Log views from random users (simulated by not linking to real users for simple count check or reusing user)
             # Our model links to User, so we need valid user_ids if we enforce FK. 
             # For this demo let's just use our user multiple times or skip if strict.
             # Trending logic counts distinct users. 
             pass
    session.close()

    # 1. Get Recommendations
    print("\nGetting Recommendations (Sports lover)...")
    recs = re.get_recommendations(user.id, top_n=5)
    
    for i, event in enumerate(recs, 1):
        print(f"{i}. {event.title} [{event.category.name}] - Price: ${event.price}")

    # 2. Get Trending
    print("\nGetting Trending Events...")
    trends = get_trending_events(limit=3)
    if trends:
        for i, event in enumerate(trends, 1):
            print(f"{i}. {event.title} [{event.category.name}]")
    else:
        print("No trending events found (interaction history required).")

if __name__ == "__main__":
    demo_recommendations()
