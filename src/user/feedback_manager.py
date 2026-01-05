from src.data_manager.models import Rating, Favorite
from src.data_manager.database import SessionLocal

class FeedbackManager:
    def add_rating(self, user_id, event_id, score, comment=None):
        """
        Add a rating (1-5) for an event.
        """
        if not (1 <= score <= 5):
            print("Score must be between 1 and 5.")
            return False
            
        session = SessionLocal()
        try:
            rating = Rating(user_id=user_id, event_id=event_id, score=score, comment=comment)
            session.add(rating)
            session.commit()
            return True
        except Exception as e:
            print(f"Error adding rating: {e}")
            session.rollback()
            return False
        finally:
            session.close()

    def toggle_favorite(self, user_id, event_id):
        """
        Toggle favorite status for an event. return True if favorited, False if unfavorited.
        """
        session = SessionLocal()
        try:
            fav = session.query(Favorite).filter(
                Favorite.user_id == user_id,
                Favorite.event_id == event_id
            ).first()
            
            if fav:
                session.delete(fav)
                session.commit()
                return False # Unfavorited
            else:
                fav = Favorite(user_id=user_id, event_id=event_id)
                session.add(fav)
                session.commit()
                return True # Favorited
        except Exception as e:
            print(f"Error toggling favorite: {e}")
            session.rollback()
            return None
        finally:
            session.close()
            
    def get_favorites(self, user_id):
        session = SessionLocal()
        try:
            favs = session.query(Favorite).filter(Favorite.user_id == user_id).all()
            return [f.event for f in favs]
        finally:
            session.close()
