from datetime import date, timedelta
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.food_entry import FoodEntry, Quality
from app.schemas.food_entry import StreakOut

async def compute_streak(user_id: UUID, db: AsyncSession) -> StreakOut:
    result = await db.execute(
        select(FoodEntry.logged_date, FoodEntry.quality)
        .where(FoodEntry.user_id == user_id)
    )
    rows = result.all()

    by_date: dict[date, bool] = {}
    for logged_date, quality in rows:
        is_processed = quality == Quality.processed
        by_date[logged_date] = by_date.get(logged_date, True) and not is_processed

    # Current streak: walk backward from today
    current_streak = 0
    d = date.today()
    while by_date.get(d) is True:
        current_streak += 1
        d -= timedelta(days=1)

    # Longest streak: walk sorted dates, track consecutive runs
    longest_streak = 0
    run = 0
    prev_date = None
    for d in sorted(by_date):
        if by_date[d]:
            run = run + 1 if prev_date == d - timedelta(days=1) else 1
            longest_streak = max(longest_streak, run)
        else:
            run = 0
        prev_date = d

    total_clean_days = sum(1 for is_clean in by_date.values() if is_clean)

    return StreakOut(
        current_streak=current_streak,
        longest_streak=longest_streak,
        total_clean_day=total_clean_days,
    )