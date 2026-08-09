from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, timedelta

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.food_entry import FoodEntry, Quality
from app.schemas.food_entry import StreakOut, SummaryOut
from app.services.streak import compute_streak

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("/streak", response_model=StreakOut)
async def get_streak(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await compute_streak(current_user.id, db)

@router.get("/summary", response_model=SummaryOut)
async def get_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())  # Monday
    week_end = week_start + timedelta(days=6)              # Sunday

    result = await db.execute(
        select(FoodEntry.quality, func.count(FoodEntry.id))
        .where(FoodEntry.user_id == current_user.id)
        .where(FoodEntry.logged_date >= week_start)
        .where(FoodEntry.logged_date <= week_end)
        .group_by(FoodEntry.quality)
    )
    counts = dict(result.all())

    return SummaryOut(
        week_start=week_start,
        week_end=week_end,
        raw_count=counts.get(Quality.raw, 0),
        whole_cooked_count=counts.get(Quality.whole_cooked, 0),
        processed_count=counts.get(Quality.processed, 0),
    )