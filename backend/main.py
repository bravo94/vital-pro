"""
══════════════════════════════════════════
Vital — Health Intelligence OS
FastAPI Backend Server
══════════════════════════════════════════

Run with:  uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.auth import router as auth_router
from routes.health import router as health_router


app = FastAPI(
    title="Vital Health Intelligence OS",
    description="AI-powered preventive health intelligence API",
    version="1.0.0",
)

# CORS — allow frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(health_router, prefix="/api/health", tags=["Health"])


@app.get("/")
def root():
    return {
        "app": "Vital — Health Intelligence OS",
        "status": "running",
        "version": "1.0.0",
    }
from pydantic import BaseModel

class User(BaseModel):
    email: str
    password: str


@app.post("/signup")
def signup(user: User):
    return {
        "message": "User received",
        "email": user.email
}