"""
One-time cleanup: Remove duplicate Google events from database
Keeps only the first occurrence of each unique event (by title+date+city)
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
import hashlib

load_dotenv()

def _get_normalized_key(name: str, date, city: str) -> str:
    """Same logic as in events.py"""
    norm_title = "".join(c.lower() for c in name if c.isalnum())
    date_str = date.strftime("%Y-%m-%d") if date else ""
    norm_city = "".join(c.lower() for c in city if c.isalnum()) if city else ""
    return f"{norm_title}_{date_str}_{norm_city}"

async def remove_duplicate_events():
    MONGODB_URI = os.getenv("MONGODB_URI")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "local_event_recommender")
    
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[DATABASE_NAME]
    events = db["events"]
    
    print("=" * 80)
    print("REMOVING DUPLICATE GOOGLE EVENTS")
    print("=" * 80)
    
    # Get all Google events
    google_events = await events.find({"source": "google_events"}).to_list(length=None)
    
    print(f"\nTotal Google events: {len(google_events)}")
    
    # Track seen events by normalized key
    seen_keys = {}
    duplicates_to_delete = []
    
    for event in google_events:
        key = _get_normalized_key(
            event.get('name', ''),
            event.get('date'),
            event.get('city', '')
        )
        
        if key in seen_keys:
            # This is a duplicate
            duplicates_to_delete.append(event['_id'])
            print(f"  Duplicate found: {event.get('name', 'N/A')[:50]}")
        else:
            # First occurrence, keep it
            seen_keys[key] = event['_id']
    
    print(f"\nFound {len(duplicates_to_delete)} duplicate events to delete")
    
    if len(duplicates_to_delete) > 0:
        result = await events.delete_many({"_id": {"$in": duplicates_to_delete}})
        print(f"✓ Deleted {result.deleted_count} duplicate events")
        print(f"✓ Remaining Google events: {len(google_events) - result.deleted_count}")
    else:
        print("✓ No duplicates found!")
    
    client.close()
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(remove_duplicate_events())