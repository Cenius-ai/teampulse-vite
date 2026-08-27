from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


# ── Auth ──────────────────────────────────────────────────────────────

class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    name: str = Field(min_length=1, max_length=200)
    invite_code: str | None = Field(default=None, max_length=32)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── User ─────────────────────────────────────────────────────────────

class UserOut(BaseModel):
    id: str
    email: str
    name: str
    team_id: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=200)


# ── CheckIn ──────────────────────────────────────────────────────────

class CheckInCreate(BaseModel):
    mood: int = Field(ge=1, le=5)
    note: str | None = Field(default=None, max_length=500)


class CheckInOut(BaseModel):
    id: str
    user_id: str
    team_id: str
    mood: int
    note: str | None
    created_at: datetime
    created_date: str

    model_config = {"from_attributes": True}


class CheckInWithUser(BaseModel):
    id: str
    user_id: str
    user_name: str
    mood: int
    note: str | None
    created_at: datetime
    created_date: str

    model_config = {"from_attributes": True}


# ── Dashboard ─────────────────────────────────────────────────────────

class MoodEntry(BaseModel):
    user_name: str
    mood: int
    note: str | None


class DashboardMoodResponse(BaseModel):
    date: str
    average_mood: float
    checkin_count: int
    entries: list[MoodEntry]


# ── Team ──────────────────────────────────────────────────────────────

class TeamMemberOut(BaseModel):
    id: str
    name: str
    email: str
    latest_mood: int | None
    latest_note: str | None
    latest_checkin_date: str | None


class TeamOut(BaseModel):
    id: str
    name: str
    invite_code: str
    created_by: str
    members: list[TeamMemberOut]

    model_config = {"from_attributes": True}


class InviteRequest(BaseModel):
    email: EmailStr


class InviteResponse(BaseModel):
    invite_code: str
    message: str


# ── Paginated CheckIns ───────────────────────────────────────────────

class PaginatedCheckIns(BaseModel):
    items: list[CheckInWithUser]
    total: int
    page: int
    limit: int
    pages: int
