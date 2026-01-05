from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, UserHistory
from sqlalchemy import func
from datetime import datetime, timedelta

def get_trending_events(limit=5):
    """
    Get top events by interaction count in the last 7 days.
    """
    session = SessionLocal()
    try:
        last_week = datetime.utcnow() - timedelta(days=7)
        
        # Query stats: Group by event_id, count
        trending = session.query(
            UserHistory.event_id, 
            func.count(UserHistory.id).label('count')
        ).filter(
            UserHistory.timestamp >= last_week
        ).group_by(
            UserHistory.event_id
        ).order_by(
            func.count(UserHistory.id).desc()
        ).limit(limit).all()
        
        event_ids = [t[0] for t in trending]
        
        if not event_ids:
            return []
            
        # Fetch event objects (preserving order might need explicit mapping, simplified here)
        from sqlalchemy.orm import joinedload
        events = session.query(Event).options(
            joinedload(Event.category),
            joinedload(Event.venue)
        ).filter(Event.id.in_(event_ids)).all()
        # Sort back to match trending order
        events_map = {e.id: e for e in events}
        sorted_events = [events_map[eid] for eid in event_ids if eid in events_map]
        
        return sorted_events
    finally:
        session.close()
