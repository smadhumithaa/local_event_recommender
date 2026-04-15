import os
import httpx
from typing import List, Optional
from datetime import datetime, timedelta
from models import Event
from dotenv import load_dotenv
from tagging_service import tagging_engine # Import TaggingEngine

load_dotenv()

class GoogleEventsFetcher:
    """Fetches events from Google Events via SerpApi"""

    def __init__(self):
        self.api_key = os.getenv("SERPAPI_API_KEY")
        self.base_url = "https://serpapi.com/search"

    async def fetch_events(
        self,
        city: str,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        limit: int = 20,
        search_query: Optional[str] = None,
        genre: Optional[str] = None,
        category: Optional[str] = None
    ) -> List[Event]:

        if not self.api_key:
            print("[WARNING] SERPAPI_API_KEY not set")
            return []

        # FIX: Construct filter-aware query
        # Base query with city
        query_parts = []
        
        # Add genre/category to make search more specific
        if genre:
            query_parts.append(genre.lower())
        if category:
            query_parts.append(category.lower())
        
        # Add user search query
        if search_query:
            query_parts.append(search_query)
        
        # Add "events" keyword if not already present
        query_text = " ".join(query_parts) if query_parts else "events"
        if "event" not in query_text.lower():
            query_text += " events"
        
        # Final query: "{genre} {category} {search} events in {city}"
        query = f"{query_text} in {city}"
        
        print(f"[INFO] Google Events Query: {query}")
        print(f"[INFO] Filters - Genre: {genre}, Category: {category}, Search: {search_query}")
        
        params = {
            "engine": "google_events",
            "q": query,
            "api_key": self.api_key,
            "hl": "en",
            "gl": "in",  # Defaulting to India based on context
        }
        
        # Simple date filtering mapping
        if date_from:
             # Basic logic: if date is close to now, use 'week' or 'month'
             # For now, let's keep it broad or allow specific chips if needed
             pass

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(self.base_url, params=params)

                if response.status_code != 200:
                    print(f"[ERROR] SerpApi failed: {response.text}")
                    return []

                data = response.json()
                
                if "error" in data:
                    print(f"[ERROR] SerpApi error: {data['error']}")
                    return []

                events_results = data.get("events_results", [])
                
                # Limit results
                events_results = events_results[:limit]
                
                normalized_events = []
                for item in events_results:
                    event = self._normalize_event(item, city)
                    if event:
                        normalized_events.append(event)
                
                # ENRICHMENT: Enrich events with missing data
                try:
                    from event_enricher import event_enricher
                    enriched_events = []
                    for event in normalized_events:
                        if await event_enricher.needs_enrichment(event):
                            event = await event_enricher.enrich_event(event)
                        enriched_events.append(event)
                    return enriched_events
                except Exception as e:
                    print(f"[WARNING] Enrichment failed: {e}")
                    return normalized_events

        except Exception as e:
            print(f"[ERROR] Google Events fetch failed: {e}")
            return []

    def _normalize_event(self, item: dict, city: str) -> Optional[Event]:
        try:
            title = item.get("title")
            description = item.get("description", "No description available.")
            
            # FIX ISSUE #1: Robust date parsing for Google Events
            date_info = item.get("date", {})
            start_date_str = date_info.get("start_date")
            when_text = date_info.get("when", "")
            
            event_date = None
            has_time = False  # Track if time was explicitly provided
            
            # Strategy 1: Try ISO format (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)
            if start_date_str:
                try:
                    # Check if it's ISO format with time
                    if 'T' in start_date_str:
                        event_date = datetime.fromisoformat(start_date_str)
                        has_time = True  # ISO with time
                    elif len(start_date_str) >= 10 and '-' in start_date_str:
                        event_date = datetime.fromisoformat(start_date_str.split('T')[0])
                        has_time = False  # ISO date only
                except:
                    pass
            
            # Strategy 2: Parse common formats like "Aug 22", "Dec 15", etc.
            if not event_date and start_date_str:
                try:
                    from dateutil import parser
                    # Add current year if not present
                    current_year = datetime.now().year
                    date_str_with_year = f"{start_date_str} {current_year}"
                    event_date = parser.parse(date_str_with_year)
                    has_time = False  # Date only format
                    
                    # If parsed date is in the past, assume next year
                    if event_date < datetime.now():
                        date_str_with_year = f"{start_date_str} {current_year + 1}"
                        event_date = parser.parse(date_str_with_year)
                except:
                    pass
            
            # Strategy 3: Parse from "when" text (e.g., "Sat, Aug 22, 7:00 PM")
            if not event_date and when_text:
                try:
                    from dateutil import parser
                    event_date = parser.parse(when_text, fuzzy=True)
                    
                    # Check if time is present in when_text
                    # Look for time indicators like "PM", "AM", ":", or specific hour patterns
                    time_indicators = ['am', 'pm', 'a.m', 'p.m', ':']
                    has_time = any(indicator in when_text.lower() for indicator in time_indicators)
                    
                    # If parsed date is in the past, assume next year
                    if event_date < datetime.now():
                        # Try adding a year
                        event_date = event_date.replace(year=event_date.year + 1)
                except:
                    pass
            
            # Fallback: Use a future date (7 days from now) instead of current time
            # This is better than showing "today" for all events
            if not event_date:
                event_date = datetime.now() + timedelta(days=7)
                has_time = False
                print(f"[WARNING] Could not parse date for event '{title}'. Using fallback: +7 days")

            venue_info = item.get("venue", {})
            venue_name = venue_info.get("name", "Unknown Venue")
            
            # Extract image
            image_url = item.get("image")
            
            # Extract link
            link = item.get("link")
            
            # Price - Enhanced Detection (FIX #7)
            ticket_info = item.get("ticket_info", [])
            price = None
            is_free = False
            
            # Combine all text for price detection
            price_text = ""
            if ticket_info:
                for ticket in ticket_info:
                    price_text += str(ticket.get("source", "")) + " "
                    price_text += str(ticket.get("link_text", "")) + " "
            
            # Also check description for price info
            price_text += " " + description.lower()
            
            # Check for free keywords
            free_keywords = ["free", "no fee", "free entry", "free admission", "complimentary", "no charge"]
            if any(keyword in price_text.lower() for keyword in free_keywords):
                is_free = True
            
            # Check for currency symbols indicating paid events
            currency_symbols = ["₹", "$", "rs", "rs.", "inr", "usd", "€", "£"]
            has_currency = any(symbol in price_text.lower() for symbol in currency_symbols)
            
            # If we find currency but no free keywords, it's paid
            if has_currency and not is_free:
                is_free = False
                # Try to extract price if possible
                import re
                price_match = re.search(r'[₹$]\s*(\d+)', price_text)
                if price_match:
                    try:
                        price = float(price_match.group(1))
                    except:
                        pass
                        
            # AI-Based Tagging (Enhanced via TaggingEngine)
            derived_genre, derived_category = tagging_engine.tag_event({
                "title": title,
                "description": description,
                "venue": venue_name
            })
            
            return Event(
                name=title,
                description=description[:500],
                date=event_date,
                has_time=has_time,  # NEW: Set the time availability flag
                city=city,
                venue=venue_name,
                language="English",
                genre=derived_genre,
                category=derived_category,  # FIX: Use derived category instead of "Event"
                is_free=is_free,
                price=price,
                is_online=False,
                organizer_name="Google Events",
                poster_url=image_url,
                source="google_events",
                external_id=item.get("event_id") or link, # Use link as ID if event_id missing
                data_sources=["google_events"]  # FIX: Set data source for external events
            )

        except Exception as e:
            import traceback
            print(f"[ERROR] Normalization failed for item {item.get('title')}: {e}")
            print(traceback.format_exc())
            return None

    # Legacy _derive_genre and _derive_category methods removed in favor of TaggingEngine
    
google_events_fetcher = GoogleEventsFetcher()
