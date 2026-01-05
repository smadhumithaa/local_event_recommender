from src.notification.notification_manager import NotificationManager
from src.notification.alert_rules import AlertRules
from src.user.user_manager import UserManager
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, Venue
import datetime

class MockEvent:
    def __init__(self, title, start_time, lat, lon):
        self.title = title
        self.start_time = start_time
        self.venue = MockVenue(lat, lon)
class MockVenue:
    def __init__(self, lat, lon):
        self.latitude = lat
        self.longitude = lon
        self.name = "Test Venue"

def demo_notifications():
    print("--- Demo: Notification System ---")
    
    nm = NotificationManager()
    rules = AlertRules(nm)
    
    # Mock User
    user_id = 999
    
    # 1. Send Direct Notification
    print("\n1. Testing Direct Notification...")
    nm.send_notification(user_id, "Welcome to the Event Recommender!", channel="email")
    
    # 2. Test Reminder Rule
    print("\n2. Testing Reminder Rule (Event Tomorrow)...")
    tomorrow = datetime.datetime.now() + datetime.timedelta(days=1, hours=2)
    evt_tomorrow = MockEvent("Future Tech Meetup", tomorrow, 40.7128, -74.0060)
    
    # Mock user object for rules
    class MockUser:
        def __init__(self, uid): self.id = uid
    
    rules.check_reminders(MockUser(user_id), [evt_tomorrow])
    
    # 3. Test Proximity Rule
    print("\n3. Testing Proximity Rule (Event Nearby)...")
    today_soon = datetime.datetime.now() + datetime.timedelta(hours=1)
    # User at 0,0. Event at 0.001, 0.001 (approx < 1km)
    evt_nearby = MockEvent("Street Food Festival", today_soon, 0.001, 0.001)
    
    rules.check_proximity_alert(MockUser(user_id), [evt_nearby], user_loc=(0,0))
    
    print("\n--- Demo Complete ---")

if __name__ == "__main__":
    demo_notifications()
