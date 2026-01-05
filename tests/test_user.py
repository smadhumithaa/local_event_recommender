import pytest
from src.user.user_manager import UserManager
from src.user.preference_manager import PreferenceManager
from src.user.feedback_manager import FeedbackManager
from src.data_manager.database import init_db, SessionLocal
from src.data_manager.models import User, Event, Category

# Setup fixture to ensure DB is clean or user exists? 
# For simplicity, we'll use unique names in tests or recreate DB in a proper test rig.
# Here relying on unique random names for robustness without wiping prod DB file.
import uuid

def test_user_creation():
    um = UserManager()
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    
    user = um.create_user(username, email)
    assert user is not None
    assert user.username == username
    
    # Duplicate check
    dup_user = um.create_user(username, email)
    assert dup_user is None

def test_preferences_and_history():
    um = UserManager()
    pm = PreferenceManager()
    
    username = f"prefuser_{uuid.uuid4().hex[:8]}"
    user = um.create_user(username, f"{username}@test.com")
    
    # Ensure category exists (Music is from populate_data)
    # We need to know a valid category name. 
    # Ideally should mock or insert test data.
    session = SessionLocal()
    cat = session.query(Category).first()
    event = session.query(Event).first()
    session.close()
    
    if not cat or not event:
        pytest.skip("DB not populated with categories/events")

    # Set explicit preference
    assert pm.set_preference(user.id, cat.name, 5.0)
    prefs = pm.get_user_preferences(user.id)
    assert prefs[cat.name] == 5.0
    
    # Log history (implicit update)
    # create event that matches category to see update
    pm.log_history(user.id, event.id, 'viewed')
    
    # Check if preference for event's category changed/exists
    # Recalculate or check logic (it adds 0.1)
    
def test_feedback():
    um = UserManager()
    fm = FeedbackManager()
    
    username = f"feeduser_{uuid.uuid4().hex[:8]}"
    user = um.create_user(username, f"{username}@test.com")
    
    session = SessionLocal()
    event = session.query(Event).first()
    session.close()
    
    if not event:
         pytest.skip("No events in DB")
         
    # Favorite
    is_fav = fm.toggle_favorite(user.id, event.id)
    assert is_fav is True
    
    favs = fm.get_favorites(user.id)
    assert len(favs) == 1
    assert favs[0].id == event.id
    
    # Unfavorite
    is_fav = fm.toggle_favorite(user.id, event.id)
    assert is_fav is False
    assert len(fm.get_favorites(user.id)) == 0
    
    # Rating
    assert fm.add_rating(user.id, event.id, 5, "Great!")
