import pytest
from src.social.social_manager import SocialManager
from src.analytics.analytics_manager import AnalyticsManager
from src.data_manager.models import UserHistory

def test_social_connections():
    sm = SocialManager()
    sm.add_connection(1, 2)
    
    assert 2 in sm.get_connections(1)
    assert 1 in sm.get_connections(2)

def test_analytics_basic():
    # Needs DB to be robust, but we check method existence and return types
    am = AnalyticsManager()
    stats = am.get_user_stats(999) # Should be 0 for non-existent user interactions
    assert isinstance(stats, dict)
    assert "events_viewed" in stats
