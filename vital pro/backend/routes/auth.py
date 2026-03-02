"""
══════════════════════════════════════════
Vital — Auth Routes (Supabase)
══════════════════════════════════════════
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from supabase_client import get_supabase_client

router = APIRouter()


# ── Request Models ──
class SignupRequest(BaseModel):
    email: str
    password: str
    full_name: str
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    body_fat_pct: Optional[float] = None
    muscle_mass_pct: Optional[float] = None
    conditions: Optional[List[str]] = []
    allergies: Optional[str] = ""
    medications: Optional[str] = ""
    activity_level: str = "moderate"
    diet_preference: str = "regular"
    smartwatch: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


# ── Endpoints ──
@router.post("/signup")
def signup(req: SignupRequest):
    """Register a new user with Supabase Auth and create their profile."""
    try:
        supabase = get_supabase_client()

        # 1. Create auth user
        auth_response = supabase.auth.sign_up({
            "email": req.email,
            "password": req.password,
        })

        if not auth_response.user:
            raise HTTPException(status_code=400, detail="Signup failed")

        user_id = auth_response.user.id

        # 2. Calculate BMI
        bmi = round(req.weight_kg / ((req.height_cm / 100) ** 2), 1)

        # 3. Insert profile
        supabase.table("profiles").insert({
            "id": user_id,
            "full_name": req.full_name,
            "age": req.age,
            "gender": req.gender,
            "height_cm": req.height_cm,
            "weight_kg": req.weight_kg,
            "bmi": bmi,
            "body_fat_pct": req.body_fat_pct,
            "muscle_mass_pct": req.muscle_mass_pct,
            "conditions": req.conditions,
            "allergies": req.allergies,
            "medications": req.medications,
            "activity_level": req.activity_level,
            "diet_preference": req.diet_preference,
            "smartwatch": req.smartwatch,
        }).execute()

        return {
            "message": "Account created successfully",
            "user_id": user_id,
            "bmi": bmi,
            "session": {
                "access_token": auth_response.session.access_token
                if auth_response.session
                else None,
            },
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login")
def login(req: LoginRequest):
    """Authenticate user with Supabase."""
    try:
        supabase = get_supabase_client()
        auth_response = supabase.auth.sign_in_with_password({
            "email": req.email,
            "password": req.password,
        })

        if not auth_response.user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        # Fetch profile
        profile = (
            supabase.table("profiles")
            .select("*")
            .eq("id", auth_response.user.id)
            .single()
            .execute()
        )

        return {
            "message": "Login successful",
            "user": {
                "id": auth_response.user.id,
                "email": auth_response.user.email,
                "profile": profile.data,
            },
            "session": {
                "access_token": auth_response.session.access_token,
                "refresh_token": auth_response.session.refresh_token,
            },
        }

    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/logout")
def logout():
    """Sign out the current user."""
    try:
        supabase = get_supabase_client()
        supabase.auth.sign_out()
        return {"message": "Logged out successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/profile/{user_id}")
def get_profile(user_id: str):
    """Get user profile by ID."""
    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("profiles")
            .select("*")
            .eq("id", user_id)
            .single()
            .execute()
        )
        return result.data
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
