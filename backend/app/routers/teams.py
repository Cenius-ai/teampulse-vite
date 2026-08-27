import logging
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.auth import current_user
from app.database import get_session
from app.models import CheckIn, Team, User
from app.schemas import (
    InviteRequest,
    InviteResponse,
    TeamMemberOut,
    TeamOut,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/teams", tags=["teams"])


@router.get("/{team_id}", response_model=TeamOut)
async def get_team(
    team_id: str,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
):
    # Scope query by both team_id AND user's team — a non-member sees 404,
    # never 403, to avoid confirming another team's existence (IDOR).
    team = await db.scalar(
        select(Team)
        .options(selectinload(Team.members))
        .where(Team.id == team_id, Team.id == user.team_id)
    )
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="team not found")

    # Single bulk query for latest check-in per member — avoids N+1.
    member_ids = [m.id for m in team.members]
    latest_map: dict[str, CheckIn] = {}
    if member_ids:
        subq = (
            select(
                CheckIn.user_id,
                func.max(CheckIn.created_at).label("max_created"),
            )
            .where(CheckIn.user_id.in_(member_ids))
            .group_by(CheckIn.user_id)
            .subquery()
        )
        result = await db.execute(
            select(CheckIn).join(
                subq,
                and_(
                    CheckIn.user_id == subq.c.user_id,
                    CheckIn.created_at == subq.c.max_created,
                ),
            )
        )
        latest_map = {c.user_id: c for c in result.scalars().all()}

    members_out: list[TeamMemberOut] = []
    for m in team.members:
        latest = latest_map.get(m.id)
        members_out.append(
            TeamMemberOut(
                id=m.id,
                name=m.name,
                email=m.email,
                latest_mood=latest.mood if latest else None,
                latest_note=latest.note if latest else None,
                latest_checkin_date=latest.created_date if latest else None,
            )
        )

    return TeamOut(
        id=team.id,
        name=team.name,
        invite_code=team.invite_code,
        created_by=team.created_by,
        members=members_out,
    )


@router.get("/{team_id}/checkins")
async def get_team_checkins(
    team_id: str,
    page: int = 1,
    limit: int = 20,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
):
    # Verify membership: check the team exists AND belongs to the user.
    team = await db.scalar(
        select(Team).where(Team.id == team_id, Team.id == user.team_id)
    )
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="team not found")

    # Use COUNT query instead of loading all rows into memory.
    total = await db.scalar(
        select(func.count()).select_from(CheckIn).where(CheckIn.team_id == team_id)
    ) or 0

    offset = (page - 1) * limit
    result = await db.execute(
        select(CheckIn)
        .options(joinedload(CheckIn.user))
        .where(CheckIn.team_id == team_id)
        .order_by(CheckIn.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    checkins = result.unique().scalars().all()

    items = []
    for c in checkins:
        items.append({
            "id": c.id,
            "user_id": c.user_id,
            "user_name": c.user.name,
            "mood": c.mood,
            "note": c.note,
            "created_at": c.created_at,
            "created_date": c.created_date,
        })

    pages = max(1, (total + limit - 1) // limit) if total else 1
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": pages,
    }


@router.post("/invite", response_model=InviteResponse)
async def invite_member(
    body: InviteRequest,
    user: User = Depends(current_user),
    db: AsyncSession = Depends(get_session),
):
    if user.team_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="you must belong to a team")

    team = await db.get(Team, user.team_id)
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="team not found")

    team.invite_code = secrets.token_urlsafe(16)
    await db.commit()

    return InviteResponse(
        invite_code=team.invite_code,
        message=f"Share this code with {body.email} so they can join '{team.name}' during signup.",
    )
