import asyncio
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.auth import hash_password
from app.database import SessionLocal
from app.models import CheckIn, Team, User

logger = logging.getLogger(__name__)

DEMO_TEAM_NAME = "TeamPulse Crew"
DEMO_USERS = [
    {"name": "Cenius Admin", "email": "cenius@cenius.ai", "password": "cenius"},
    {"name": "Rosa Okafor", "email": "rosa@teampulse.demo", "password": "demo123"},
    {"name": "Leo Bergmann", "email": "leo@teampulse.demo", "password": "demo123"},
]

CHECKIN_NOTES = [
    "Feeling great, shipped the redesign!",
    "Steady progress on the API layer.",
    "Bit tired but productive morning.",
    "Awesome sprint planning session.",
    "Cleared the bug backlog, phew!",
    "Helped Rosa with the dashboard PR.",
    "Researching new auth patterns.",
    "Quiet day, focused deep work.",
    "Pair-programmed with Leo — fun!",
    "Deployment went smoothly, celebrating.",
    "Docs update and code review day.",
    "Tackling tech debt, long overdue.",
    "Onboarding session with the new hire.",
    "Wrestling with a flaky test suite.",
    "Sketching architecture for v2.",
]

MOODS = [5, 4, 4, 5, 3, 4, 5, 3, 4, 5, 3, 4, 4, 3, 5]


async def seed():
    logger.info("Seeding demo data …")
    async with SessionLocal() as db:
        existing = await db.scalar(select(User).where(User.email == "cenius@cenius.ai"))
        if existing is not None:
            logger.info("Seed data already present, skipping.")
            return

        # Create team
        team = Team(name=DEMO_TEAM_NAME, invite_code="joinus42")
        db.add(team)
        await db.flush()

        # Create users
        users = []
        for u in DEMO_USERS:
            user = User(
                email=u["email"],
                password_hash=hash_password(u["password"]),
                name=u["name"],
                team_id=team.id,
            )
            db.add(user)
            users.append(user)
        await db.flush()

        team.created_by = users[0].id

        # Create check-ins across the last 5 days (including today)
        today = datetime.now(timezone.utc)
        for day_offset in range(4, -1, -1):
            day = today - timedelta(days=day_offset)
            date_str = day.strftime("%Y-%m-%d")
            for i, user in enumerate(users):
                note_idx = (day_offset * 3 + i) % len(CHECKIN_NOTES)
                mood_idx = (day_offset * 3 + i) % len(MOODS)
                checkin = CheckIn(
                    user_id=user.id,
                    team_id=team.id,
                    mood=MOODS[mood_idx],
                    note=CHECKIN_NOTES[note_idx],
                    created_at=day,
                    created_date=date_str,
                )
                db.add(checkin)

        await db.commit()
        logger.info("Seed complete: 1 team, %d users, %d check-ins", len(users), len(users) * 5)


if __name__ == "__main__":
    asyncio.run(seed())
