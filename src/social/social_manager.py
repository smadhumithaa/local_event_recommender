from src.data_manager.database import SessionLocal
# In a real app, we'd have a 'Friendship' table. 
# For this demo, we'll use a simple in-memory set or a new table if we were strictly following DB schema expansion.
# Given the 'Checkpoint 8' constraint, let's pretend we added a table or just use an in-memory mock for the "Friend Connection" to avoid heavy DB migrations in this step.
# Actually, to be robust, let's use a simple JSON file or just mock it since we don't have a 'Friendship' model in the initial setup.

class SocialManager:
    def __init__(self):
        # Mock storage: {user_id: {friend_id, friend_id}}
        self.connections = {}

    def add_connection(self, user_id, friend_id):
        if user_id not in self.connections:
            self.connections[user_id] = set()
        if friend_id not in self.connections:
            self.connections[friend_id] = set()
            
        self.connections[user_id].add(friend_id)
        self.connections[friend_id].add(user_id) # Bidirectional
        print(f"User {user_id} and {friend_id} are now connected.")

    def get_connections(self, user_id):
        return list(self.connections.get(user_id, []))

    def get_friend_activity(self, user_id):
        """
        Get recent activity of friends.
        """
        friends = self.get_connections(user_id)
        # Mock activity return
        activities = []
        for fid in friends:
            activities.append(f"Friend {fid} attended 'Tech Meetup'")
            activities.append(f"Friend {fid} liked 'Art Expo'")
        return activities
