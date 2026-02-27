"""
══════════════════════════════════════════
Vital — Health Intelligence OS
Supabase Client Configuration
══════════════════════════════════════════
"""

import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


def get_supabase_client() -> Client:
    """Create and return a Supabase client instance."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "Missing Supabase credentials. "
            "Set SUPABASE_URL and SUPABASE_KEY in backend/.env"
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ══════════════════════════════════════════
# SUPABASE TABLE SCHEMAS (SQL)
# Run these in Supabase SQL Editor to create tables
# ══════════════════════════════════════════
SETUP_SQL = """
-- Users profile (extends Supabase auth.users)
CREATE TABLE IF NOT EXISTS profiles (
    id UUID REFERENCES auth.users(id) PRIMARY KEY,
    full_name TEXT,
    age INTEGER,
    gender TEXT,
    height_cm REAL,
    weight_kg REAL,
    bmi REAL,
    body_fat_pct REAL,
    muscle_mass_pct REAL,
    activity_level TEXT DEFAULT 'moderate',
    diet_preference TEXT DEFAULT 'regular',
    smartwatch TEXT,
    conditions TEXT[],
    allergies TEXT,
    medications TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Daily health logs
CREATE TABLE IF NOT EXISTS health_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES profiles(id),
    log_date DATE DEFAULT CURRENT_DATE,
    log_type TEXT NOT NULL,  -- 'food', 'sleep', 'water', 'exercise'
    data JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Health scores
CREATE TABLE IF NOT EXISTS health_scores (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES profiles(id),
    score_date DATE DEFAULT CURRENT_DATE,
    score INTEGER CHECK (score >= 0 AND score <= 100),
    breakdown JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Disease risk assessments
CREATE TABLE IF NOT EXISTS risk_assessments (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES profiles(id),
    disease TEXT NOT NULL,
    risk_pct REAL CHECK (risk_pct >= 0 AND risk_pct <= 100),
    factors JSONB,
    assessed_at TIMESTAMPTZ DEFAULT NOW()
);

-- Smartwatch synced data
CREATE TABLE IF NOT EXISTS watch_data (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES profiles(id),
    device TEXT,
    heart_rate INTEGER,
    spo2 REAL,
    steps INTEGER,
    calories_burned INTEGER,
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

-- Row Level Security (RLS) policies
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE health_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE health_scores ENABLE ROW LEVEL SECURITY;
ALTER TABLE risk_assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE watch_data ENABLE ROW LEVEL SECURITY;

-- Users can only access their own data
CREATE POLICY "Users can view own profile"
    ON profiles FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can update own profile"
    ON profiles FOR UPDATE USING (auth.uid() = id);
CREATE POLICY "Users can insert own profile"
    ON profiles FOR INSERT WITH CHECK (auth.uid() = id);

CREATE POLICY "Users own health_logs"
    ON health_logs FOR ALL USING (auth.uid() = user_id);
CREATE POLICY "Users own health_scores"
    ON health_scores FOR ALL USING (auth.uid() = user_id);
CREATE POLICY "Users own risk_assessments"
    ON risk_assessments FOR ALL USING (auth.uid() = user_id);
CREATE POLICY "Users own watch_data"
    ON watch_data FOR ALL USING (auth.uid() = user_id);
"""
