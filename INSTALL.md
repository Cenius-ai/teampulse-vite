# INSTALL.md — Full setup guide

## 1. One-command install (recommended)

```bash
chmod +x install.sh
./install.sh
```

This script is idempotent: it creates `.env` if missing, generates a JWT secret, installs dependencies, runs migrations, seeds demo data, and launches both servers.

## 2. Step-by-step manual install

### 2.1 Clone and configure

```bash
cp .env.example .env
```

Edit `.env` and replace the `cenius-dev-*` placeholder for JWT_SECRET with a strong random value:

```bash
openssl rand -hex 32  # generate one
```

### 2.2 Backend

The backend uses a single package manager: **pip** with `requirements.txt`.

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
python -m app.seed
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The seed step (step 3 above) populates the database with a demo team, 3 users, and 5 days of check-ins.

### 2.3 Frontend

The frontend uses **npm** (matches the committed `package-lock.json`).

```bash
cd frontend
npm ci
npx vite --host 0.0.0.0
```

### 2.4 Verify

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API docs: http://localhost:8000/docs

Log in with `cenius@cenius.ai` / `cenius` to see all screens populated with demo data.

## 3. Production notes

- Switch `DATABASE_URL` in `.env` to a PostgreSQL 14+ connection string.
- Generate a strong `JWT_SECRET` and never commit it.
- Remove demo accounts before deploying.
- Run `cd frontend && npm run build` and serve `dist/` from a static server or the backend.
