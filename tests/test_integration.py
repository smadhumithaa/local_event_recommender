import pytest
import uuid
from src.user.user_manager import UserManager
from src.user.preference_manager import PreferenceManager
from src.user.feedback_manager import FeedbackManager
from src.recommendation.recommender import RecommendationEngine
from src.analytics.analytics_manager import AnalyticsManager
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, Category

def test_full_user_flow():
    # 1. Setup Managers
    um = UserManager()
    pm = PreferenceManager()
    fm = FeedbackManager()
    re = RecommendationEngine()
    am = AnalyticsManager()
    
    # 2. Register User
    username = f"int_user_{uuid.uuid4().hex[:6]}"
    user = um.create_user(username, f"{username}@test.com")
    assert user is not None
    
    # 3. Set Preferences
    cats = SessionLocal().query(Category).limit(2).all()
    if cats:
        pm.set_preference(user.id, cats[0].name, 0.9)
    
    # 4. Get Recommendations
    recs = re.get_recommendations(user.id, top_n=5)
    assert len(recs) > 0
    # Verify diversity or content match roughly (first rec should match pref if high weight)
    # This is heuristic, but good enough for integration check
    
    # 5. Interact with Top Event
    target_event = recs[0]
    pm.log_history(user.id, target_event.id, 'viewed')
    pm.log_history(user.id, target_event.id, 'attended')
    
    # 6. Check Analytics Update
    u_stats = am.get_user_stats(user.id)
    assert u_stats['events_viewed'] >= 1
    assert u_stats['events_attended'] >= 1
    
    e_stats = am.get_event_stats(target_event.id)
    assert e_stats['views'] >= 1
    
    # 7. Add favorite and Rating
    fm.toggle_favorite(user.id, target_event.id)
    favorites = fm.get_favorites(user.id)
    assert any(e.id == target_event.id for e in favorites)
    
    fm.add_rating(user.id, target_event.id, 5, "Great integrated test!")
    
    print("Full User Flow Test Passed")
