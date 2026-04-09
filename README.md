# BJK University — Revenue Operations Dashboard

Production RevOps system tracking every lead from opt-in to closed deal for BJK University's coaching business.

## Architecture

- **Backend:** FastAPI + PostgreSQL + SQLAlchemy
- **Frontend:** React (Vite) + Recharts
- **Deployment:** Render (API + Static Site + Managed PostgreSQL)

## Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
# Set up .env with your DATABASE_URL
python seeds/seed.py    # Load historical data
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Webhook Endpoints
- ClickFunnels: `POST /webhooks/clickfunnels`
- ManyChat: `POST /webhooks/manychat`
- Calendly: `POST /webhooks/calendly`
- Manual Payment: `POST /api/payment`

## API Endpoints
- Dashboard: `GET /api/dashboard`
- Leads: `GET /api/leads`
- Funnel: `GET /api/funnel`
- Health: `GET /api/health`

## Environment Variables Required
See `backend/.env` for the full list. PLACEHOLDER values must be configured before going live.
