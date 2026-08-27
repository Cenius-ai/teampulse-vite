#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

# ── Generate secrets if missing ─────────────────────────────────────
if [ ! -f .env ]; then
  cp .env.example .env
  JWT_SECRET=$(openssl rand -hex 32)
  sed -i "s/cenius-dev-a1b2c3d4e5f6a7b8/$JWT_SECRET/" .env
  echo "→ .env created with generated JWT_SECRET"
else
  echo "→ .env already exists, skipping"
fi

# ── Backend ─────────────────────────────────────────────────────────
echo "→ Installing backend dependencies …"
pip install -r backend/requirements.txt --quiet

echo "→ Running database migrations …"
cd backend
alembic upgrade head

echo "→ Seeding demo data …"
python -m app.seed

echo "→ Starting backend on http://0.0.0.0:8000 …"
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# ── Frontend ────────────────────────────────────────────────────────
echo "→ Installing frontend dependencies …"
cd frontend
npm ci --silent

echo "→ Starting frontend on http://0.0.0.0:5173 …"
npx vite --host 0.0.0.0 &
FRONTEND_PID=$!
cd ..

echo ""
echo "══════════════════════════════════════════════════════════════"
echo "  TeamPulse is running!"
echo "  Frontend : http://localhost:5173"
echo "  Backend  : http://localhost:8000"
echo "  API docs : http://localhost:8000/docs"
echo ""
echo "  Demo login: cenius@cenius.ai / cenius"
echo "══════════════════════════════════════════════════════════════"
echo ""

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
