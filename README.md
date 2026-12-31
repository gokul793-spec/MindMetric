# MindMetric

AI-driven adaptive cognitive assessment platform built with **FastAPI**, **PostgreSQL (Neon)**, **scikit-learn**, and **React (Vite)**.

## Key Features

- **Adaptive Assessment Engine:** Adjusts question difficulty (`Easy`, `Medium`, `Hard`) dynamically after each answer using Item Response Theory ($\theta$) and Logistic Regression.
- **ML Proficiency & Persona Profiling:** Evaluates completed sessions with a Random Forest tier classifier (`Needs Support`, `Developing`, `Proficient`, `Mastery`) and K-Means behavioral clustering.
- **Explainable AI Reports:** Interactive Recharts visualizations including a Cognitive Domain Radar, IRT $\theta$ trajectory, Random Forest feature drivers, tier probabilities, and personalized recommendations.
- **Role-Based Access & Admin Panel:** JWT authentication with refresh tokens, student dashboards, and an Admin Question Bank for adding, editing, filtering, and toggling questions across four cognitive domains.

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, FastAPI, SQLAlchemy, PostgreSQL (Neon), Uvicorn |
| **AI / ML** | scikit-learn (Logistic Regression, Random Forest, K-Means), Joblib, NumPy |
| **Frontend** | React, Vite, React Router, Recharts, Lucide React |

## Project Structure

```text
MindMetric/
├── backend/          # FastAPI app, SQLAlchemy models, ML pipeline & saved .joblib artifacts
├── frontend/         # React + Vite client application
├── .gitignore
└── README.md
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- **Git**

## Local Setup (For Teammates)

### 1. Clone the Repository

```bash
git clone [https://github.com/gokul793-spec/MindMetric.git](https://github.com/gokul793-spec/MindMetric.git)
cd MindMetric
```

### 2. Configure Environment Variables

Request the shared environment values privately from the repo owner and create two local `.env` files (both are gitignored):

- **`backend/.env`** — Database URL (`DATABASE_URL`), JWT secret key, and backend settings.
- **`frontend/.env`** — Local API base URL:

```env
VITE_API_URL=[http://127.0.0.1:8000/api/v1](http://127.0.0.1:8000/api/v1)
```

### 3. Run the Backend (Terminal 1)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

> **macOS / Linux:** Activate the virtual environment with `source .venv/bin/activate`.

API docs will be available at `http://127.0.0.1:8000/docs`. The shared Neon database is already seeded and pre-trained `.joblib` models are included in the repository.

### 4. Run the Frontend (Terminal 2)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## Promoting a User to Admin

New accounts default to the `student` role. To grant `admin` access for the Question Bank panel, run from `backend/` with `.venv` active:

```powershell
python -c "from app.database import SessionLocal; from app.models import User; db = SessionLocal(); u = db.query(User).filter(User.email == 'user@example.com').first(); u.role = 'admin'; db.commit(); print('Updated:', u.email, '->', u.role); db.close()"
```

## Team Git Workflow

Always pull the latest changes before starting new work:

```bash
git pull origin main
```

Push updates cleanly after testing locally:

```bash
git add .
git commit -m "Describe your change"
git push origin main
```