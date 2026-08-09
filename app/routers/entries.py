from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from datetime import date
from typing import Optional

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.food_entry import FoodEntry, Quality
from app.schemas.food_entry import FoodEntryCreate, FoodEntryUpdate, FoodEntryOut

router = APIRouter(prefix="/entries", tags=["entries"])

@router.post("", response_model=FoodEntryOut, status_code=status.HTTP_201_CREATED)
async def create_entry(
    entry_in: FoodEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_entry = FoodEntry(
        user_id=current_user.id,
        meal_name=entry_in.meal_name,
        quality=entry_in.quality,
        notes=entry_in.notes,
        logged_date=entry_in.logged_date or date.today(),
    )
    db.add(new_entry)
    await db.commit()
    await db.refresh(new_entry)
    return new_entry

@router.get("", response_model=list[FoodEntryOut])
async def list_entries(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    quality: Optional[Quality] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(FoodEntry).where(FoodEntry.user_id == current_user.id)
    if start_date:
        query = query.where(FoodEntry.logged_date >= start_date)
    if end_date:
        query = query.where(FoodEntry.logged_date <= end_date)
    if quality:
        query = query.where(FoodEntry.quality == quality)

    result = await db.execute(query.order_by(FoodEntry.logged_date.desc()))
    return result.scalars().all()

@router.get("/{entry_id}", response_model=FoodEntryOut)
async def get_entry(
    entry_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = await _get_owned_entry(entry_id, current_user.id, db)
    return entry

@router.put("/{entry_id}", response_model=FoodEntryOut)
async def update_entry(
    entry_id: UUID,
    entry_in: FoodEntryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = await _get_owned_entry(entry_id, current_user.id, db)

    update_data = entry_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(entry, field, value)

    await db.commit()
    await db.refresh(entry)
    return entry

@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(
    entry_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = await _get_owned_entry(entry_id, current_user.id, db)
    await db.delete(entry)
    await db.commit()

async def _get_owned_entry(entry_id: UUID, user_id: UUID, db: AsyncSession) -> FoodEntry:
    result = await db.execute(select(FoodEntry).where(FoodEntry.id == entry_id))
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    if entry.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access this entry")
    return entry