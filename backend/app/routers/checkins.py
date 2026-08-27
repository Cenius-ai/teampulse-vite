import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.auth import current_user
from app.cache import dashboard_cache
from app.database import get_session
from app.models import CheckIn, User
from app.schemas import CheckInCreate, CheckInOut, DashboardMoodResponse, MoodEntry

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["checkins"])


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _dashboard_cache_key(team_id: str) -> str:
    return f"dashboard:{team_id}:{today_str()}"


@router.post("/checkins", response_model=CheckInOut, status_code=status.HTTP_201_CREATED)
async def create_checkin(
    body: CheckInCreate,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
):
    if user.team_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="you must belong to a team")

    today = today_str()
    existing = await db.scalar(
        select(CheckIn).where(CheckIn.user_id == user.id, CheckIn.created_date == today)
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="you have already checked in today",
        )

    checkin = CheckIn(
        user_id=user.id,
        team_id=user.team_id,
        mood=body.mood,
        note=body.note,
        created_date=today,
    )
    db.add(checkin)
    await db.commit()
    await db.refresh(checkin)

    # Invalidate cached dashboard so the new check-in appears immediately.
    dashboard_cache.delete(_dashboard_cache_key(user.team_id))

    return checkin


@router.get("/dashboard/mood", response_model=DashboardMoodResponse)
async def get_dashboard_mood(
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
):
    if user.team_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="you must belong to a team")

    cache_key = _dashboard_cache_key(user.team_id)
    cached = dashboard_cache.get(cache_key)
    if cached is not None:
        return cached

    today = today_str()
    result = await db.execute(
        select(CheckIn)
        .options(joinedload(CheckIn.user))
        .where(CheckIn.team_id == user.team_id, CheckIn.created_date == today)
        .order_by(CheckIn.created_at.desc())
    )
    checkins = result.unique().scalars().all()

    if not checkins:
        response = DashboardMoodResponse(date=today, average_mood=0.0, checkin_count=0, entries=[])
    else:
        total_mood = sum(c.mood for c in checkins)
        entries = [MoodEntry(user_name=c.user.name, mood=c.mood, note=c.note) for c in checkins]
        response = DashboardMoodResponse(
            date=today,
            average_mood=round(total_mood / len(checkins), 2),
            checkin_count=len(checkins),
            entries=entries,
        )

    dashboard_cache.set(cache_key, response)
    return response
