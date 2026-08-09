from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, ForeignKey, func, Enum, Date
from datetime import datetime, date
from app.database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid
from enum import Enum as PyEnum

class Quality(str, PyEnum):
    raw = "raw"
    whole_cooked = "whole_cooked"
    processed = "processed"

class FoodEntry(Base):
    __tablename__ = "food_entries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    user_id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), index=True)
    meal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    quality: Mapped[Quality] = mapped_column(Enum(Quality), nullable=False)
    notes: Mapped[str] = mapped_column(String(255), nullable=True)
    logged_date: Mapped[date] = mapped_column(Date, nullable=False, default=date.today,server_default=func.current_date())

