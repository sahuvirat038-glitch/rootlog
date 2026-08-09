from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime, date
from app.models.food_entry import Quality

class FoodEntryCreate(BaseModel):
    meal_name : str
    quality : Quality
    notes : Optional[str] = None
    logged_date:Optional[date] = None

class FoodEntryUpdate(BaseModel):
    meal_name: Optional[str] = None
    quality: Optional[Quality] = None
    notes: Optional[str] = None

class FoodEntryOut(BaseModel):
    id : UUID
    meal_name: str
    quality: Quality
    notes: Optional[str] = None
    logged_date : datetime
    created_at: datetime

    class Config:
        from_attributes = True

class StreakOut(BaseModel):
    current_streak: int
    longest_streak: int
    total_clean_day: int

class SummaryOut(BaseModel):
    week_start: datetime
    week_end: datetime
    raw_count : int
    whole_cooked_count: int
    processed_count: int

    class Config:
        from_attributes = True

