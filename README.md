# CapstoneProject

Full-stack mood journal with sentiment analysis.

## Tech
- Frontend: React (Vite + TailwindCSS + TanStack Query + Chart.js via react-chartjs-2)
- Backend: FastAPI
- Database & Auth: Firebase (Firestore + Authentication)
- Sentiment Analysis: Google Cloud Natural Language API (REST)
- Deploy: Frontend → Vercel, Backend → Railway

## Local Setup

### 1) Backend
```bash
cd backend
python -m venv .venv
. .venv/Scripts/Activate.ps1  # PowerShell
pip install -r requirements.txt
copy env.example .env  # fill values
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2) Frontend
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Env Vars

### backend/.env
- GOOGLE_API_KEY
- FIREBASE_PROJECT_ID
- FIREBASE_CLIENT_EMAIL
- FIREBASE_PRIVATE_KEY (escape newlines as \n)
- or FIREBASE_SERVICE_ACCOUNT_JSON
- ALLOWED_ORIGINS (comma separated, default http://localhost:5173)

### frontend/.env
- VITE_FIREBASE_API_KEY
- VITE_FIREBASE_AUTH_DOMAIN
- VITE_FIREBASE_PROJECT_ID
- VITE_FIREBASE_STORAGE_BUCKET
- VITE_FIREBASE_MESSAGING_SENDER_ID
- VITE_FIREBASE_APP_ID
- VITE_BACKEND_URL (e.g. http://localhost:8000)

## Firestore
Collection: `entries`
- userId: string
- text: string
- sentimentScore: number (-1..1)
- sentimentMagnitude: number (>= 0)
- createdAt: timestamp (UTC)
