from src.social.social_manager import SocialManager
from src.analytics.analytics_manager import AnalyticsManager
from src.user.user_manager import UserManager
from src.user.preference_manager import PreferenceManager
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event

def demo_social_analytics():
    print("--- Demo: Social & Analytics ---")
    
    # 1. Social Connections
    print("\n1. Testing Social Connections...")
    sm = SocialManager()
    sm.add_connection(101, 202)
    print(f"User 101 Friends: {sm.get_connections(101)}")
    
    # 2. Analytics
    print("\n2. Testing Analytics...")
    am = AnalyticsManager()
    
    # Assuming we have some history from previous demos
    session = SessionLocal()
    event = session.query(Event).first()
    session.close()
    
    if event:
        stats = am.get_event_stats(event.id)
        print(f"Event '{event.title}' Stats: {stats}")
    
    user_stats = am.get_user_stats(1) # Assuming user 1 exists
    print(f"User 1 Stats: {user_stats}")

    print("--- Demo Complete ---")

if __name__ == "__main__":
    demo_social_analytics()
