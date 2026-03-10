# 🚀 TrackFlow — JIRA Alternative

**Python-based Project & Issue Tracking System with Developer KPI Analytics**

---

## 📁 Project Structure

```
trackflow/
├── backend/
│   ├── main.py              ← FastAPI App Entry Point
│   ├── database.py          ← SQLAlchemy DB Config
│   ├── requirements.txt     ← Python Dependencies
│   ├── models/
│   │   └── __init__.py      ← All DB Models (User, Ticket, Project, Sprint, KPI...)
│   ├── schemas/
│   │   └── __init__.py      ← Pydantic Request/Response Schemas
│   ├── routes/
│   │   ├── auth.py          ← Login, Register, JWT
│   │   ├── users.py         ← User Management
│   │   ├── tickets.py       ← Ticket CRUD + Activity Log
│   │   ├── projects.py      ← Project Management
│   │   ├── sprints.py       ← Sprint Management
│   │   ├── comments.py      ← Ticket Comments
│   │   ├── kpi.py           ← KPI Calculation & Leaderboard
│   │   └── dashboard.py     ← Dashboard Stats
│   └── utils/
│       ├── auth.py          ← JWT + Password Hashing
│       └── kpi_engine.py    ← KPI Calculation Engine
└── frontend/
    └── index.html           ← Complete UI (No dependencies needed!)
```

---

## 🛠️ Setup & Run

### Step 1: Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Start Backend
```bash
uvicorn main:app --reload --port 8000
```

### Step 3: Seed Admin User (First time only)
```
POST http://localhost:8000/api/auth/seed-admin
```
This creates: `admin@trackflow.com` / `admin123`

### Step 4: Open Frontend
Simply open `frontend/index.html` in your browser.
> **Note:** Frontend works in demo mode (localStorage) without backend.
> To connect to backend, update `const API = 'http://localhost:8000/api'` in index.html.

---

## 🔑 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login → get JWT token |
| GET | `/api/auth/me` | Get current user profile |
| POST | `/api/auth/seed-admin` | Create default admin |

### Tickets
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/tickets/` | Create ticket |
| GET | `/api/tickets/` | List tickets (with filters) |
| GET | `/api/tickets/{id}` | Get ticket details |
| PUT | `/api/tickets/{id}` | Update ticket |
| DELETE | `/api/tickets/{id}` | Delete ticket |
| GET | `/api/tickets/{id}/activity` | Get activity history |

### Projects & Sprints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/projects/` | Create project |
| GET | `/api/projects/` | List projects |
| POST | `/api/sprints/` | Create sprint |
| PUT | `/api/sprints/{id}` | Update sprint status |

### KPI Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/kpi/developer/{id}` | Developer KPI history |
| POST | `/api/kpi/calculate/{id}` | Calculate & save KPI |
| GET | `/api/kpi/team-leaderboard` | Team KPI rankings |
| GET | `/api/kpi/all-developers` | All developers live KPI |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard/stats` | Overview statistics |
| GET | `/api/dashboard/weekly-trend` | 7-day ticket trend |

---

## 👥 User Roles

| Role | Permissions |
|------|-------------|
| **Admin** | Full access — create/delete everything |
| **Manager** | Create projects, sprints, assign tickets |
| **Developer** | See/update assigned tickets only |
| **Viewer** | Read-only access |

---

## 📊 KPI Score Formula

```
KPI Score (0–100) =
  Tickets Resolved   → 25 pts  (max 20/month = full)
  Resolution Time    → 25 pts  (<24hrs = full, >1 week = 0)
  On-time Delivery   → 25 pts  (direct %)
  Bug/Reopen Rate    → 15 pts  (lower = better)
  Story Points Done  → 10 pts  (max 50 pts = full)
```

---

## 🎫 Ticket Types

| Type | Use Case |
|------|----------|
| 🖥️ IT Issue | Server down, hardware, access |
| 💼 Business Issue | Process, client, operational |
| 🚀 Product Development | New features, enhancements |
| 🔄 Change Request | Config changes, deployments |
| 🐛 Bug | Software defects |

## 🔴 Priority Levels
- **Critical** — Production down, immediate action
- **High** — Major impact, same day
- **Medium** — Normal priority, this sprint
- **Low** — Nice to have, backlog

---

## 🔄 Ticket Status Flow

```
OPEN → IN_PROGRESS → IN_REVIEW → TESTING → DONE → CLOSED
            ↑                                        |
            └────────── REOPENED ──────────────────┘
```

---

## 🔧 Switch to PostgreSQL

In `backend/database.py`, change:
```python
DATABASE_URL = "postgresql://username:password@localhost/trackflow"
```

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python 3.10+) |
| Database | SQLite (dev) / PostgreSQL (prod) |
| ORM | SQLAlchemy 2.0 |
| Auth | JWT (python-jose) + bcrypt |
| Frontend | Vanilla HTML/CSS/JS |
| Validation | Pydantic v2 |

---

## 🚀 Production Deployment

```bash
# Using gunicorn
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Using Docker (create Dockerfile)
docker build -t trackflow .
docker run -p 8000:8000 trackflow
```

---

*Built with ❤️ as a JIRA Alternative — TrackFlow v1.0*
