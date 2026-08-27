import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


async def _login(client, email="cenius@cenius.ai", password="cenius"):
    resp = await client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return resp.json()["access_token"]


class TestAuth:
    @pytest.mark.asyncio
    async def test_signup_new_user(self, client):
        email = f"test-{uuid.uuid4().hex[:8]}@example.com"
        resp = await client.post(
            "/api/auth/signup",
            json={"email": email, "password": "testpass", "name": "Test User"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert "access_token" in data

    @pytest.mark.asyncio
    async def test_login_success(self, client):
        token = await _login(client)
        assert token is not None

    @pytest.mark.asyncio
    async def test_login_bad_password(self, client):
        resp = await client.post(
            "/api/auth/login",
            json={"email": "cenius@cenius.ai", "password": "wrong"},
        )
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_me_requires_auth(self, client):
        resp = await client.get("/api/me")
        assert resp.status_code == 401


class TestDashboard:
    @pytest.mark.asyncio
    async def test_dashboard_returns_today_mood(self, client):
        token = await _login(client)
        resp = await client.get("/api/dashboard/mood", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        data = resp.json()
        assert "average_mood" in data
        assert "checkin_count" in data
        assert "entries" in data
        assert data["checkin_count"] >= 0


class TestTeams:
    @pytest.mark.asyncio
    async def test_get_team(self, client):
        token = await _login(client)
        me = await client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
        team_id = me.json()["team_id"]
        resp = await client.get(f"/api/teams/{team_id}", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "TeamPulse Crew"
        assert len(data["members"]) == 3

    @pytest.mark.asyncio
    async def test_team_checkins_paginated(self, client):
        token = await _login(client)
        me = await client.get("/api/me", headers={"Authorization": f"Bearer {token}"})
        team_id = me.json()["team_id"]
        resp = await client.get(
            f"/api/teams/{team_id}/checkins?page=1&limit=5",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["items"]) <= 5
        assert data["total"] == 15


class TestSettings:
    @pytest.mark.asyncio
    async def test_update_profile(self, client):
        token = await _login(client)
        resp = await client.put(
            "/api/settings/profile",
            json={"name": "Updated Name"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated Name"


class TestInvite:
    @pytest.mark.asyncio
    async def test_generate_invite(self, client):
        token = await _login(client)
        resp = await client.post(
            "/api/teams/invite",
            json={"email": "someone@example.com"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "invite_code" in data
        assert len(data["invite_code"]) == 22
