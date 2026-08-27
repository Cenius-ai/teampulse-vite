# TeamPulse Usage

This document covers how to interact with the TeamPulse API and navigate the frontend.

## API Base URL

All API endpoints are prefixed with `/api`. If running locally, the base URL is `http://localhost:8000`.

## Authentication

Most endpoints require a JWT token obtained via login or signup. Include the token in the `Authorization` header:

```
Authorization: Bearer <token>
```

### Sign Up

Create a new account. If no invite code is provided, a new team is created for the user.

```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com", "password":"secret123", "name":"Alice"}'
```

Response contains an `access_token`.

### Log In

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com", "password":"secret123"}'
```

### Get Current User

```bash
curl http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer <token>"
```

## Dashboard Mood

Fetch today's mood summary for your team.

```bash
curl http://localhost:8000/api/dashboard/mood \
  -H "Authorization: Bearer <token>"
```

Example response:

```json
{
  "date": "2025-04-10",
  "average_mood": 4.2,
  "checkin_count": 5,
  "entries": [
    {"user_name": "Alice", "mood": 5, "note": "Great day!"},
    ...
  ]
}
```

## Check-Ins

### Create a Check-In

You can check in only once per day.

```bash
curl -X POST http://localhost:8000/api/checkins \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"mood": 4, "note": "Productive day"}'
```

## Teams

### Get Team Details

Returns team info, invite code, and member list with latest check-in.

Replace `{team_id}` with your team’s UUID.

```bash
curl http://localhost:8000/api/teams/{team_id} \
  -H "Authorization: Bearer <token>"
```

### Get Team Check-Ins (Paginated)

```bash
curl "http://localhost:8000/api/teams/{team_id}/checkins?page=1&limit=20" \
  -H "Authorization: Bearer <token>"
```

### Generate an Invite Code

Only the team creator can generate an invite code.

```bash
curl -X POST http://localhost:8000/api/teams/invite \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json"
```

## Settings

### Update Profile Name

```bash
curl -X PUT http://localhost:8000/api/settings/profile \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Updated"}'
```

## Frontend Routes

When the frontend is running (default: `http://localhost:5173`), the following routes are available:

- `/login` – Sign-in form.
- `/signup` – Registration form.
- `/dashboard` – Protected dashboard showing today’s team mood.
- `/team` – Protected team member list with latest check-ins.
- `/history` – Protected paginated history of all check-ins.
- `/settings` – Protected form to update your display name.

All protected routes require authentication; unauthenticated visitors are redirected to `/login`.