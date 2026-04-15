# 🌍 Local Event Recommender

A smart event discovery platform that aggregates local events from **Google Search (SerpAPI)** and **Partner Organizers**, featuring personalized recommendations, analytics, and an interactive dashboard.

---

## 🚀 Key Features

*   **Multi-Source Aggegation**: Fetches events from Google Search (BookMyShow, Insider, etc.) + Internal Platform events.
*   **Smart Deduplication**: Intelligently merges duplicate events from different ticket providers using Title+Date+City logic.
*   **Robust Caching**:
    *   **Session-Aware Fetching**: Minimal API usage by caching results per user/scope.
    *   **Persistent Storage**: Stores external events in MongoDB for speed.
*   **User Personalization**:
    *   **Genre Tagging**: AI-driven auto-tagging of events.
    *   **Interests**: Tracks user genre preferences.
*   **Organizer Dashboard**:
    *   **Analytics**: View trending genres, top cities, and user engagement stats.
    *   **Insights**: actionable suggestions for organizers.
*   **Modern UI**: Built with React + Tailwind CSS for a premium feel.

---

## 🛠 Tech Stack

### **Backend**
*   **Framework**: FastAPI (Python 3.10+)
*   **Database**: MongoDB (Motor + Beanie ODM)
*   **SearchAPI**: SerpAPI (Google Events)
*   **Authentication**: JWT (OAuth2)
*   **Environment**: Uvicorn, Python-Dotenv

### **Frontend**
*   **Framework**: React (Vite)
*   **Styling**: Tailwind CSS
*   **Icons**: Lucide React
*   **Charts**: Recharts
*   **State**: React Hooks

---

## 📋 Prerequisites

1.  **Python 3.10+**
2.  **Node.js & npm**
3.  **MongoDB Instance** (Local Community Edition or Atlas)
4.  **SerpAPI Key** (For fetching Google events)

---

## ⚙️ Installation & Setup

### 1. Clone & Database
Ensure MongoDB is running locally on `mongodb://localhost:27017` or update the URI in step 2.

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

**Configure Environment Variables:**
Create `backend/.env` file:
```ini
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=local_event_recommender
SECRET_KEY=your_super_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
SERPAPI_API_KEY=your_serpapi_key_here
```

### 3. Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install
```

---

## ▶️ Running the Application

### Start Backend
```bash
# In /backend terminal (with venv activated)
uvicorn main:app --reload

# Server runs at: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Start Frontend
```bash
# In /frontend terminal
npm run dev

# App runs at: http://localhost:5173
```

---

## 🧠 System Architecture Logic

### **Event Fetching Flow**
1.  **User Selects City**: Backend checks `SessionCache` → "Has this user fetched this city recently?"
2.  **If Cached**: Returns events directly from MongoDB (0 API cost).
3.  **If Fresh**:
    *   Calls SerpAPI (Google Events).
    *   **Pre-Deduplicates** results via normalized keys (Title+Date).
    *   **Upserts** to MongoDB (adds `query_scope` to track visibility).
    *   **Reloads** full list from DB to ensure consistent view.
4.  **Navigation**: Clicking "Back" uses the cached DB state, ensuring the list never changes unexpectedly.

### **ID Strategy**
*   **Platform Events**: Use MongoDB `_id` (e.g., `65a1...`).
*   **Google Events**: Use **MD5 Hash** of the `external_id` (URL-safe string).
    *   *Why?* URLs contain special characters that break frontend routing. Hashing ensures safe, stable IDs.

### **Date Filtering**
*   Events are filtered from **Start-of-Day (00:00:00)** rather than `now()`.
*   This ensures "Today's" events don't disappear as the day progresses.

---

## 🧪 Admin & Debugging

**APIs for Maintenance:**
*   `DELETE /admin/cleanup-broken-google-events`: Removes legacy bad data.

**Key Files:**
*   `backend/events.py`: Core logic for fetching, merging, and deduplication.
*   `backend/google_events.py`: SerpAPI integration and normalization.
*   `backend/tagging_service.py`: Auto-assigns genres to events.

---

## 🤝 Contributing
1.  Always run `remove_duplicates.py` if testing new fetch logic manually.
2.  Ensure `index.css` contains the latest Tailwind directives.

---
**Happy Coding!** 🚀
