import re
from typing import Dict, List, Tuple, Optional

class TaggingEngine:
    """
    Advanced rule-based tagging engine for event classification.
    Features:
    - Text Normalization
    - Weighted Phrase Matching
    - Field-Aware Scoring (Title > Venue > Description)
    - Negative Rules (Exclusions)
    - Confidence Scoring
    """

    def __init__(self):
        # Configuration
        self.CONFIDENCE_THRESHOLD = 0.2  # Minimum score relative to total possible or max score
        self.ABSOLUTE_THRESHOLD = 2.0    # Minimum absolute score to trigger a tag
        
        # Field Weights
        self.WEIGHTS = {
            "title": 1.5,
            "venue": 1.2,
            "description": 1.0
        }

        # ---------------------------------------------------------
        # GENRE DEFINITIONS
        # Format: "Genre": {"phrase": weight, ...}
        # Multi-word phrases are prioritized during matching.
        # ---------------------------------------------------------
        self.GENRE_RULES = {
            "Music": {
                "concert": 5, "live music": 5, "musical": 4, "gig": 4, "band": 3,
                "orchestra": 4, "symphony": 4, "choir": 3, "recital": 4,
                "jazz": 4, "rock": 3, "pop": 3, "classical": 3, "hip hop": 3,
                "dj": 3, "live set": 3, "music festival": 5, "singer": 3,
                "album launch": 4, "acoustic": 3, "jam session": 3,
                "nightlife": 2, "clubbing": 2, "party": 1, "songs": 1,
                "performing arts": 2, "opera": 4, "piano": 3, "guitar": 3
            },
            "Tech": {
                "hackathon": 5, "coding": 4, "programming": 4, "developer": 4,
                "software": 3, "ai": 4, "artificial intelligence": 5, "machine learning": 5,
                "data science": 5, "web development": 4, "app dev": 4, "cloud computing": 4,
                "cybersecurity": 4, "blockchain": 4, "crypto": 3, "startup": 2,
                "tech summit": 5, "robotics": 4, "python": 4, "javascript": 4,
                "react": 3, "aws": 3, "full stack": 4, "bootcamp": 3
            },
            "Sports": {
                "marathon": 5, "run": 3, "5k": 4, "10k": 4, "walkathon": 4,
                "cricket": 5, "football": 5, "soccer": 5, "badminton": 5,
                "tennis": 5, "tournament": 4, "championship": 4, "league": 3,
                "yoga": 4, "fitness": 3, "workout": 3, "gym": 2, "zumba": 4,
                "trekking": 4, "hiking": 4, "cycling": 4, "swimming": 3
            },
            "Arts": {
                "exhibition": 4, "art gallery": 5, "painting": 3, "drawing": 3,
                "sketching": 3, "sculpture": 4, "pottery": 4, "craft": 3,
                "theatre": 5, "drama": 4, "play": 3, "dance": 4, "ballet": 5,
                "film screening": 4, "movie": 2, "cinema": 2, "photography": 4,
                "design": 2, "fashion": 3, "culture": 2, "museum": 3
            },
            "Comedy": {
                "stand up comedy": 6, "stand-up": 5, "comedy show": 5,
                "open mic": 4, "comedian": 5, "jokes": 3, "laugh": 2,
                "improv": 4, "satire": 3
            },
            "Business": {
                "networking": 5, "business": 3, "entrepreneur": 4, "startup": 3,
                "investor": 4, "finance": 4, "marketing": 3, "sales": 3,
                "leadership": 3, "management": 2, "career fair": 5, "hiring": 3,
                "corporate": 3, "trade show": 4, "conference": 2, "expo": 2
            },
            "Education": {
                "workshop": 4, "masterclass": 5, "training": 3, "course": 3,
                "seminar": 3, "lecture": 3, "study": 2, "university": 2,
                "certification": 4, "learn": 2, "tutorial": 3, "class": 2
            }
        }

        # ---------------------------------------------------------
        # CATEGORY DEFINITIONS
        # ---------------------------------------------------------
        self.CATEGORY_RULES = {
            "Workshop": {"workshop": 6, "masterclass": 5, "bootcamp": 5, "hands-on": 4, "training": 3},
            "Concert": {"concert": 6, "live music": 5, "gig": 4, "recital": 4, "performance": 3},
            "Meetup": {"meetup": 6, "networking": 5, "gathering": 4, "social": 3, "community": 3},
            "Festival": {"festival": 6, "fest": 5, "carnival": 5, "fair": 4, "mela": 5},
            "Conference": {"conference": 6, "summit": 5, "symposium": 5, "convention": 5, "congress": 4},
            "Exhibition": {"exhibition": 6, "expo": 5, "showcase": 4, "gallery": 4, "display": 3},
            "Competition": {"competition": 6, "tournament": 5, "contest": 5, "championship": 5, "hackathon": 5, "challenge": 4}
        }

        # ---------------------------------------------------------
        # NEGATIVE RULES (Exclusions)
        # Format: "Genre": ["phrase to exclude", ...]
        # ---------------------------------------------------------
        self.NEGATIVE_RULES = {
            "Music": ["coding", "programming", "developer", "hackathon", "stand up", "investor"],
            "Tech": ["concert", "orchestra", "yoga", "meditation"],
            "Sports": ["coding", "hackathon", "music"],
            "Arts": ["coding", "technology", "business"],
            "Business": ["stand up comedy", "music concert"],
        }

    def _normalize(self, text: str) -> str:
        """Normalize text: Lowercase, strip special chars (keep spaces)"""
        if not text:
            return ""
        # Remove partial punctuation but keep spaces for phrase matching
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text) # Replace punct with space
        text = re.sub(r'\s+', ' ', text).strip() # Collapse spaces
        return text

    def tag_event(self, event_data: Dict) -> Tuple[str, str]:
        """
        Derive both Genre and Category for an event.
        Args:
            event_data: Dict containing 'title', 'description', 'venue'
        Returns:
            (Genre, Category)
        """
        title = self._normalize(event_data.get('title', ''))
        desc = self._normalize(event_data.get('description', ''))
        venue = self._normalize(event_data.get('venue', ''))

        genre = self._classify(title, desc, venue, self.GENRE_RULES, self.NEGATIVE_RULES, "General")
        category = self._classify(title, desc, venue, self.CATEGORY_RULES, {}, "General")

        return genre, category

    def _classify(self, title: str, desc: str, venue: str, rules: Dict, negatives: Dict, default: str) -> str:
        scores = {label: 0.0 for label in rules}

        # Combined text for negative check (simplified)
        full_text = f"{title} {desc} {venue}"

        for label, phrases in rules.items():
            # 1. Negative Check
            if label in negatives:
                if any(neg in full_text for neg in negatives[label]):
                    continue # Skip this genre if exclusion found

            # 2. Score Calculation
            for phrase, weight in phrases.items():
                phrase_norm = phrase.lower() # phrases in rules should be lower, but safety first
                
                # Check fields with weights
                # Title
                if phrase_norm in title:
                    scores[label] += weight * self.WEIGHTS["title"]
                
                # Venue
                elif phrase_norm in venue:
                    scores[label] += weight * self.WEIGHTS["venue"]
                
                # Description
                elif phrase_norm in desc:
                    # Description matches are weaker, avoid overcounting
                    # Count frequency? No, simple existence for now to avoid noise
                   scores[label] += weight * self.WEIGHTS["description"]

        # 3. Decision
        if not scores:
            return default

        # Sort scores
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_label, top_score = sorted_scores[0]
        
        # Check thresholds
        if top_score < self.ABSOLUTE_THRESHOLD:
            return default

        # Optional: Confidence Gap (if needed)
        # if len(sorted_scores) > 1:
        #     second_score = sorted_scores[1][1]
        #     if (top_score - second_score) < some_gap: ...

        return top_label

tagging_engine = TaggingEngine()
