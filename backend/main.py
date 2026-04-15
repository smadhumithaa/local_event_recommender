from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

# Load env vars
load_dotenv()

from database import init_db
from auth import router as auth_router
from models import User, Event, UserInteraction


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_db([User, Event, UserInteraction])
        print("[SUCCESS] Database initialized")
    except Exception as e:
        print("[ERROR] Database init failed:", e)
    yield
    print("[INFO] App shutdown")


app = FastAPI(
    title="Local Event Recommender API",
    lifespan=lifespan
)

# ✅ CORS (CORRECT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174", # Added this origin
        "http://127.0.0.1:5174"  # Added this origin
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Handle HTTPException (401, 403, 404 etc.)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail},
        headers={
            "Access-Control-Allow-Origin": "http://localhost:5173",
            "Access-Control-Allow-Headers": "*",
        },
    )

# ✅ Handle Validation Errors (422)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "message": "Validation Error",
            "errors": exc.errors()
        },
        headers={
            "Access-Control-Allow-Origin": "http://localhost:5173",
            "Access-Control-Allow-Headers": "*",
        },
    )

# ✅ Handle ALL other crashes (500)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print("[CRITICAL] Unhandled Exception:", exc)
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal Server Error",
            "detail": str(exc)
        },
        headers={
            "Access-Control-Allow-Origin": "http://localhost:5173",
            "Access-Control-Allow-Headers": "*",
        },
    )

@app.get("/")
def read_root():
    return {"message": "Local Event Recommender API Running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

from users import router as users_router
from events import router as events_router
from analytics_routes import router as analytics_router  # NEW

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(events_router)
app.include_router(analytics_router)  # NEW

