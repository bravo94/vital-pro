"""
══════════════════════════════════════════
Vital — Health Data Routes (Supabase)
══════════════════════════════════════════
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import date
from supabase_client import get_supabase_client

router = APIRouter()


# ── Request Models ──
class HealthLogRequest(BaseModel):
    user_id: str
    log_type: str  # 'food', 'sleep', 'water', 'exercise'
    data: dict  # Flexible JSON: {meal:'Lunch', calories:500, protein:30, ...}


class HealthScoreRequest(BaseModel):
    user_id: str
    score: int  # 0–100
    breakdown: Optional[dict] = None


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    body_fat_pct: Optional[float] = None
    muscle_mass_pct: Optional[float] = None
    activity_level: Optional[str] = None
    diet_preference: Optional[str] = None


# ── Health Logs ──
@router.post("/log")
def create_health_log(req: HealthLogRequest):
    """Log a health entry (food, sleep, water, exercise)."""
    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("health_logs")
            .insert({
                "user_id": req.user_id,
                "log_type": req.log_type,
                "data": req.data,
            })
            .execute()
        )
        return {"message": f"{req.log_type} logged successfully", "data": result.data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/logs/{user_id}")
def get_health_logs(user_id: str, log_type: Optional[str] = None, limit: int = 50):
    """Get health logs for a user, optionally filtered by type."""
    try:
        supabase = get_supabase_client()
        query = (
            supabase.table("health_logs")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(limit)
        )
        if log_type:
            query = query.eq("log_type", log_type)
        result = query.execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Health Scores ──
@router.post("/score")
def save_health_score(req: HealthScoreRequest):
    """Save a daily health score."""
    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("health_scores")
            .insert({
                "user_id": req.user_id,
                "score": req.score,
                "breakdown": req.breakdown,
            })
            .execute()
        )
        return {"message": "Score saved", "data": result.data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/scores/{user_id}")
def get_health_scores(user_id: str, days: int = 30):
    """Get health scores for a user (last N days)."""
    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("health_scores")
            .select("*")
            .eq("user_id", user_id)
            .order("score_date", desc=True)
            .limit(days)
            .execute()
        )
        return result.data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Disease Risk ──
@router.get("/risks/{user_id}")
def get_risk_assessments(user_id: str):
    """Get disease risk assessments for a user."""
    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("risk_assessments")
            .select("*")
            .eq("user_id", user_id)
            .order("assessed_at", desc=True)
            .execute()
        )
        return result.data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Watch Data ──
@router.get("/watch/{user_id}")
def get_watch_data(user_id: str, limit: int = 100):
    """Get smartwatch synced data."""
    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("watch_data")
            .select("*")
            .eq("user_id", user_id)
            .order("recorded_at", desc=True)
            .limit(limit)
            .execute()
        )
        return result.data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Profile Update ──
@router.put("/profile/{user_id}")
def update_profile(user_id: str, req: ProfileUpdateRequest):
    """Update user profile."""
    try:
        supabase = get_supabase_client()
        update_data = {k: v for k, v in req.dict().items() if v is not None}

        # Recalculate BMI if height or weight changed
        if "height_cm" in update_data or "weight_kg" in update_data:
            current = (
                supabase.table("profiles")
                .select("height_cm, weight_kg")
                .eq("id", user_id)
                .single()
                .execute()
            )
            h = update_data.get("height_cm", current.data["height_cm"])
            w = update_data.get("weight_kg", current.data["weight_kg"])
            update_data["bmi"] = round(w / ((h / 100) ** 2), 1)

        result = (
            supabase.table("profiles")
            .update(update_data)
            .eq("id", user_id)
            .execute()
        )
        return {"message": "Profile updated", "data": result.data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Dashboard Summary ──
@router.get("/dashboard/{user_id}")
def get_dashboard(user_id: str):
    """Get aggregated dashboard data for the user."""
    try:
        supabase = get_supabase_client()

        # Profile
        profile = (
            supabase.table("profiles")
            .select("*")
            .eq("id", user_id)
            .single()
            .execute()
        )

        # Latest score
        score = (
            supabase.table("health_scores")
            .select("*")
            .eq("user_id", user_id)
            .order("score_date", desc=True)
            .limit(1)
            .execute()
        )

        # Today's logs
        today_logs = (
            supabase.table("health_logs")
            .select("*")
            .eq("user_id", user_id)
            .eq("log_date", str(date.today()))
            .execute()
        )

        # Latest risks
        risks = (
            supabase.table("risk_assessments")
            .select("*")
            .eq("user_id", user_id)
            .order("assessed_at", desc=True)
            .limit(6)
            .execute()
        )

        return {
            "profile": profile.data,
            "health_score": score.data[0] if score.data else None,
            "today_logs": today_logs.data,
            "risks": risks.data,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
