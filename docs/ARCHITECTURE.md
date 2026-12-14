# System Architecture — SkillLens AI

## High-Level Architecture

```
+-------------------------------------------------------------------+
|                     React 18 + Vite + Tailwind CSS                |
|  Landing | Auth | Dashboard (Recharts) | Resumes | Analyzer | Hist |
+----------------------------------+--------------------------------+
                                   | Axios + JWT Bearer Token
                                   v
+-------------------------------------------------------------------+
|                     FastAPI REST API (Python 3.14)                |
|  Routes -> Services -> Security (bcrypt/JWT) & File Validation    |
+----------------------------------+--------------------------------+
                                   |
          +------------------------+------------------------+
          v                                                 v
+-------------------------------+         +-------------------------+
|       AI / NLP Pipeline       |         |   SQLAlchemy 2.x ORM    |
| - PyMuPDF & python-docx       |         | - MySQL (PyMySQL)       |
| - Scanned PDF OCR detection   |         | - 6 relational tables   |
| - spaCy NER & section parser  |         | - Cascade deletes & FKs |
| - Skill taxonomy (6 buckets)  |         +-------------------------+
| - Sentence Transformers /     |
|   Scikit-learn TF-IDF cosine  |
| - Optional Claude API client  |
+-------------------------------+
```

## Explainable Compatibility Score Formula

Every analysis calculates a transparent, weighted estimate (0–100%):

| Component | Weight | Method |
|---|---|---|
| Skills Match | 35% | Weighted overlap against JD required skills (1.0) and preferred skills (0.5) |
| Semantic Similarity | 25% | Cosine similarity via `SentenceTransformer('all-MiniLM-L6-v2')` with `TfidfVectorizer` fallback |
| Keyword Coverage | 20% | Domain keyword and bigram coverage from the job posting |
| Experience Relevance | 12% | Extracted years, work history, internships, and projects vs. JD minimum years |
| Education Relevance | 8% | Degree/field alignment against JD qualifications |

> **Ethical & Transparency Guardrails:** The score is explicitly presented as an **estimated compatibility score**—never as an official ATS verdict—and the resume parser & AI recommender strictly avoid fabricating missing credentials, jobs, or metrics.
