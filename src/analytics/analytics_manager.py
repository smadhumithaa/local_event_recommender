from src.data_manager.database import SessionLocal
from src.data_manager.models import UserHistory, Event, User
from sqlalchemy import func

class AnalyticsManager:
    def get_user_stats(self, user_id):
        session = SessionLocal()
        try:
            # Count events attended/viewed
            total_views = session.query(UserHistory).filter(
                UserHistory.user_id == user_id, 
                UserHistory.interaction_type == 'viewed'
            ).count()
            
            total_attended = session.query(UserHistory).filter(
                UserHistory.user_id == user_id, 
                UserHistory.interaction_type == 'attended'
            ).count()
            
            return {
                "events_viewed": total_views,
                "events_attended": total_attended
            }
        finally:
            session.close()

    def get_event_stats(self, event_id):
        session = SessionLocal()
        try:
            total_views = session.query(UserHistory).filter(
                UserHistory.event_id == event_id, 
                UserHistory.interaction_type == 'viewed'
            ).count()
            
            # Simple "popularity" metric
            return {
                "views": total_views,
                "popularity_score": total_views * 1.5 # Arbitrary multiplier
            }
        finally:
            session.close()
