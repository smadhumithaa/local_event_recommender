import time
from src.recommendation.recommender import RecommendationEngine
from src.user.user_manager import UserManager
from src.data_manager.database import SessionLocal
from src.data_manager.models import User

def measure_recommender_latency():
    print("--- Performance: Recommendation Engine ---")
    re = RecommendationEngine()
    
    # Get a user
    session = SessionLocal()
    user = session.query(User).first()
    session.close()
    
    if not user:
        print("No user found for test.")
        return

    start_time = time.time()
    recs = re.get_recommendations(user.id, top_n=20)
    end_time = time.time()
    
    latency = (end_time - start_time) * 1000 # ms
    print(f"Recommendations generated in {latency:.2f} ms")
    print(f"Items returned: {len(recs)}")
    
    if latency > 200: # Threshold example
        print("WARNING: Recommendation latency is high.")
    else:
        print("PASS: Latency acceptable.")

if __name__ == "__main__":
    measure_recommender_latency()
