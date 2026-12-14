# SkillLens AI — AI-Powered Resume Analyzer & Career Recommendation System

A full-stack SaaS web application built with **React, Tailwind CSS, Recharts, FastAPI, spaCy, Sentence Transformers, Scikit-learn, PyMuPDF, python-docx, and MySQL (SQLAlchemy)**. It analyzes PDF and DOCX resumes against job descriptions using explainable NLP scoring, recommends suitable job roles, and generates personalized, non-fabricating career & resume improvement roadmaps.

---

## Key Features

- **JWT Authentication & Profile Management:** Registration, login, logout, bcrypt password hashing, protected dashboard, profile editing, and password updates.
- **Secure Resume Upload & Extraction:** Validates `.pdf` and `.docx` extensions, MIME types, file size (≤ 5 MB), and binary magic bytes. Uses **PyMuPDF** and **python-docx** (including tables) and detects **scanned image-only PDFs** cleanly with an explicit OCR notice.
- **NLP Resume Parsing (Zero Fabrication):** Extracts candidate info, contact links, summary, education, work experience, internships, projects, certifications, and achievements using **spaCy** and structural rules without inventing missing details.
- **6-Category Skill Extraction:** Organizes skills into Programming Languages, Frameworks & Libraries, Databases, Developer Tools, Cloud & DevOps, and Soft Skills.
- **Job Description Analyzer:** Extracts required skills, preferred skills, qualifications, experience requirements, responsibilities, and domain keywords.
- **Explainable Compatibility Scoring:** Combines Skills Match (35%), Semantic Similarity via Sentence Transformers / TF-IDF fallback (25%), Keyword Coverage (20%), Experience Relevance (12%), and Education Relevance (8%) with a clear disclaimer that it is an estimated compatibility score.
- **AI Improvements, Role Matches & Career Roadmap:** Identifies weak action verbs, missing keywords, project/summary enhancements, suitable job roles with explanations, skill gaps, certifications, and a 30/60/90-day learning roadmap. Optional **Anthropic Claude API** integration is supported when `ANTHROPIC_API_KEY` is provided.
- **Interactive Dashboard & History Comparison:** Recharts trend & distribution charts, side-by-side analysis comparison, and downloadable **PDF** / **JSON** reports.

---

## Project Structure

```
AI-Resume-Analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point & CORS
│   │   ├── config.py            # Environment settings
│   │   ├── database.py          # SQLAlchemy engine & sessions
│   │   ├── models/              # 6 ORM models (MySQL + SQLite compatible)
│   │   ├── schemas/             # Pydantic v2 request/response schemas
│   │   ├── nlp/                 # Extraction, spaCy parsing, ATS, recommender, Claude client
│   │   ├── services/            # Auth, resume, analysis, dashboard services
│   │   ├── routes/              # REST API endpoints
│   │   └── utils/               # JWT/bcrypt, secure upload handler, PDF report generator
│   ├── tests/                   # Pytest unit & end-to-end integration tests
│   ├── requirements.txt
│   └── .env.example
├── database/
│   ├── schema.sql               # MySQL 8.0+ / 9.x DDL script
│   └── setup.md
├── docs/
│   ├── ARCHITECTURE.md
│   └── API.md
├── frontend/
│   ├── src/
│   │   ├── api/                 # Axios client with JWT interceptor
│   │   ├── context/             # AuthContext & ToastContext
│   │   ├── components/          # Layout, UI primitives, Recharts, analysis panels
│   │   └── pages/               # Landing, Login, Register, Dashboard, Resumes, Analyzer, History, Career, Profile
│   ├── package.json
│   └── vite.config.js
├── .env.example
└── README.md
```

---

## Installation & Setup

### 1. Configure Environment Variables

Copy `.env.example` to `.env` in the project root (or `backend/.env`):

```powershell
Copy-Item .env.example .env
```

Edit `.env` with your MySQL password and a strong `JWT_SECRET_KEY`:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=ai_resume_analyzer
JWT_SECRET_KEY=replace_with_a_long_random_secret_string
# Optional: leave blank to use built-in local NLP engine
ANTHROPIC_API_KEY=
```

> **Quick-start note:** If `DATABASE_URL` and `DB_PASSWORD` are omitted or left as `CHANGE_ME`, the backend automatically uses a local SQLite database (`backend/resume_analyzer.db`) so beginners can test immediately before configuring MySQL.

### 2. Set Up & Verify MySQL Database

See [database/setup.md](database/setup.md) and execute [database/schema.sql](database/schema.sql) on your MySQL server (or let `init_db()` auto-create the database and tables on startup), then verify live MySQL connectivity:

```powershell
.\backend\.venv\Scripts\python.exe backend\verify_mysql.py
```

### 3. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m spacy download en_core_web_sm
```

Start the FastAPI server:

```powershell
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs will be available at `http://127.0.0.1:8000/docs`.

### 4. Frontend Setup

In a new terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Running Tests

```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```
