from sqlalchemy.exc import IntegrityError
from src.data_manager.models import User
from src.data_manager.database import SessionLocal

class UserManager:
    def __init__(self):
        pass

    def create_user(self, username, email):
        """
        Create a new user. Returns the User object or None if failed.
        """
        session = SessionLocal()
        try:
            new_user = User(username=username, email=email)
            session.add(new_user)
            session.commit()
            session.refresh(new_user)
            return new_user
        except IntegrityError:
            session.rollback()
            print(f"User with username '{username}' or email '{email}' already exists.")
            return None
        except Exception as e:
            session.rollback()
            print(f"Error creating user: {e}")
            return None
        finally:
            session.close()

    def get_user_by_username(self, username):
        session = SessionLocal()
        try:
            return session.query(User).filter(User.username == username).first()
        finally:
            session.close()
            
    def get_user_by_id(self, user_id):
        session = SessionLocal()
        try:
            return session.query(User).filter(User.id == user_id).first()
        finally:
            session.close()
