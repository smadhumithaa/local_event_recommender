import datetime
from src.notification.notification_prefs import NotificationPreferences

class NotificationManager:
    def __init__(self):
        self.prefs_manager = NotificationPreferences()
        self.outbox = [] # Simulated outbox

    def send_notification(self, user_id, message, channel="email"):
        """
        Send a notification to the user via specified channel.
        For simulation, we print to console and add to outbox.
        """
        prefs = self.prefs_manager.get_preferences(user_id)
        
        if channel == "email" and not prefs["email_enabled"]:
            print(f"Blocked: Email disabled for user {user_id}")
            return False
            
        timestamp = datetime.datetime.now().isoformat()
        note = {
            "user_id": user_id,
            "message": message,
            "channel": channel,
            "time": timestamp
        }
        
        print(f"\n[NOTIFICATION - {channel.upper()}] To User {user_id}: {message}")
        self.outbox.append(note)
        return True

    def schedule_reminder(self, user_id, event, hours_before=24):
        """
        Simulate scheduling a reminder.
        """
        reminder_time = event.start_time - datetime.timedelta(hours=hours_before)
        print(f"Scheduled reminder for '{event.title}' at {reminder_time} for user {user_id}")
        # In real app, store in DB/Queue.
        
    def send_weekly_digest(self, user, recommendations):
        """
        Send a digest of top recommendations.
        """
        if not recommendations:
            return
            
        msg = f"Weekly Event Digest for {user.username}:\n"
        for i, event in enumerate(recommendations[:5], 1):
            msg += f"{i}. {event.title} ({event.start_time.strftime('%Y-%m-%d')})\n"
            
        self.send_notification(user.id, msg, channel="email")
