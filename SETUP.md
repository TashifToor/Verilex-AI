# VeriLex AI — Local Setup Guide

## 0. Prerequisites
- **Node.js** 18+ and npm
- **Python** 3.10+
- **PostgreSQL** 14+ (required — backend won't boot without it)
- **Docker** (optional, but easiest way to get Postgres running)
- (Optional) **Redis** — only used for caching, backend runs fine without it

---

## 1. Database — easiest path (Docker)
From the project root (where `docker-compose.yml` is):
```bash
docker compose up -d postgres redis
```
This starts Postgres on `localhost:5432` with:
- user: `verilex`
- password: `verilex_secure_password`
- db: `verilex_db`

(No Docker? Install Postgres locally and create a database + user matching whatever you put in `DATABASE_URL` below.)

---

## 2. Backend setup
```bash
cd verilex-backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
```

Open `.env` and fill in:
- `SECRET_KEY` — generate one:
  ```bash
  python -c "import secrets; print(secrets.token_hex(32))"
  ```
- `DATABASE_URL` — already matches the Docker defaults above; change it if you used your own Postgres.
- `OPENAI_API_KEY` or `GOOGLE_API_KEY` — **see the "AI features" note below before spending time on this.**

Run migrations, then start the server:
```bash
alembic upgrade head
python main.py
```
Backend is now on **http://localhost:8000** (docs at `/docs`).

---

## 3. Frontend setup
```bash
cd verilex-frontend
npm install
```
`.env` is already set up correctly:
```
VITE_API_URL=http://localhost:8000/api
```
Run it:
```bash
npm run dev
```
Frontend is on **http://localhost:3000**. Sign up, log in, and the dashboard should now be pulling real data from your backend.

---

## 4. ⚠️ Important — where things stand in the backend (read this before demoing)

I read through the actual backend code, not just the API routes, so you know exactly what's real vs placeholder:

| Feature | Status |
|---|---|
| Auth (signup/login/JWT/refresh/change password) | ✅ Fully working |
| Contract analysis, scam detection, business verification | ✅ Real rule-based logic (not AI-generated, but not fake either) |
| Reports, stats, dashboard numbers | ✅ Real, computed from your actual data |
| **Document upload** | ⚠️ Backend only stores the **filename/metadata** right now — it does not save the actual file bytes yet (there's a literal `TODO: Implement actual file upload to storage` in `documents.py`). Frontend is wired correctly for whenever you add real storage (local disk or S3). |
| **Legal Assistant (`/legal/ask`)** | ⚠️ Placeholder — always replies "coming soon, consult a lawyer." No LLM is actually wired in yet. |
| **PDF/DOCX report export** | ⚠️ Only JSON export works — PDF/DOCX are TODOs in `report_service.py`. |
| **Settings save (notifications/privacy/security)** | ⚠️ The PUT endpoints accept your changes but don't persist them to the database yet (`TODO: Store settings in database` in `settings_service.py`) — they'll reset on next fetch. |
| `OPENAI_API_KEY` / `GOOGLE_API_KEY` | Not actually called anywhere in the code yet, even though `langchain`/`openai` are in `requirements.txt`. Setting these keys does nothing today — they're there for whenever you wire the LLM in. |

None of this blocks your demo — signup, login, running analyses, and viewing reports all work end-to-end. Just know which parts are "real backend logic" vs "needs a few more hours of backend work" if judges start clicking around.

---

## 5. Quick troubleshooting
- **"password authentication failed" / can't connect to Postgres** → check `DATABASE_URL` matches your actual Postgres user/password/db name.
- **CORS error in browser console** → make sure your frontend URL is in `CORS_ORIGINS` in the backend `.env` (default already includes `localhost:3000`).
- **401 errors right after login** → check `SECRET_KEY` is set (not the placeholder) and that your system clock is correct (JWT expiry is time-based).
- **`alembic upgrade head` fails with "no such table"** → make sure Postgres is actually running and reachable before running migrations.
