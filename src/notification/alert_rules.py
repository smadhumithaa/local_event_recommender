from datetime import datetime, timedelta
from src.location.geoutils import calculate_distance

class AlertRules:
    def __init__(self, notification_manager):
        self.nm = notification_manager

    def check_reminders(self, user, attending_events):
        """
        Check if any attending events are coming up soon (e.g. tomorrow).
        """
        # Example logic: Run daily
        tomorrow = datetime.now().date() + timedelta(days=1)
        
        for event in attending_events:
            if event.start_time.date() == tomorrow:
                self.nm.send_notification(
                    user.id, 
                    f"Reminder: You have an event tomorrow! '{event.title}' at {event.start_time.strftime('%H:%M')}",
                    channel="email"
                )

    def check_proximity_alert(self, user, nearby_events, user_loc):
        """
        Check if user is very close to a high-interest event right now.
        """
        # Threshold: 1km
        for event in nearby_events:
            # Check if event is today
            if event.start_time.date() == datetime.now().date():
                 # We already have nearby_events filtered by radius, but let's check super close
                 dist = calculate_distance(user_loc, (event.venue.latitude, event.venue.longitude))
                 if dist < 1.0:
                     self.nm.send_notification(
                         user.id,
                         f"You are near '{event.title}' starting at {event.start_time.strftime('%H:%M')}! ({dist:.2f}km away)",
                         channel="sms" # Push/SMS for immediate proximity
                     )
