-- ============================================================================
-- AI-Powered Resume Analyzer & Career Recommendation System
-- MySQL 8.0+ / 9.x Database Schema
-- ============================================================================

CREATE DATABASE IF NOT EXISTS ai_resume_analyzer
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ai_resume_analyzer;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(150) NOT NULL,
  email VARCHAR(255) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  headline VARCHAR(200) NULL,
  target_role VARCHAR(120) NULL,
  experience_level VARCHAR(60) NULL,
  location VARCHAR(120) NULL,
  bio TEXT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_users_email (email),
  INDEX idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Resumes Table
CREATE TABLE IF NOT EXISTS resumes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  original_filename VARCHAR(255) NOT NULL,
  stored_filename VARCHAR(255) NOT NULL,
  file_type VARCHAR(20) NOT NULL,
  file_size_bytes INT NOT NULL,
  file_hash VARCHAR(64) NOT NULL,
  raw_text LONGTEXT NULL,
  extraction_status VARCHAR(40) NOT NULL DEFAULT 'success',
  extraction_message TEXT NULL,
  page_count INT NOT NULL DEFAULT 1,
  word_count INT NOT NULL DEFAULT 0,
  parsed_data JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_resumes_stored_filename (stored_filename),
  INDEX idx_resumes_user_id (user_id),
  CONSTRAINT fk_resumes_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT chk_resumes_file_type CHECK (file_type IN ('pdf', 'docx')),
  CONSTRAINT chk_resumes_file_size CHECK (file_size_bytes > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Extracted Skills Table
CREATE TABLE IF NOT EXISTS extracted_skills (
  id INT AUTO_INCREMENT PRIMARY KEY,
  resume_id INT NOT NULL,
  skill_name VARCHAR(100) NOT NULL,
  category VARCHAR(60) NOT NULL,
  confidence FLOAT NOT NULL DEFAULT 1.0,
  source VARCHAR(40) NOT NULL DEFAULT 'nlp',
  UNIQUE KEY uq_resume_skill_category (resume_id, skill_name, category),
  INDEX idx_extracted_skills_resume (resume_id),
  INDEX idx_extracted_skills_category (category),
  CONSTRAINT fk_skills_resume FOREIGN KEY (resume_id)
    REFERENCES resumes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Job Descriptions Table
CREATE TABLE IF NOT EXISTS job_descriptions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  title VARCHAR(200) NOT NULL,
  company VARCHAR(150) NULL,
  raw_text LONGTEXT NOT NULL,
  parsed_data JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_jobs_user_id (user_id),
  CONSTRAINT fk_jobs_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Resume Analyses Table
CREATE TABLE IF NOT EXISTS resume_analyses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  resume_id INT NOT NULL,
  job_description_id INT NOT NULL,
  overall_score FLOAT NOT NULL,
  skills_score FLOAT NOT NULL,
  keyword_score FLOAT NOT NULL,
  semantic_score FLOAT NOT NULL,
  experience_score FLOAT NOT NULL,
  education_score FLOAT NOT NULL,
  score_explanation TEXT NOT NULL,
  matched_skills JSON NOT NULL,
  missing_skills JSON NOT NULL,
  matched_keywords JSON NOT NULL,
  missing_keywords JSON NOT NULL,
  improvement_areas JSON NOT NULL,
  ai_provider VARCHAR(40) NOT NULL DEFAULT 'local_nlp',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_analyses_user_id (user_id),
  INDEX idx_analyses_resume_id (resume_id),
  INDEX idx_analyses_job_id (job_description_id),
  CONSTRAINT fk_analyses_user FOREIGN KEY (user_id)
    REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_analyses_resume FOREIGN KEY (resume_id)
    REFERENCES resumes(id) ON DELETE CASCADE,
  CONSTRAINT fk_analyses_job FOREIGN KEY (job_description_id)
    REFERENCES job_descriptions(id) ON DELETE CASCADE,
  CONSTRAINT chk_analyses_overall_score CHECK (overall_score >= 0 AND overall_score <= 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Recommendations Table
CREATE TABLE IF NOT EXISTS recommendations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  analysis_id INT NOT NULL,
  rec_type VARCHAR(50) NOT NULL,
  category VARCHAR(80) NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT NOT NULL,
  priority VARCHAR(20) NOT NULL DEFAULT 'medium',
  metadata_json JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_recommendations_analysis (analysis_id),
  INDEX idx_recommendations_type (rec_type),
  CONSTRAINT fk_recommendations_analysis FOREIGN KEY (analysis_id)
    REFERENCES resume_analyses(id) ON DELETE CASCADE,
  CONSTRAINT chk_recommendations_priority CHECK (priority IN ('high', 'medium', 'low'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
