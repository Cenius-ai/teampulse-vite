import logging

from fastapi import APIRouter, Depends

from app.auth import current_user
from app.models import User
from app.schemas import UserOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["user"])


@router.get("/me", response_model=UserOut)
async def get_me(user: User = Depends(current_user)):
    return user
