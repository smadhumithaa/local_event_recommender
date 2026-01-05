from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import pandas as pd
import numpy as np
from src.data_manager.database import SessionLocal
from src.data_manager.models import Event, UserPreference, UserHistory, Category
from src.location.geoutils import filter_events_by_radius
from sqlalchemy.orm import joinedload

class RecommendationEngine:
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english')
        self._tfidf_matrix = None
        self._event_ids = []

    def _prepare_content_data(self, events):
        """
        Prepare TF-IDF matrix for a list of events.
        """
        if not events:
            return
        
        # Combine title and description for content matching
        documents = [f"{e.title} {e.description} {e.category.name if e.category else ''}" for e in events]
        self._tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents)
        self._event_ids = [e.id for e in events]

    def content_based_scoring(self, user_id, events):
        """
        Score events based on user preferences and content similarity.
        Returns a dict of event_id: score.
        """
        if not events:
            return {}
            
        session = SessionLocal()
        try:
            # 1. Get User Category Preferences
            prefs = session.query(UserPreference).filter(UserPreference.user_id == user_id).all()
            pref_map = {p.category_id: p.weight for p in prefs}
            
            scores = {}
            for event in events:
                # Base score from category preference
                # Default weight 0.5 if no preference
                cat_weight = pref_map.get(event.category_id, 0.5) 
                scores[event.id] = cat_weight

            return scores
        finally:
            session.close()

    def collaborative_scoring(self, user_id, events):
        """
        Rank events based on popularity among similar users.
        Returns dict of event_id: score.
        """
        if not events:
            return {}
            
        session = SessionLocal()
        try:
            scores = {}
            for event in events:
                # Count distinct users who interacted with this event
                count = session.query(UserHistory.user_id).filter(
                    UserHistory.event_id == event.id
                ).distinct().count()
                
                scores[event.id] = min(count * 0.5, 5.0) 
            return scores
        finally:
            session.close()

    def get_recommendations(self, user_id, lat=None, lon=None, radius_km=50, top_n=10):
        """
        Hybrid recommendation main method.
        """
        session = SessionLocal()
        try:
            # Eager load category and venue to prevent DetachedInstanceError
            all_events = session.query(Event).options(
                joinedload(Event.category),
                joinedload(Event.venue)
            ).all()
            
            # 1. Geospatial Filter
            if lat is not None and lon is not None:
                user_loc = (lat, lon)
                candidate_events = filter_events_by_radius(user_loc, all_events, radius_km)
            else:
                candidate_events = all_events
                
            if not candidate_events:
                return []

            # 2. Calculate Scores
            content_scores = self.content_based_scoring(user_id, candidate_events)
            collab_scores = self.collaborative_scoring(user_id, candidate_events)
            
            final_scores = []
            for event in candidate_events:
                c_score = content_scores.get(event.id, 0)
                col_score = collab_scores.get(event.id, 0)
                
                # Weighted Hybrid: 70% Content (Personal Interest), 30% Collab (Popularity)
                final_score = (c_score * 0.7) + (col_score * 0.3)
                
                final_scores.append((event, final_score))
            
            # 3. Sort and Return
            final_scores.sort(key=lambda x: x[1], reverse=True)
            return [x[0] for x in final_scores[:top_n]]
            
        finally:
            session.close()
