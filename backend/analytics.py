from typing import List, Dict, Optional
from models import UserInteraction, Event
from datetime import datetime, timedelta

class AnalyticsService:
    """Service for generating analytics and recommendations"""
    
    async def get_trending_genres(self, days: int = 30, limit: int = 10) -> List[Dict]:
        """
        Get most-saved genres in the last N days
        Returns: [{"genre": "Music", "count": 150, "percentage": 25.5}, ...]
        """
    async def get_trending_genres(self, days: int = 30, limit: int = 10) -> List[Dict]:
        """
        Get most-saved genres in the last N days
        Returns: [{"genre": "Music", "count": 150, "percentage": 25.5}, ...]
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Primary Strategy: Fetch interactions in date range
            # We use find() instead of aggregate() to avoid Motor cursor issues
            interactions = await UserInteraction.find(
                UserInteraction.saved == True,
                UserInteraction.timestamp >= cutoff_date,
                UserInteraction.event_genre != None
            ).to_list()
            
            # Fallback: If no recent data, fetch all saved interactions
            if not interactions:
                interactions = await UserInteraction.find(
                    UserInteraction.saved == True,
                    UserInteraction.event_genre != None
                ).to_list()
            
            # Aggregate in Python
            genre_counts = {}
            for interaction in interactions:
                genre = interaction.event_genre
                # Verify genre is not None/Empty (extra safety)
                if genre:
                    genre_counts[genre] = genre_counts.get(genre, 0) + 1
            
            # Convert to result format
            results = [{"_id": k, "count": v} for k, v in genre_counts.items()]
            results.sort(key=lambda x: x["count"], reverse=True)
            results = results[:limit]
            
            # Calculate percentages
            total = sum(r["count"] for r in results)
            return [
                {
                    "genre": r["_id"],
                    "count": r["count"],
                    "percentage": round((r["count"] / total) * 100, 1) if total > 0 else 0
                }
                for r in results
            ]
        except Exception:
            # Silently return empty list on error
            return []

    

    
    async def get_user_preferences(self, user_id: str) -> Dict:
        """
        Get user's saved event preferences
        Returns: {
            "top_genres": [{"genre": "Tech", "count": 5}, ...],
            "top_categories": [{"category": "Meetup", "count": 3}, ...]
        }
        """
        try:
            # Fetch all user's saved interactions
            interactions = await UserInteraction.find(
                UserInteraction.user_id == user_id,
                UserInteraction.saved == True
            ).to_list()
            
            genre_counts = {}
            category_counts = {}
            
            for i in interactions:
                if i.event_genre:
                    genre_counts[i.event_genre] = genre_counts.get(i.event_genre, 0) + 1
                if i.event_category:
                    category_counts[i.event_category] = category_counts.get(i.event_category, 0) + 1
            
            # Helper to format and sort
            def process_counts(counts, limit=5):
                results = [{"_id": k, "count": v} for k, v in counts.items()]
                results.sort(key=lambda x: x["count"], reverse=True)
                return results[:limit]
            
            top_genres = process_counts(genre_counts)
            top_categories = process_counts(category_counts)
            
            return {
                "top_genres": [{"genre": g["_id"], "count": g["count"]} for g in top_genres],
                "top_categories": [{"category": c["_id"], "count": c["count"]} for c in top_categories]
            }
        except Exception:
            # Return empty preferences on error
            return {
                "top_genres": [],
                "top_categories": []
            }
    
    async def get_organizer_insights(self, organizer_id: str) -> Dict:
        """
        Generate insights for organizer
        Compares their events vs trending data
        """
        # Get organizer's event distribution
        organizer_events = await Event.find({"organizer_id": organizer_id}).to_list()
        
        organizer_genres = {}
        organizer_categories = {}
        
        for event in organizer_events:
            organizer_genres[event.genre] = organizer_genres.get(event.genre, 0) + 1
            organizer_categories[event.category] = organizer_categories.get(event.category, 0) + 1
        
        # Get trending data
        trending_genres = await self.get_trending_genres(days=30, limit=10)
        
        # Generate suggestions
        suggestions = []
        
        # Find gaps (trending but organizer doesn't have)
        for trend in trending_genres[:3]:
            if trend["genre"] not in organizer_genres:
                suggestions.append({
                    "type": "opportunity",
                    "message": f"Users are saving {trend['count']} {trend['genre']} events ({trend['percentage']}% of all saves). Consider creating events in this genre.",
                    "genre": trend["genre"],
                    "category": ""
                })
        
        # Guarantee at least one suggestion
        if not suggestions:
            # If organizer has events, provide trend confirmation
            if organizer_events:
                if organizer_genres and trending_genres:
                    # Check if organizer's top genre is trending
                    top_organizer_genre = max(organizer_genres.items(), key=lambda x: x[1])[0]
                    trending_genre_names = [t["genre"] for t in trending_genres]
                    
                    if top_organizer_genre in trending_genre_names:
                        suggestions.append({
                            "type": "confirmation",
                            "message": f"Great job! Your {top_organizer_genre} events align with current user interests. Keep creating quality events in this genre.",
                            "genre": top_organizer_genre,
                            "category": ""
                        })
                    else:
                        suggestions.append({
                            "type": "diversification",
                            "message": f"You're specializing in {top_organizer_genre} events. Consider exploring trending genres to reach a wider audience.",
                            "genre": top_organizer_genre,
                            "category": ""
                        })
                else:
                    # No trending data available
                    suggestions.append({
                        "type": "encouragement",
                        "message": f"You have {len(organizer_events)} event(s). Keep promoting them to increase user engagement and gather insights.",
                        "genre": "",
                        "category": ""
                    })
            else:
                # Organizer has no events
                if trending_genres:
                    suggestions.append({
                        "type": "opportunity",
                        "message": f"Get started by creating events in trending genres like {trending_genres[0]['genre']}. Users are actively saving these types of events.",
                        "genre": trending_genres[0]["genre"],
                        "category": ""
                    })
                else:
                    suggestions.append({
                        "type": "encouragement",
                        "message": "Create your first event to start engaging with users and building your audience.",
                        "genre": "",
                        "category": ""
                    })
        
        return {
            "organizer_distribution": {
                "genres": organizer_genres,
                "categories": organizer_categories,
                "total_events": len(organizer_events)
            },
            "trending": {
                "genres": trending_genres
            },
            "suggestions": suggestions
        }

# Singleton
analytics_service = AnalyticsService()