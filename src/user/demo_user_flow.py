from src.user.user_manager import UserManager
from src.user.preference_manager import PreferenceManager
from src.user.feedback_manager import FeedbackManager
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, Category
import uuid

def demo_user_lifecycle():
    print("--- Demo: User Profile & Preferences ---")
    
    um = UserManager()
    pm = PreferenceManager()
    fm = FeedbackManager()
    
    # 1. Create User
    username = f"demo_user_{uuid.uuid4().hex[:4]}"
    print(f"Creating user: {username}")
    user = um.create_user(username, f"{username}@demo.com")
    
    if not user:
        print("Failed to create user.")
        return

    # 2. Set Preferences
    print("Setting interest in 'Technology'...")
    pm.set_preference(user.id, "Technology", 0.8)
    
    print("Current Preferences:", pm.get_user_preferences(user.id))
    
    # 3. Simulate Event Interaction
    session = SessionLocal()
    tech_event = session.query(Event).join(Category).filter(Category.name == "Technology").first()
    music_event = session.query(Event).join(Category).filter(Category.name == "Music").first()
    session.close()
    
    if tech_event:
        print(f"User views tech event: '{tech_event.title}'")
        pm.log_history(user.id, tech_event.id, 'viewed')
        print("Updated Preferences (implicit boost):", pm.get_user_preferences(user.id))
        
        print(f"User rates event 5/5")
        fm.add_rating(user.id, tech_event.id, 5, "Awesome event!")
        
        print("User favorites event")
        fm.toggle_favorite(user.id, tech_event.id)
        
    if music_event:
        print(f"User views music event: '{music_event.title}'")
        pm.log_history(user.id, music_event.id, 'viewed')
        print("Updated Preferences (new category added):", pm.get_user_preferences(user.id))

    print("Favorites:", [e.title for e in fm.get_favorites(user.id)])
    print("--- Demo Complete ---")

if __name__ == "__main__":
    demo_user_lifecycle()
