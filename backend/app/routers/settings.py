import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import current_user
from app.database import get_session
from app.models import User
from app.schemas import ProfileUpdate, UserOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.put("/profile", response_model=UserOut)
async def update_profile(
    body: ProfileUpdate,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
):
    user.name = body.name
    await db.commit()
    await db.refresh(user)
    return user
