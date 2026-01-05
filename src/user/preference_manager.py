from src.data_manager.models import UserPreference, Category, UserHistory, Event
from src.data_manager.database import SessionLocal
from datetime import datetime

class PreferenceManager:
    def set_preference(self, user_id, category_name, weight=1.0):
        """
        Set or update a user's preference for a specific category.
        """
        session = SessionLocal()
        try:
            category = session.query(Category).filter(Category.name == category_name).first()
            if not category:
                print(f"Category '{category_name}' not found.")
                return False
            
            pref = session.query(UserPreference).filter(
                UserPreference.user_id == user_id,
                UserPreference.category_id == category.id
            ).first()
            
            if pref:
                pref.weight = weight
            else:
                pref = UserPreference(user_id=user_id, category_id=category.id, weight=weight)
                session.add(pref)
            
            session.commit()
            return True
        except Exception as e:
            print(f"Error setting preference: {e}")
            session.rollback()
            return False
        finally:
            session.close()

    def log_history(self, user_id, event_id, interaction_type='viewed'):
        """
        Log a user interaction with an event and implicitly update preferences.
        """
        session = SessionLocal()
        try:
            # Log history
            history = UserHistory(user_id=user_id, event_id=event_id, interaction_type=interaction_type)
            session.add(history)
            
            # Implicit preference update
            event = session.query(Event).get(event_id)
            if event and event.category_id:
                pref = session.query(UserPreference).filter(
                    UserPreference.user_id == user_id,
                    UserPreference.category_id == event.category_id
                ).first()
                
                weight_increment = 0.1 if interaction_type == 'viewed' else 0.5 # Higher for attended
                
                if pref:
                    pref.weight += weight_increment
                else:
                    pref = UserPreference(user_id=user_id, category_id=event.category_id, weight=1.0 + weight_increment)
                    session.add(pref)
            
            session.commit()
            return True
        except Exception as e:
            print(f"Error logging history: {e}")
            session.rollback()
            return False
        finally:
            session.close()

    def get_user_preferences(self, user_id):
        """
        Return a dict of category_name: weight for the user.
        """
        session = SessionLocal()
        try:
            prefs = session.query(UserPreference).filter(UserPreference.user_id == user_id).all()
            return {p.category.name: p.weight for p in prefs}
        finally:
            session.close()
