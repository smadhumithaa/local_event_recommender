from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime
import hashlib
from models import Event, User, UserInteraction, RoleEnum
from schemas import EventCreate, EventRead, EventFilter
from auth import get_current_user, get_current_user_optional
from cache import request_cache, session_cache
from google_events import google_events_fetcher

router = APIRouter(prefix="/events", tags=["events"])

# Helper for creating URL-safe IDs from external_id
def _create_url_safe_id(external_id: str) -> str:
    """Create a URL-safe hash from external_id (which may be a full URL)"""
    return hashlib.md5(external_id.encode()).hexdigest()[:16]

# Helper for deduplication
def _get_normalized_key(name: str, date: datetime, city: str) -> str:
    norm_title = "".join(c.lower() for c in name if c.isalnum())
    date_str = date.strftime("%Y-%m-%d") if date else ""
    norm_city = "".join(c.lower() for c in city if c.isalnum()) if city else ""
    return f"{norm_title}_{date_str}_{norm_city}"

@router.get("/", response_model=List[EventRead])
async def get_events(
    city: Optional[str] = Query(None),
    genre: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    is_free: Optional[bool] = Query(None),
    is_online: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    limit: int = Query(50, le=100),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """
    Get events with optional filters
    Combines platform events and Google events
    """
    from datetime import timedelta
    
    # --- CACHE LOGIC REMOVED FROM TOP LEVEL ---
    # Per user requirement: Do NOT return cached results before evaluating whether fetch is needed.
    # We rely on DB persistence acting as the cache for external events, 
    # and explicit fetch logic to refresh them when needed.
    # ------------------------------------------

    # 5. Event Date Range Restriction
    # Default to current date if not provided
    if not date_from:
        # CRITICAL FIX: Use start of today (00:00:00) to ensure all today's events are included
        # This prevents events from disappearing as time progresses during the day
        date_from = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
    # If no search query, restrict to next 10 days (Requirement 5)
    # If search query exists, allow any future date (Requirement 6)
    if not search and not date_to:
        date_to = datetime.utcnow() + timedelta(days=10)

    # Build query for platform events
    query = {}
    
    # FIX: Use exact city match to ensure organizer events appear
    if city:
        query["city"] = city  # Exact match instead of regex
    if genre:
        query["genre"] = genre
    if language:
        query["language"] = language
    if category:
        query["category"] = category
    if is_free is not None:
        query["is_free"] = is_free
    if is_online is not None:
        query["is_online"] = is_online
    
    # Date Filtering
    query["date"] = {"$gte": date_from}
    if date_to:
        if "date" in query and isinstance(query["date"], dict):
             query["date"]["$lte"] = date_to
        else:
             # Should be caught by above line but safe fallback
             query["date"] = {"$gte": date_from, "$lte": date_to}

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]
    
    # FIX: Filter-Aware Intelligent Fetch Logic
    # Strategy:
    # 1. Query DB with filters
    # 2. If filters are applied (genre/category/etc), ALWAYS try external fetch
    # 3. Pass filter context to Google Events API
    # 4. Post-filter external results to match criteria
    # 5. Deduplicate and return combined results
    
    # FIX: Query ONLY platform events (created by organizers)
    # This prevents old Google events in DB from blocking new fetches
    # We query specific sources explicitly
    query["source"] = {"$in": ["platform", "organizer"]} # Ensure we only get platform events here
    
    platform_events = await Event.find(query).sort("date").limit(limit).to_list()
    
    # Determine if we should fetch external events (Google)
    should_fetch_external = False
    
    # Fetch cached external events from DB (if any) to check if we have data
    # We use a separate query for this to avoid mixing source types blindly
    # Logic to trigger fresh fetch:
    # 0. SESSION SCOPE CHECK
    user_id = str(current_user.id) if current_user else "guest"
    
    # Define Current Scope (User-Specific)
    # This ensures cache isolation between users
    base_scope_name = "base"
    if genre: base_scope_name = f"genre:{genre.lower()}"
    elif category: base_scope_name = f"category:{category.lower()}"
    elif search: base_scope_name = f"search:{search.lower()}"
    
    current_scope = f"{user_id}:{base_scope_name}"
    
    # Retrieve Cached External Events
    # CRITICAL: Do NOT apply date filtering to Google events
    # Reason: Google event dates are timezone-inconsistent (UTC vs local)
    # This causes "today" events to disappear after navigation
    # We only filter by city, genre, category, search - NOT dates
    external_query = {
        "source": "google_events"
    }
    
    # Copy ONLY non-date filters from platform query
    if city:
        external_query["city"] = city
    if genre:
        external_query["genre"] = genre
    if category:
        external_query["category"] = category
    if search:
        external_query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]
    # Explicitly DO NOT copy: date, is_free, is_online, language
    # These are applied post-fetch if needed
    
    cached_external_events = await Event.find(external_query).sort("date").limit(limit).to_list()
    
    session_has_fetched = session_cache.has_fetched_scope(user_id, city, base_scope_name)
    
    if city and not session_has_fetched:
        should_fetch_external = True
        print(f"[INFO] New session visit for city '{city}' scope '{base_scope_name}' (User: {user_id}). Forcing fetch.")
        
    # 1. If we have NO platform events AND NO cached external events for this city -> First time fetch!
    elif city and len(platform_events) == 0 and len(cached_external_events) == 0:
        should_fetch_external = True
        print(f"[INFO] First time fetch for city '{city}'. Fetching from Google...")
        
    # 2. If filters are applied (strict freshness requirement for search)
    elif city and (genre or category or search):
        should_fetch_external = True
        print(f"[INFO] Filters active. Triggering fresh Google fetch for accuracy.")
        
    # 3. If we have cached external events but they might be stale?
    # (Optional: Add TTL logic here later if needed. For now, rely on filters triggering refresh)

    print(f"[INFO] Platform Events: {len(platform_events)}, Cached Google Events: {len(cached_external_events)}, Fetch Fresh? {should_fetch_external}")
    

    
    # Fetch External events (Google Events)
    external_events = []
    if should_fetch_external:
        try:
            # FIX: Pass filter context to Google Events fetcher
            external_events = await google_events_fetcher.fetch_events(
                city=city,
                date_from=date_from,
                date_to=date_to,
                limit=limit * 2,  # Fetch more since we'll filter
                search_query=search,
                genre=genre,  # NEW: Pass genre filter
                category=category  # NEW: Pass category filter
            )
            
            # FIX: Lenient post-filtering - use keyword matching instead of exact match
            # This allows Google's search results to be more flexible
            filtered_external = []
            for ext_event in external_events:
                should_include = True
                
                # Genre filter - check if genre keyword appears in title/description
                if genre:
                    # Check if AI-derived genre matches
                    genre_match = ext_event.genre and genre.lower() in ext_event.genre.lower()
                    # OR check if genre keyword appears in title/description
                    keyword_match = (
                        genre.lower() in ext_event.name.lower() or
                        genre.lower() in ext_event.description.lower()
                    )
                    if not (genre_match or keyword_match):
                        should_include = False
                
                # Category filter - check if category keyword appears in title/description
                if category and should_include:
                    # Check if category matches
                    category_match = ext_event.category and category.lower() in ext_event.category.lower()
                    # OR check if category keyword appears in title/description
                    keyword_match = (
                        category.lower() in ext_event.name.lower() or
                        category.lower() in ext_event.description.lower()
                    )
                    if not (category_match or keyword_match):
                        should_include = False
                
                # is_free filter - only apply if explicitly set
                if is_free is not None and should_include:
                    if ext_event.is_free != is_free:
                        should_include = False
                
                # is_online filter - only apply if explicitly set
                if is_online is not None and should_include:
                    if ext_event.is_online != is_online:
                        should_include = False
                
                if should_include:
                    filtered_external.append(ext_event)
            
            # PRE-DEDUPLICATION: Remove duplicates within the fresh fetch itself
            # Google sometimes returns the same event from multiple sources (e.g. BookMyShow & Viagogo)
            unique_fresh_events = []
            seen_fresh_keys = set()
            
            for ext_event in filtered_external:
                key = _get_normalized_key(ext_event.name, ext_event.date, ext_event.city)
                if key not in seen_fresh_keys:
                    seen_fresh_keys.add(key)
                    unique_fresh_events.append(ext_event)
                else:
                    print(f"[INFO] Dropping duplicate in fresh fetch: {ext_event.name[:30]}...")
            
            external_events = unique_fresh_events[:limit]  # Limit after filtering & deduping
            
            print(f"[INFO] Filtered & Deduped down to {len(external_events)} new external events")
            
            # --- DEDUPLICATION LOGIC ---
            # Prevent showing duplicates if we already have this event in platform_events (Organizer/DB source)
            
            # 1. Build lookup sets from existing platform events
            platform_ids = {e.external_id for e in platform_events if e.external_id}
            platform_keys = set()
            for e in platform_events:
                # Composite key: Normalized Title + Date + City
                platform_keys.add(_get_normalized_key(e.name, e.date, e.city))
            
            unique_external_events = []
            for ext_event in external_events:
                # Rule 1: check by external_id
                if ext_event.external_id and ext_event.external_id in platform_ids:
                    continue
                
                # Rule 2: check by Title+Date+City match (Strict)
                key = _get_normalized_key(ext_event.name, ext_event.date, ext_event.city)
                
                if key in platform_keys:
                    continue
                
                # If unique, keep it
                unique_external_events.append(ext_event)
            
            external_events = unique_external_events
            print(f"[INFO] Deduped down to {len(external_events)} new external events")

            # CLEANUP & PERSIST STRATEGY
            # NON-DESTRUCTIVE: We only ADD scopes, never remove them during refresh
            # This prevents events from disappearing during navigation
            # Scopes control visibility only - events persist until explicit cleanup (logout)
            print(f"[INFO] Processing {len(external_events)} events for scope '{current_scope}'")

            # 2. Upsert new events (Deduplicate Globally)
            inserted_count = 0
            updated_count = 0
            
            for ext_event in external_events:
                try:
                    # Check if event exists (Globally unique check)
                    existing = None
                    if ext_event.external_id:
                        existing = await Event.find_one({"external_id": ext_event.external_id})
                        if existing:
                            print(f"[DEBUG] Found existing event by external_id: {ext_event.name[:40]}")
                    
                    if not existing:
                         # Fallback to normalized key check
                         candidates = await Event.find({
                             "city": ext_event.city, 
                             "date": ext_event.date
                         }).to_list()
                         my_key = _get_normalized_key(ext_event.name, ext_event.date, ext_event.city)
                         for cand in candidates:
                             if _get_normalized_key(cand.name, cand.date, cand.city) == my_key:
                                 existing = cand
                                 print(f"[DEBUG] Found existing event by normalized key: {ext_event.name[:40]}")
                                 break
                    
                    if existing:
                        # UPDATE: Add scope if missing
                        # Initialize query_scopes if it doesn't exist or is None
                        if not hasattr(existing, 'query_scopes') or existing.query_scopes is None:
                            existing.query_scopes = []
                        
                        if current_scope not in existing.query_scopes:
                            existing.query_scopes.append(current_scope)
                            # Update mutable fields (optional, but good for freshness)
                            existing.name = ext_event.name
                            existing.description = ext_event.description
                            existing.poster_url = ext_event.poster_url
                            await existing.save()
                            updated_count += 1
                            print(f"[DEBUG] Updated event with scope: {ext_event.name[:40]}")
                        else:
                            print(f"[DEBUG] Event already has scope, skipping: {ext_event.name[:40]}")
                    else:
                        # INSERT: New event
                        ext_event.query_scopes = [current_scope]
                        await ext_event.insert()
                        inserted_count += 1
                        print(f"[DEBUG] Inserted new event: {ext_event.name[:40]}")
                        
                except Exception as db_err:
                    print(f"[WARN] Failed to persist event {ext_event.name}: {db_err}")
                    import traceback
                    traceback.print_exc()
            
            print(f"[INFO] Processed Google events: {inserted_count} inserted, {updated_count} updated for scope {current_scope}")
            
            # Mark session as fetched for this scope (we store the base name in session cache, not the full user-prefixed one)
            session_cache.mark_scope_fetched(user_id, city, base_scope_name)
            
            # CRITICAL FIX FOR CONSISTENCY:
            # The fresh fetch produced a limited subset of events (e.g., 10).
            # But the DB might contain more cached events from previous runs (e.g., 24).
            # If we return 'external_events' directly, we show 10.
            # If we navigate back, we hit the cache path and show 24.
            # TO FIX: We must RELOAD the full set from DB now that we've updated it.
            print(f"[INFO] Reloading all cached events to ensure consistency (Fresh: {len(external_events)} -> DB Total)")
            external_events = await Event.find(external_query).sort("date").limit(limit).to_list()
                    
        except Exception as e:
            import traceback
            print(f"[ERROR] Failed to fetch external events: {e}")
            print(traceback.format_exc())
            # Fallback: Use cached external events if fresh fetch failed
            if len(external_events) == 0:
                external_events = cached_external_events
                print("[INFO] Falling back to cached Google events due to fetch failure.")
    else:
        # If we didn't fetch fresh, use the cached ones from DB
        external_events = cached_external_events
        print(f"[INFO] Using {len(external_events)} cached Google events from DB.")
                    

    
    
    # Combine and convert to EventRead
    all_events = platform_events + external_events
    
    # FINAL DEDUPLICATION: Remove any duplicates in the combined list
    # This handles edge cases where the same event might appear multiple times
    seen_ids = set()
    seen_keys = set()
    deduplicated_events = []
    
    for event in all_events:
        # Check by external_id first
        if event.external_id:
            if event.external_id in seen_ids:
                continue
            seen_ids.add(event.external_id)
        
        # Check by normalized key
        key = _get_normalized_key(event.name, event.date, event.city)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        
        deduplicated_events.append(event)
    
    all_events = deduplicated_events
    print(f"[INFO] Final event count after deduplication: {len(all_events)}")
    
    # Sort by date
    all_events.sort(key=lambda x: x.date, reverse=False)
    
    # Limit results
    all_events = all_events[:limit]
    
    # Convert to EventRead
    # CRITICAL: Use external_id for Google events (stable identifier)
    # Use Mongo _id for platform events
    result_response = [
        EventRead(
            id=_create_url_safe_id(e.external_id) if (e.source == "google_events" and e.external_id) else str(e.id),
            name=e.name,
            description=e.description,
            date=e.date,
            has_time=e.has_time if hasattr(e, 'has_time') else False,
            city=e.city,
            venue=e.venue,
            language=e.language,
            genre=e.genre,
            category=e.category,
            is_free=e.is_free,
            price=e.price,
            is_online=e.is_online,
            organizer_name=e.organizer_name,
            poster_url=e.poster_url,
            source=e.source,
            created_at=e.created_at if hasattr(e, 'created_at') else datetime.utcnow()
        )
        for e in all_events
    ]
    
    # --- CACHE SET ---
    # --- CACHE SET REMOVED ---
    # RequestCache not used for this endpoint to ensure freshness logic runs every time.
    # -------------------------
    
    return result_response

# Organizer-specific endpoints
@router.get("/my-events", response_model=List[EventRead])
async def get_my_events(
    current_user: User = Depends(get_current_user)
):
    """Get all events created by the current organizer"""
    if current_user.role != RoleEnum.organizer and current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Only organizers can access this endpoint")
    
    events = await Event.find({"organizer_id": str(current_user.id)}).sort("-created_at").to_list()
    
    return [
        EventRead(
            id=str(event.id),
            name=event.name,
            description=event.description,
            date=event.date,
            has_time=event.has_time,  # FIX: Include has_time
            city=event.city,
            venue=event.venue,
            language=event.language,
            genre=event.genre,
            category=event.category,
            is_free=event.is_free,
            price=event.price,
            is_online=event.is_online,
            organizer_name=event.organizer_name,
            poster_url=event.poster_url,
            source=event.source,
            created_at=event.created_at
        )
        for event in events
    ]

@router.get("/{event_id}", response_model=EventRead)
async def get_event(
    event_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get a single event by ID"""
    # CRITICAL FIX: For Google events, event_id is a hash of external_id
    # For platform events, event_id is MongoDB _id
    
    # 1. First try MongoDB _id (platform events)
    event = None
    try:
        event = await Event.get(event_id)
    except:
        pass
    
    # 2. If not found, search Google events by matching hash
    if not event:
        # Get all Google events and check hash match
        google_events = await Event.find({"source": "google_events"}).to_list()
        for ge in google_events:
            if ge.external_id and _create_url_safe_id(ge.external_id) == event_id:
                event = ge
                break
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Track view
    interaction = await UserInteraction.find_one({
        "user_id": str(current_user.id),
        "event_id": event_id
    })
    
    if interaction:
        interaction.viewed = True
        interaction.timestamp = datetime.utcnow()
        await interaction.save()
    else:
        new_interaction = UserInteraction(
            user_id=str(current_user.id),
            event_id=event_id,
            viewed=True
        )
        await new_interaction.insert()
    
    return EventRead(
        id=str(event.id),
        name=event.name,
        description=event.description,
        date=event.date,
        city=event.city,
        venue=event.venue,
        language=event.language,
        genre=event.genre,
        category=event.category,
        is_free=event.is_free,
        price=event.price,
        is_online=event.is_online,
        organizer_name=event.organizer_name,
        poster_url=event.poster_url,
        source=event.source,
        created_at=event.created_at
    )

@router.post("/", response_model=EventRead)
async def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new event (organizers only)"""
    if current_user.role != RoleEnum.organizer and current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Only organizers can create events")
    
    # Validate required fields
    if not event_data.genre or not event_data.category:
        raise HTTPException(status_code=400, detail="Genre and category are required")
    
    event = Event(
        name=event_data.name,
        description=event_data.description,
        date=event_data.date,
        has_time=event_data.has_time,  # FIX: Use from request
        city=event_data.city,
        venue=event_data.venue,
        language=event_data.language,
        genre=event_data.genre,
        category=event_data.category,
        is_free=event_data.is_free,
        price=event_data.price,
        is_online=event_data.is_online,
        organizer_name=event_data.organizer_name,
        organizer_id=str(current_user.id),
        poster_url=event_data.poster_url,
        source="platform",
        data_sources=["platform"]  # FIX: Set correct data source
    )
    
    await event.insert()
    
    # --- CACHE INVALIDATION ---
    request_cache.invalidate_city(event.city)
    # --------------------------
    
    return EventRead(
        id=str(event.id),
        name=event.name,
        description=event.description,
        date=event.date,
        has_time=event.has_time,  # FIX: Include in response
        city=event.city,
        venue=event.venue,
        language=event.language,
        genre=event.genre,
        category=event.category,
        is_free=event.is_free,
        price=event.price,
        is_online=event.is_online,
        organizer_name=event.organizer_name,
        poster_url=event.poster_url,
        source=event.source,
        created_at=event.created_at
    )

@router.post("/{event_id}/save")
async def save_event(
    event_id: str,
    current_user: User = Depends(get_current_user)
):
    """Save/star an event"""
    event = await Event.get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    interaction = await UserInteraction.find_one({
        "user_id": str(current_user.id),
        "event_id": event_id
    })
    
    if interaction:
        interaction.saved = True
        interaction.timestamp = datetime.utcnow()
        # FIX: Update denormalized fields for analytics
        interaction.event_genre = event.genre
        interaction.event_category = event.category
        await interaction.save()
    else:
        new_interaction = UserInteraction(
            user_id=str(current_user.id),
            event_id=event_id,
            saved=True,
            # FIX: Denormalize for analytics
            event_genre=event.genre,
            event_category=event.category
        )
        await new_interaction.insert()
    
    return {"message": "Event saved successfully"}

@router.delete("/{event_id}/save")
async def unsave_event(
    event_id: str,
    current_user: User = Depends(get_current_user)
):
    """Unsave/unstar an event"""
    interaction = await UserInteraction.find_one({
        "user_id": str(current_user.id),
        "event_id": event_id
    })
    
    if interaction:
        interaction.saved = False
        interaction.timestamp = datetime.utcnow()
        await interaction.save()
    
    return {"message": "Event unsaved successfully"}

@router.get("/saved/list", response_model=List[EventRead])
async def get_saved_events(
    current_user: User = Depends(get_current_user)
):
    """Get all saved events for the current user"""
    interactions = await UserInteraction.find({
        "user_id": str(current_user.id),
        "saved": True
    }).to_list()
    
    event_ids = [i.event_id for i in interactions]
    events = []
    
    for event_id in event_ids:
        event = await Event.get(event_id)
        if event:
            events.append(EventRead(
                id=str(event.id),
                name=event.name,
                description=event.description,
                date=event.date,
                has_time=event.has_time if hasattr(event, 'has_time') else False,
                city=event.city,
                venue=event.venue,
                language=event.language,
                genre=event.genre,
                category=event.category,
                is_free=event.is_free,
                price=event.price,
                is_online=event.is_online,
                organizer_name=event.organizer_name,
                poster_url=event.poster_url,
                source=event.source,
                created_at=event.created_at
            ))
    
    return events



@router.put("/{event_id}", response_model=EventRead)
async def update_event(
    event_id: str,
    event_data: EventCreate,
    current_user: User = Depends(get_current_user)
):
    """Update an event (organizer only, must own the event)"""
    event = await Event.get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Check if user owns the event or is admin
    if event.organizer_id != str(current_user.id) and current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="You can only edit your own events")
    
    # Update event fields
    event.name = event_data.name
    event.description = event_data.description
    event.date = event_data.date
    event.city = event_data.city
    event.venue = event_data.venue
    event.language = event_data.language
    event.genre = event_data.genre
    event.category = event_data.category
    event.is_free = event_data.is_free
    event.price = event_data.price
    event.is_online = event_data.is_online
    event.organizer_name = event_data.organizer_name
    event.poster_url = event_data.poster_url
    
    await event.save()

    # --- CACHE INVALIDATION ---
    request_cache.invalidate_city(event.city)
    # --------------------------
    
    return EventRead(
        id=str(event.id),
        name=event.name,
        description=event.description,
        date=event.date,
        city=event.city,
        venue=event.venue,
        language=event.language,
        genre=event.genre,
        category=event.category,
        is_free=event.is_free,
        price=event.price,
        is_online=event.is_online,
        organizer_name=event.organizer_name,
        poster_url=event.poster_url,
        source=event.source,
        created_at=event.created_at
    )

@router.delete("/{event_id}")
async def delete_event(
    event_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete an event (organizer only, must own the event)"""
    event = await Event.get(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Check if user owns the event or is admin
    if event.organizer_id != str(current_user.id) and current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="You can only delete your own events")
    
    await event.delete()

    # --- CACHE INVALIDATION ---
    request_cache.invalidate_city(event.city)
    # --------------------------
    
    return {"message": "Event deleted successfully"}

# ADMIN ENDPOINT: Clean up broken Google events
@router.delete("/admin/cleanup-broken-google-events")
async def cleanup_broken_google_events(
    current_user: User = Depends(get_current_user)
):
    """
    ADMIN ONLY: Delete Google events without valid external_id.
    These events cause blank pages when clicked.
    Run this once to fix the database.
    """
    if current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Admin only")
    
    # Count broken events
    broken_count = await Event.find({
        "source": "google_events",
        "$or": [
            {"external_id": {"$exists": False}},
            {"external_id": None},
            {"external_id": ""}
        ]
    }).count()
    
    if broken_count == 0:
        return {
            "message": "No broken events found. Database is clean!",
            "deleted": 0
        }
    
    # Delete them
    await Event.find({
        "source": "google_events",
        "$or": [
            {"external_id": {"$exists": False}},
            {"external_id": None},
            {"external_id": ""}
        ]
    }).delete()
    
    return {
        "message": f"Successfully deleted {broken_count} broken Google events",
        "deleted": broken_count,
        "next_steps": "Navigate to any city - fresh events will be fetched with correct external_id"
    }
