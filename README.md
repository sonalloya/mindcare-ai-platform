# Digital Mental Health & Psychological Support System

<div align="center">

🧠 **MindCare** — A student wellness platform providing emotional support, mental health resources, counseling access, and wellness insights.

![Phase](https://img.shields.io/badge/Phase-1%20Foundation-7c3aed)
![Python](https://img.shields.io/badge/Python-3.10+-3776ab)
![Flask](https://img.shields.io/badge/Flask-3.0-000000)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-ff4b4b)
![SQLite](https://img.shields.io/badge/Database-SQLite-003b57)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Database Schema](#database-schema)
- [Development Roadmap](#development-roadmap)
- [Contributing](#contributing)

---

## Overview

This is **Phase 1** of the Digital Mental Health & Psychological Support System — a multi-phase project designed to provide students and young adults with a comprehensive digital wellness platform.

**Phase 1** establishes:
- ✅ Clean, scalable folder structure
- ✅ Flask REST API backend with health-check endpoint
- ✅ Streamlit frontend with sidebar navigation
- ✅ SQLite database with auto-initialization
- ✅ Placeholder pages (Home, Login, Register)
- ✅ Modular, production-ready architecture

---

## Project Structure

```
mental_health_system/
│
├── backend/
│   ├── app.py            # Flask application entry point & factory
│   ├── config.py         # Centralized configuration (all environments)
│   ├── database.py       # SQLite connection & schema initialization
│   ├── models.py         # Python dataclass models (User, MoodLog, Session)
│   └── routes/
│       ├── __init__.py   # Blueprint registry
│       └── auth_routes.py  # Auth placeholders (Phase 2)
│
├── frontend/
│   ├── streamlit_app.py  # Main Streamlit app (navigation + CSS)
│   └── pages/
│       ├── __init__.py
│       ├── home.py       # Home / overview page
│       ├── login.py      # Login placeholder (Phase 2)
│       └── register.py   # Register placeholder (Phase 2)
│
├── database/
│   └── mental_health.db  # Auto-created by backend on first run
│
├── assets/
│   ├── images/           # Platform imagery
│   └── icons/            # SVG icons
│
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Layer      | Technology       | Purpose                          |
|------------|-----------------|----------------------------------|
| Backend    | Python + Flask   | REST API                         |
| Frontend   | Streamlit        | Interactive web UI               |
| Database   | SQLite           | Lightweight relational database  |
| AI (Phase 3) | Gemini API     | AI-powered mental health chat    |

---

## Quick Start

### Prerequisites

- Python 3.10 or later
- pip (Python package manager)

### 1. Navigate to the project

```powershell
cd "mental_health_system"
```

### 2. Create a virtual environment (recommended)

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

---

## Running the Application

### Terminal 1 — Start the Flask Backend

```powershell
cd backend
python app.py
```

Expected output:
```
2026-06-08 09:00:00  INFO     __main__ — Database ready at: .../database/mental_health.db
2026-06-08 09:00:00  INFO     __main__ — Flask server starting on http://0.0.0.0:5000
 * Running on http://127.0.0.1:5000
```

### Terminal 2 — Start the Streamlit Frontend

```powershell
cd frontend
streamlit run streamlit_app.py
```

Expected output:
```
  You can now view your Streamlit app in your browser.
  Local URL:  http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Open **http://localhost:8501** in your browser.

---

## API Endpoints

| Method | Endpoint              | Description                    | Status    |
|--------|-----------------------|--------------------------------|-----------|
| GET    | `/api/health`         | Health check                   | ✅ Active |
| GET    | `/api/info`           | API endpoint map               | ✅ Active |
| POST   | `/api/auth/register`  | User registration              | 🔜 Phase 2 |
| POST   | `/api/auth/login`     | User login                     | 🔜 Phase 2 |
| POST   | `/api/auth/logout`    | User logout                    | 🔜 Phase 2 |

### Health Check Example

```bash
curl http://localhost:5000/api/health
```

```json
{
  "status": "running",
  "message": "Mental Health Support System API is active",
  "version": "1.0.0",
  "app_name": "Digital Mental Health & Psychological Support System"
}
```

---

## Database Schema

### users (Phase 1)

| Column      | Type      | Constraints             |
|-------------|-----------|-------------------------|
| id          | INTEGER   | PRIMARY KEY AUTOINCREMENT |
| name        | TEXT      | NOT NULL                |
| email       | TEXT      | UNIQUE NOT NULL         |
| password    | TEXT      | NOT NULL (hashed P2)    |
| role        | TEXT      | NOT NULL DEFAULT 'student' |
| created_at  | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP |

### mood_logs (placeholder — Phase 2)

| Column      | Type      | Description              |
|-------------|-----------|--------------------------|
| id          | INTEGER   | Primary key              |
| user_id     | INTEGER   | FK → users.id            |
| mood_score  | INTEGER   | 1 (low) – 10 (high)      |
| note        | TEXT      | Optional journal entry   |
| logged_at   | TIMESTAMP | Auto-timestamp           |

### sessions (placeholder — Phase 3)

| Column        | Type      | Description                 |
|---------------|-----------|-----------------------------|
| id            | INTEGER   | Primary key                 |
| user_id       | INTEGER   | FK → users.id               |
| counselor_id  | INTEGER   | FK → users.id (counselor)   |
| scheduled_at  | TIMESTAMP | Appointment datetime        |
| status        | TEXT      | pending / confirmed / done  |
| notes         | TEXT      | Session notes               |

---

## Development Roadmap

| Phase | Focus                          | Key Features                                      |
|-------|--------------------------------|---------------------------------------------------|
| ✅ 1  | **Foundation**                 | Folder structure, Flask API, Streamlit UI, SQLite |
| 🔜 2  | **Authentication**             | Register, Login, JWT, bcrypt, session management  |
| 🔜 3  | **AI & Counseling**            | Gemini chatbot, session booking, mood tracking    |
| 🔜 4  | **Resources & Peer Support**   | Resource hub, moderated community forum           |
| 🔜 5  | **Analytics & Insights**       | Wellness dashboards, progress tracking, reports   |

---

## Environment Variables

Create a `.env` file in the `backend/` directory for sensitive settings:

```env
# App
APP_ENV=development
SECRET_KEY=your-very-secure-secret-key

# Future: Gemini AI (Phase 3)
GEMINI_API_KEY=your-gemini-api-key

# Future: Email (Phase 4)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your@email.com
MAIL_PASSWORD=your-app-password
```

---

## .gitignore Recommendations

```
# Database
database/*.db

# Virtual environment
venv/
.venv/

# Environment variables
.env

# Python cache
__pycache__/
*.pyc
*.pyo

# OS
.DS_Store
Thumbs.db
```

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/phase-2-auth`
3. Follow the existing code style and add comments
4. Submit a pull request against `main`

---

<div align="center">

Built with ❤️ for student mental wellness

</div>
