# MySQL Database Setup Instructions

This application uses **SQLAlchemy 2.x** with **PyMySQL** (`mysql+pymysql://...`) as its primary relational database backend, and falls back to local SQLite only when MySQL credentials (`DB_PASSWORD` / `DATABASE_URL`) are not yet configured in `.env`.

## 1. Ensure MySQL Server Is Running (Windows)

Check the status of installed MySQL Windows services:

```powershell
Get-Service *mysql*
```

If your MySQL service is `Stopped`, start it (run PowerShell as Administrator if required):

```powershell
# Start MySQL 9.7 (if installed)
Start-Service MySQL97

# Or start MySQL 8.0 (if using MySQL 8.0)
Start-Service MySQL80
```

## 2. Configure `.env` (No Hardcoded Passwords)

Open `.env` in the project root and set `DB_PASSWORD` to your local MySQL root password:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_actual_mysql_password
DB_NAME=ai_resume_analyzer
```

> Special characters in `DB_PASSWORD` (such as `@`, `#`, `:`, `/`) are automatically URL-encoded by [config.py](file:///c:/Users/vigne/Downloads/AI-Resume-Analyzer/backend/app/config.py).

## 3. Create Database & Tables

You can either:
- Run [schema.sql](file:///c:/Users/vigne/Downloads/AI-Resume-Analyzer/database/schema.sql) in MySQL Workbench or CLI:
  ```powershell
  & "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < database\schema.sql
  ```
- **Or** let the backend create the `ai_resume_analyzer` database and all 6 tables automatically on startup (`init_db()`).

## 4. Verify Live MySQL Connectivity & Persistence

Run the verification script after updating `.env`:

```powershell
.\backend\.venv\Scripts\python.exe backend\verify_mysql.py
```

Or start the backend and inspect `GET http://127.0.0.1:8000/api/health` — it should report `"database_dialect": "mysql"` and `"database_connected": true`.

## 5. Tables Created

1. `users` — User accounts, hashed passwords, profile metadata.
2. `resumes` — Uploaded file metadata, SHA-256 hash, extraction status, raw text (`LONGTEXT`), and parsed JSON sections.
3. `extracted_skills` — Normalized skill rows linked to `resumes` with category and confidence.
4. `job_descriptions` — Saved job postings and extracted requirements/keywords JSON.
5. `resume_analyses` — Explainable ATS compatibility sub-scores, matched/missing skills, and explanations.
6. `recommendations` — Personalized resume improvements, job role matches, and career roadmaps.
