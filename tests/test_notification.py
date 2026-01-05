import pytest
from src.notification.notification_manager import NotificationManager
from src.notification.alert_rules import AlertRules
import datetime

class MockUser:
    def __init__(self, uid=1):
        self.id = uid
        self.username = "test"

class MockEvent:
    def __init__(self, title, start_time):
        self.title = title
        self.start_time = start_time
        # Mocking venue for proximity if needed, but test might skip
        self.venue = type('obj', (object,), {'latitude': 0, 'longitude': 0})()

def test_send_notification():
    nm = NotificationManager()
    assert nm.send_notification(1, "Test") == True
    assert len(nm.outbox) == 1

def test_reminder_trigger():
    nm = NotificationManager()
    rules = AlertRules(nm)
    
    tomorrow = datetime.datetime.now() + datetime.timedelta(days=1, hours=1)
    evt = MockEvent("Test Event", tomorrow)
    
    rules.check_reminders(MockUser(), [evt])
    # Should trigger 1 notification
    assert len(nm.outbox) == 1
    assert "Reminder" in nm.outbox[0]["message"]

def test_reminder_no_trigger():
    nm = NotificationManager()
    rules = AlertRules(nm)
    
    future = datetime.datetime.now() + datetime.timedelta(days=5)
    evt = MockEvent("Far Event", future)
    
    rules.check_reminders(MockUser(), [evt])
    assert len(nm.outbox) == 0
