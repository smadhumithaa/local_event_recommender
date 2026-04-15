import os
import re
import httpx
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from fuzzywuzzy import fuzz
from models import Event
from dotenv import load_dotenv

load_dotenv()


class EventEnricher:
    """
    Enriches Google Events data by searching external sources
    (BookMyShow, District) using Google site-specific searches.
    """
    
    def __init__(self):
        self.serpapi_key = os.getenv("SERPAPI_API_KEY")
        self.min_name_similarity = 0.80  # 80%
        self.min_venue_similarity = 0.70  # 70%
        self.min_overall_score = 0.75  # 75%
    
    async def needs_enrichment(self, event: Event) -> bool:
        """
        Determine if event needs enrichment.
        Only enrich if:
        1. Not already attempted
        2. Missing time OR price OR paid/free status
        """
        # Skip if already enriched
        if event.enrichment_attempted:
            return False
        
        # Check for missing critical fields
        missing_time = not event.has_time
        missing_price = event.price is None and not event.is_free
        
        return missing_time or missing_price
    
    async def enrich_event(self, event: Event) -> Event:
        """
        Main enrichment orchestrator.
        Searches BookMyShow and District sequentially.
        """
        print(f"[ENRICHMENT] Starting enrichment for: {event.name}")
        
        # Mark as attempted
        event.enrichment_attempted = True
        event.enrichment_timestamp = datetime.utcnow()
        
        # Construct search query
        query = f"{event.name} {event.venue} {event.city}"
        
        # Try BookMyShow first
        bms_data = await self.search_bookmyshow(query, event)
        if bms_data and self.fuzzy_match(event, bms_data) >= self.min_overall_score:
            event = self.merge_data(event, bms_data, "bookmyshow")
            print(f"[ENRICHMENT] Enriched from BookMyShow: {event.name}")
            return event
        
        # Try District if BookMyShow didn't work
        district_data = await self.search_district(query, event)
        if district_data and self.fuzzy_match(event, district_data) >= self.min_overall_score:
            event = self.merge_data(event, district_data, "district")
            print(f"[ENRICHMENT] Enriched from District: {event.name}")
            return event
        
        print(f"[ENRICHMENT] No enrichment found for: {event.name}")
        return event
    
    async def search_bookmyshow(self, query: str, event: Event) -> Optional[Dict]:
        """
        Search BookMyShow using Google site-specific search.
        Parse snippets to extract time and price.
        """
        if not self.serpapi_key:
            return None
        
        try:
            # Construct site-specific Google search
            search_query = f'site:in.bookmyshow.com {query}'
            
            params = {
                "engine": "google",
                "q": search_query,
                "api_key": self.serpapi_key,
                "num": 5  # Get top 5 results
            }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get("https://serpapi.com/search", params=params)
                data = response.json()
            
            # Parse organic results
            organic_results = data.get("organic_results", [])
            
            for result in organic_results:
                title = result.get("title", "")
                snippet = result.get("snippet", "")
                link = result.get("link", "")
                
                # Extract data from snippet
                extracted = self._parse_bookmyshow_snippet(title, snippet, link, event)
                if extracted:
                    return extracted
            
            return None
            
        except Exception as e:
            print(f"[ERROR] BookMyShow search failed: {e}")
            return None
    
    async def search_district(self, query: str, event: Event) -> Optional[Dict]:
        """
        Search District by Zomato using Google site-specific search.
        """
        if not self.serpapi_key:
            return None
        
        try:
            # Construct site-specific Google search
            search_query = f'site:district.zomato.com {query}'
            
            params = {
                "engine": "google",
                "q": search_query,
                "api_key": self.serpapi_key,
                "num": 5
            }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get("https://serpapi.com/search", params=params)
                data = response.json()
            
            # Parse organic results
            organic_results = data.get("organic_results", [])
            
            for result in organic_results:
                title = result.get("title", "")
                snippet = result.get("snippet", "")
                link = result.get("link", "")
                
                # Extract data from snippet
                extracted = self._parse_district_snippet(title, snippet, link, event)
                if extracted:
                    return extracted
            
            return None
            
        except Exception as e:
            print(f"[ERROR] District search failed: {e}")
            return None
    
    def _parse_bookmyshow_snippet(self, title: str, snippet: str, link: str, event: Event) -> Optional[Dict]:
        """
        Extract time and price from BookMyShow search result snippet.
        """
        result = {
            "name": title,
            "venue": event.venue,  # Assume same venue
            "date": event.date.date(),
            "time": None,
            "price": None,
            "is_free": None
        }
        
        combined_text = f"{title} {snippet}".lower()
        
        # Extract time (look for patterns like "7:00 PM", "19:00", etc.)
        time_patterns = [
            r'(\d{1,2}:\d{2}\s*(?:am|pm))',  # 7:00 PM
            r'(\d{1,2}\s*(?:am|pm))',  # 7 PM
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, combined_text, re.IGNORECASE)
            if match:
                time_str = match.group(1)
                # Try to parse time and combine with event date
                try:
                    from dateutil import parser
                    parsed_time = parser.parse(time_str, fuzzy=True)
                    # Combine with event date
                    result["time"] = event.date.replace(
                        hour=parsed_time.hour,
                        minute=parsed_time.minute
                    )
                except:
                    pass
                break
        
        # Extract price (look for ₹, Rs, INR patterns)
        price_patterns = [
            r'₹\s*(\d+)',  # ₹500
            r'rs\.?\s*(\d+)',  # Rs. 500
            r'inr\s*(\d+)',  # INR 500
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, combined_text, re.IGNORECASE)
            if match:
                try:
                    result["price"] = float(match.group(1))
                    result["is_free"] = False
                except:
                    pass
                break
        
        # Check for free keywords
        if "free" in combined_text or "no entry fee" in combined_text:
            result["is_free"] = True
            result["price"] = None
        
        return result if (result["time"] or result["price"] is not None) else None
    
    def _parse_district_snippet(self, title: str, snippet: str, link: str, event: Event) -> Optional[Dict]:
        """
        Extract time and price from District search result snippet.
        Similar logic to BookMyShow.
        """
        # Similar implementation to BookMyShow
        return self._parse_bookmyshow_snippet(title, snippet, link, event)
    
    def fuzzy_match(self, base_event: Event, search_result: Dict) -> float:
        """
        Calculate similarity score between base event and search result.
        Returns score between 0.0 and 1.0.
        """
        # Event name similarity
        name_score = fuzz.ratio(
            base_event.name.lower(),
            search_result.get('name', '').lower()
        ) / 100.0
        
        # Venue similarity
        venue_score = fuzz.ratio(
            base_event.venue.lower(),
            search_result.get('venue', '').lower()
        ) / 100.0
        
        # Date match (must be exact)
        date_match = base_event.date.date() == search_result.get('date')
        
        if not date_match:
            return 0.0
        
        # Check minimum thresholds
        if name_score < self.min_name_similarity:
            return 0.0
        
        if venue_score < self.min_venue_similarity:
            return 0.0
        
        # Weighted score: name is more important
        total_score = (name_score * 0.6) + (venue_score * 0.4)
        
        return total_score
    
    def merge_data(self, base: Event, enriched: Dict, source: str) -> Event:
        """
        Merge enriched data into base event.
        Only override missing fields.
        """
        # Time enrichment
        if not base.has_time and enriched.get('time'):
            base.date = enriched['time']
            base.has_time = True
            print(f"[MERGE] Updated time for {base.name}")
        
        # Price enrichment
        if base.price is None and enriched.get('price') is not None:
            base.price = enriched['price']
            base.is_free = enriched.get('is_free', False)
            print(f"[MERGE] Updated price for {base.name}: ₹{base.price}")
        
        # Free status enrichment
        if enriched.get('is_free') is not None:
            base.is_free = enriched['is_free']
        
        # Track data source
        if source not in base.data_sources:
            base.data_sources.append(source)
        
        return base


# Singleton instance
event_enricher = EventEnricher()
