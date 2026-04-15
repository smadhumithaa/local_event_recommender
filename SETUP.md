# Local Event Recommender - Setup Guide

## Quick Start

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

Create `.env` file:
```env
MONGODB_URL=mongodb://localhost:27017
SECRET_KEY=your_secret_key_here_min_32_chars
EVENTBRITE_API_KEY=your_eventbrite_api_key_optional
```

Run backend:
```bash
uvicorn main:app --reload
```

Backend will be available at: `http://127.0.0.1:8000`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at: `http://localhost:5174`

---

## Eventbrite API Setup (Optional)

The application works without Eventbrite API, but you can integrate it for real event data:

### Step 1: Create Eventbrite Account
1. Go to [Eventbrite](https://www.eventbrite.com/)
2. Sign up for a free account

### Step 2: Get API Key
1. Visit [Eventbrite API Documentation](https://www.eventbrite.com/platform/api)
2. Navigate to "Account Settings" → "API Keys"
3. Click "Create API Key"
4. Copy your private token

### Step 3: Add to Environment
Add to `backend/.env`:
```env
EVENTBRITE_API_KEY=YOUR_PRIVATE_TOKEN_HERE
```

### Step 4: Restart Backend
```bash
uvicorn main:app --reload
```

---

## MongoDB Setup

### Option 1: Local MongoDB
1. Install MongoDB Community Edition
2. Start MongoDB service
3. Use default connection: `mongodb://localhost:27017`

### Option 2: MongoDB Atlas (Cloud)
1. Create free account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a cluster
3. Get connection string
4. Update `.env`:
   ```env
   MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/
   ```

---

## Testing the Application

### 1. Create Test User
1. Open `http://localhost:5174`
2. Click "Create an account"
3. Fill in:
   - Email: `test@example.com`
   - Password: `test123`
   - Role: User
4. Click "Sign Up"

### 2. Login
1. Go to login page
2. Enter credentials
3. Click "Sign In"

### 3. Set Location
1. Location modal will appear (first login only)
2. Select a city (e.g., "Bangalore")
3. Click "Confirm Location"

### 4. Explore Events
- Browse event cards
- Use search bar
- Apply filters
- Click on events to view details

### 5. Set Interests (Optional)
1. Click user menu in navbar
2. Select "Profile & Interests"
3. Choose at least 3 interests
4. Click "Save Changes"
5. Return to dashboard to see recommended events

---

## Creating Sample Events (For Testing)

Since Eventbrite API requires a key, you can create sample events via API:

### Using Python
```python
import requests

# Login first to get token
login_response = requests.post(
    "http://127.0.0.1:8000/auth/login",
    data={"username": "organizer@example.com", "password": "password"}
)
token = login_response.json()["access_token"]

# Create event
event_data = {
    "name": "Tech Meetup Bangalore",
    "description": "Join us for an exciting tech meetup!",
    "date": "2026-02-15T18:00:00",
    "city": "Bangalore",
    "venue": "Tech Park, Whitefield",
    "language": "English",
    "genre": "Tech",
    "category": "Meetup",
    "is_free": True,
    "is_online": False,
    "organizer_name": "Tech Community Bangalore"
}

response = requests.post(
    "http://127.0.0.1:8000/events/",
    json=event_data,
    headers={"Authorization": f"Bearer {token}"}
)
```

### Using cURL
```bash
# Login
curl -X POST "http://127.0.0.1:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=organizer@example.com&password=password"

# Create event (replace TOKEN with actual token)
curl -X POST "http://127.0.0.1:8000/events/" \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Music Concert",
    "description": "Live music performance",
    "date": "2026-03-20T19:00:00",
    "city": "Mumbai",
    "venue": "Phoenix Marketcity",
    "language": "Hindi",
    "genre": "Music",
    "category": "Concert",
    "is_free": false,
    "price": 500,
    "is_online": false,
    "organizer_name": "Music Events India"
  }'
```

---

## Troubleshooting

### Backend Issues

**MongoDB Connection Failed**
- Ensure MongoDB is running
- Check connection string in `.env`
- Verify network connectivity

**Module Not Found**
- Run `pip install -r requirements.txt`
- Activate virtual environment if using one

**Port Already in Use**
- Change port: `uvicorn main:app --reload --port 8001`

### Frontend Issues

**npm command not found**
- Install Node.js from [nodejs.org](https://nodejs.org/)

**Port 5173 in use**
- Vite will automatically use next available port (5174, 5175, etc.)

**CORS Errors**
- Ensure backend is running
- Check CORS configuration in `backend/main.py`

### API Issues

**No events showing**
- Check if Eventbrite API key is valid
- Verify city name matches Eventbrite data
- Create sample events manually (see above)

**Search not working**
- Check browser console for errors
- Verify backend logs for API errors

---

## Environment Variables Reference

### Backend `.env`
```env
# Required
MONGODB_URL=mongodb://localhost:27017
SECRET_KEY=your_secret_key_min_32_characters

# Optional
EVENTBRITE_API_KEY=your_eventbrite_private_token
```

### Generating SECRET_KEY
```python
import secrets
print(secrets.token_urlsafe(32))
```

---

## API Documentation

Once backend is running, visit:
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

---

## Production Deployment

### Backend (FastAPI)
- Use production ASGI server (e.g., Gunicorn with Uvicorn workers)
- Set up HTTPS
- Use environment variables for secrets
- Configure CORS for production domain

### Frontend (React)
```bash
npm run build
```
- Deploy `dist` folder to static hosting (Vercel, Netlify, etc.)
- Update API base URL in production

### Database
- Use MongoDB Atlas or managed MongoDB service
- Enable authentication
- Set up backups

---

## Support

For issues or questions:
1. Check the [walkthrough.md](file:///C:/Users/Akshaya-GKT/.gemini/antigravity/brain/4fb13057-9d3a-490d-b113-0331d606c44e/walkthrough.md) for detailed documentation
2. Review API documentation at `/docs`
3. Check browser console and backend logs for errors
