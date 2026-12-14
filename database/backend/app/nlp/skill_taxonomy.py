"""Curated skill taxonomy, aliases, role profiles, certifications, and learning roadmaps."""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

CATEGORY_LABELS: Dict[str, str] = {
    "programming_languages": "Programming Languages",
    "frameworks": "Frameworks & Libraries",
    "databases": "Databases",
    "developer_tools": "Developer Tools",
    "cloud_technologies": "Cloud & DevOps",
    "soft_skills": "Soft Skills",
}

# Canonical skill -> (category, [regex patterns])
# Using explicit patterns avoids false positives (e.g., "Java" vs "JavaScript", "C" vs words containing c).
SKILL_CATALOG: Dict[str, Tuple[str, List[str]]] = {
    # Programming Languages
    "Python": ("programming_languages", [r"\bpython\b", r"\bpy\b"]),
    "Java": ("programming_languages", [r"\bjava\b(?!\s*script)"]),
    "JavaScript": ("programming_languages", [r"\bjavascript\b", r"\bjs\b", r"\becmascript\b"]),
    "TypeScript": ("programming_languages", [r"\btypescript\b", r"\bts\b"]),
    "C": ("programming_languages", [r"(?<![A-Za-z0-9_+#])c(?![A-Za-z0-9_+#-])(?=\s*[,/|)]|\s+programming|\s+language)"]),
    "C++": ("programming_languages", [r"(?<![A-Za-z0-9_])c\+\+(?![A-Za-z0-9_])", r"\bcpp\b"]),
    "C#": ("programming_languages", [r"(?<![A-Za-z0-9_])c#(?![A-Za-z0-9_])", r"\bcsharp\b"]),
    "Go": ("programming_languages", [r"\bgolang\b", r"\bgo\s+language\b"]),
    "Rust": ("programming_languages", [r"\brust\b"]),
    "SQL": ("programming_languages", [r"\bsql\b", r"\bt-sql\b", r"\bpl/sql\b"]),
    "HTML": ("programming_languages", [r"\bhtml5?\b"]),
    "CSS": ("programming_languages", [r"\bcss3?\b"]),
    "Kotlin": ("programming_languages", [r"\bkotlin\b"]),
    "Swift": ("programming_languages", [r"\bswift\b"]),
    "PHP": ("programming_languages", [r"\bphp\b"]),
    "Ruby": ("programming_languages", [r"\bruby\b"]),
    "R": ("programming_languages", [r"(?<![A-Za-z0-9_])r(?![A-Za-z0-9_])(?=\s*[,/|)]|\s+programming|\s+studio)"]),
    "Scala": ("programming_languages", [r"\bscala\b"]),
    "Bash": ("programming_languages", [r"\bbash\b", r"\bshell\s+scripting\b"]),
    "PowerShell": ("programming_languages", [r"\bpowershell\b"]),

    # Frameworks & Libraries
    "React": ("frameworks", [r"\breact(?:\.js|js)?\b"]),
    "Next.js": ("frameworks", [r"\bnext(?:\.js|js)\b"]),
    "Angular": ("frameworks", [r"\bangular(?:\.js|js)?\b"]),
    "Vue.js": ("frameworks", [r"\bvue(?:\.js|js)?\b"]),
    "Node.js": ("frameworks", [r"\bnode(?:\.js|js)\b"]),
    "Express.js": ("frameworks", [r"\bexpress(?:\.js|js)?\b"]),
    "FastAPI": ("frameworks", [r"\bfastapi\b"]),
    "Django": ("frameworks", [r"\bdjango\b"]),
    "Flask": ("frameworks", [r"\bflask\b"]),
    "Spring Boot": ("frameworks", [r"\bspring\s*boot\b", r"\bspring\s+framework\b"]),
    "Hibernate": ("frameworks", [r"\bhibernate\b"]),
    "Tailwind CSS": ("frameworks", [r"\btailwind(?:\s*css)?\b"]),
    "Bootstrap": ("frameworks", [r"\bbootstrap\b"]),
    "Material UI": ("frameworks", [r"\bmaterial[\s-]*ui\b", r"\bmui\b"]),
    "Redux": ("frameworks", [r"\bredux\b"]),
    "TensorFlow": ("frameworks", [r"\btensorflow\b"]),
    "PyTorch": ("frameworks", [r"\bpytorch\b"]),
    "Scikit-learn": ("frameworks", [r"\bscikit[\s-]*learn\b", r"\bsklearn\b"]),
    "spaCy": ("frameworks", [r"\bspacy\b"]),
    "Pandas": ("frameworks", [r"\bpandas\b"]),
    "NumPy": ("frameworks", [r"\bnumpy\b"]),
    "Matplotlib": ("frameworks", [r"\bmatplotlib\b"]),
    "Seaborn": ("frameworks", [r"\bseaborn\b"]),
    "Hugging Face": ("frameworks", [r"\bhugging\s*face\b", r"\btransformers\b"]),
    "LangChain": ("frameworks", [r"\blangchain\b"]),
    "OpenCV": ("frameworks", [r"\bopencv\b"]),
    "SQLAlchemy": ("frameworks", [r"\bsqlalchemy\b"]),
    "ASP.NET": ("frameworks", [r"\basp\.net\b", r"\b\.net\s*core\b"]),
    "Ruby on Rails": ("frameworks", [r"\bruby\s+on\s+rails\b", r"\brails\b"]),

    # Databases
    "MySQL": ("databases", [r"\bmysql\b"]),
    "PostgreSQL": ("databases", [r"\bpostgresql\b", r"\bpostgres\b"]),
    "MongoDB": ("databases", [r"\bmongodb\b", r"\bmongo\b"]),
    "Redis": ("databases", [r"\bredis\b"]),
    "SQLite": ("databases", [r"\bsqlite\b"]),
    "Oracle DB": ("databases", [r"\boracle\s*(?:db|database)?\b"]),
    "SQL Server": ("databases", [r"\bsql\s+server\b", r"\bmssql\b"]),
    "Elasticsearch": ("databases", [r"\belasticsearch\b"]),
    "DynamoDB": ("databases", [r"\bdynamodb\b"]),
    "Firebase": ("databases", [r"\bfirebase\b", r"\bfirestore\b"]),
    "Snowflake": ("databases", [r"\bsnowflake\b"]),
    "Cassandra": ("databases", [r"\bcassandra\b"]),

    # Developer Tools
    "Git": ("developer_tools", [r"\bgit\b(?!hub|lab)"]),
    "GitHub": ("developer_tools", [r"\bgithub\b"]),
    "GitLab": ("developer_tools", [r"\bgitlab\b"]),
    "Docker": ("developer_tools", [r"\bdocker\b"]),
    "Kubernetes": ("developer_tools", [r"\bkubernetes\b", r"\bk8s\b"]),
    "Jenkins": ("developer_tools", [r"\bjenkins\b"]),
    "GitHub Actions": ("developer_tools", [r"\bgithub\s+actions\b"]),
    "Postman": ("developer_tools", [r"\bpostman\b"]),
    "VS Code": ("developer_tools", [r"\bvs\s*code\b", r"\bvisual\s+studio\s+code\b"]),
    "Linux": ("developer_tools", [r"\blinux\b", r"\bubuntu\b"]),
    "Jira": ("developer_tools", [r"\bjira\b"]),
    "Figma": ("developer_tools", [r"\bfigma\b"]),
    "Maven": ("developer_tools", [r"\bmaven\b"]),
    "Gradle": ("developer_tools", [r"\bgradle\b"]),
    "Vite": ("developer_tools", [r"\bvite\b"]),
    "Webpack": ("developer_tools", [r"\bwebpack\b"]),
    "pytest": ("developer_tools", [r"\bpytest\b"]),
    "JUnit": ("developer_tools", [r"\bjunit\b"]),
    "Jest": ("developer_tools", [r"\bjest\b"]),
    "Power BI": ("developer_tools", [r"\bpower\s*bi\b"]),
    "Tableau": ("developer_tools", [r"\btableau\b"]),
    "Excel": ("developer_tools", [r"\bmicrosoft\s+excel\b", r"\bexcel\b"]),
    "Jupyter": ("developer_tools", [r"\bjupyter\b"]),

    # Cloud & DevOps / Architecture
    "AWS": ("cloud_technologies", [r"\baws\b", r"\bamazon\s+web\s+services\b"]),
    "Azure": ("cloud_technologies", [r"\bazure\b", r"\bmicrosoft\s+azure\b"]),
    "Google Cloud (GCP)": ("cloud_technologies", [r"\bgcp\b", r"\bgoogle\s+cloud\b"]),
    "Terraform": ("cloud_technologies", [r"\bterraform\b"]),
    "Ansible": ("cloud_technologies", [r"\bansible\b"]),
    "CI/CD": ("cloud_technologies", [r"\bci\s*/\s*cd\b", r"\bcontinuous\s+integration\b"]),
    "REST API": ("cloud_technologies", [r"\brest(?:ful)?\s+apis?\b", r"\brest\b"]),
    "GraphQL": ("cloud_technologies", [r"\bgraphql\b"]),
    "Microservices": ("cloud_technologies", [r"\bmicroservices?\b"]),
    "Nginx": ("cloud_technologies", [r"\bnginx\b"]),
    "AWS Lambda": ("cloud_technologies", [r"\baws\s+lambda\b", r"\blambda\b"]),
    "AWS S3": ("cloud_technologies", [r"\baws\s+s3\b", r"\bs3\b"]),
    "AWS EC2": ("cloud_technologies", [r"\bec2\b"]),
    "Serverless": ("cloud_technologies", [r"\bserverless\b"]),

    # Soft Skills
    "Communication": ("soft_skills", [r"\bcommunication\b", r"\bwritten\s+and\s+verbal\b"]),
    "Leadership": ("soft_skills", [r"\bleadership\b", r"\bteam\s+lead\b"]),
    "Teamwork": ("soft_skills", [r"\bteamwork\b", r"\bteam\s+player\b", r"\bcross[\s-]*functional\b"]),
    "Collaboration": ("soft_skills", [r"\bcollaboration\b", r"\bcollaborative\b"]),
    "Problem Solving": ("soft_skills", [r"\bproblem[\s-]*solving\b", r"\btroubleshooting\b"]),
    "Critical Thinking": ("soft_skills", [r"\bcritical\s+thinking\b"]),
    "Analytical Thinking": ("soft_skills", [r"\banalytical\b", r"\bdata[\s-]*driven\b"]),
    "Time Management": ("soft_skills", [r"\btime\s+management\b", r"\bprioritization\b"]),
    "Agile": ("soft_skills", [r"\bagile\b"]),
    "Scrum": ("soft_skills", [r"\bscrum\b"]),
    "Adaptability": ("soft_skills", [r"\badaptability\b", r"\bfast\s+learner\b"]),
    "Mentoring": ("soft_skills", [r"\bmentoring\b", r"\bcoaching\b"]),
    "Presentation": ("soft_skills", [r"\bpresentation\b", r"\bpublic\s+speaking\b"]),
    "Project Management": ("soft_skills", [r"\bproject\s+management\b"]),
}

# Precompile regexes once for performance
COMPILED_SKILL_PATTERNS: Dict[str, Tuple[str, List[re.Pattern]]] = {
    skill: (cat, [re.compile(pat, re.IGNORECASE) for pat in patterns])
    for skill, (cat, patterns) in SKILL_CATALOG.items()
}


JOB_ROLE_PROFILES: List[Dict[str, object]] = [
    {
        "role": "Python Developer",
        "core_skills": ["Python", "SQL", "Git", "REST API"],
        "bonus_skills": ["FastAPI", "Django", "Flask", "PostgreSQL", "MySQL", "Docker", "pytest", "AWS"],
        "certifications": [
            "PCAP — Certified Associate in Python Programming",
            "AWS Certified Developer – Associate",
        ],
        "projects": [
            "Build a production-grade REST API service using FastAPI, SQLAlchemy, JWT auth, and automated pytest coverage.",
            "Create an asynchronous background job processor with Redis/Celery and Docker Compose.",
        ],
    },
    {
        "role": "Java Developer",
        "core_skills": ["Java", "SQL", "Spring Boot", "Git"],
        "bonus_skills": ["MySQL", "PostgreSQL", "Hibernate", "Maven", "Gradle", "Docker", "JUnit", "REST API", "Microservices"],
        "certifications": [
            "Oracle Certified Professional: Java SE Developer",
            "VMware Spring Certified Professional",
        ],
        "projects": [
            "Develop a Spring Boot microservices backend with MySQL, Spring Security (JWT), and JUnit integration tests.",
            "Implement an event-driven order management API documented with OpenAPI/Swagger and containerized with Docker.",
        ],
    },
    {
        "role": "Frontend Developer",
        "core_skills": ["JavaScript", "HTML", "CSS", "React"],
        "bonus_skills": ["TypeScript", "Tailwind CSS", "Next.js", "Redux", "Git", "Figma", "Jest", "Vite", "REST API"],
        "certifications": [
            "Meta Front-End Developer Professional Certificate",
            "W3Cx / Accessibility Fundamentals (WCAG)",
        ],
        "projects": [
            "Build an accessible, responsive SaaS analytics dashboard in React + TypeScript + Tailwind CSS with interactive charts.",
            "Optimize Core Web Vitals and add end-to-end component tests with Jest/React Testing Library.",
        ],
    },
    {
        "role": "Backend Developer",
        "core_skills": ["SQL", "REST API", "Git", "Docker"],
        "bonus_skills": ["Python", "Java", "Node.js", "FastAPI", "Spring Boot", "Express.js", "PostgreSQL", "MySQL", "Redis", "AWS", "Microservices"],
        "certifications": [
            "AWS Certified Developer – Associate",
            "PostgreSQL / MySQL Database Administration Certification",
        ],
        "projects": [
            "Design a high-throughput API gateway with rate limiting, caching (Redis), structured logging, and SQL indexing.",
            "Containerize a multi-service backend with CI/CD automated tests via GitHub Actions.",
        ],
    },
    {
        "role": "Full Stack Developer",
        "core_skills": ["JavaScript", "React", "SQL", "REST API", "Git"],
        "bonus_skills": ["TypeScript", "Python", "Node.js", "FastAPI", "Express.js", "Tailwind CSS", "MySQL", "PostgreSQL", "MongoDB", "Docker", "AWS"],
        "certifications": [
            "Meta Full-Stack Software Engineer Certificate",
            "AWS Certified Cloud Practitioner / Developer",
        ],
        "projects": [
            "Ship an end-to-end SaaS application (React + FastAPI/Node + MySQL) with authentication, file uploads, and analytics.",
            "Deploy a containerized full-stack app with CI/CD pipelines and automated integration tests.",
        ],
    },
    {
        "role": "Data Analyst",
        "core_skills": ["SQL", "Python", "Excel"],
        "bonus_skills": ["Pandas", "NumPy", "Power BI", "Tableau", "Matplotlib", "Seaborn", "MySQL", "PostgreSQL", "Communication", "Analytical Thinking"],
        "certifications": [
            "Google Data Analytics Professional Certificate",
            "Microsoft Certified: Power BI Data Analyst Associate",
        ],
        "projects": [
            "Perform an end-to-end cohort & churn analysis using SQL + Python (Pandas) and publish an interactive Power BI/Tableau dashboard.",
            "Build an automated ETL cleaning pipeline with data quality assertions and executive summary metrics.",
        ],
    },
    {
        "role": "Machine Learning Engineer",
        "core_skills": ["Python", "Scikit-learn", "Pandas", "NumPy"],
        "bonus_skills": ["PyTorch", "TensorFlow", "spaCy", "Hugging Face", "SQL", "Docker", "FastAPI", "AWS", "Git"],
        "certifications": [
            "DeepLearning.AI Machine Learning Specialization",
            "AWS Certified Machine Learning – Specialty",
        ],
        "projects": [
            "Train, evaluate, and deploy an NLP or tabular ML model behind a FastAPI inference endpoint with drift/latency metrics.",
            "Build a semantic search / RAG pipeline using Sentence Transformers and vector similarity benchmarking.",
        ],
    },
    {
        "role": "Cloud & DevOps Engineer",
        "core_skills": ["Linux", "Docker", "Git", "CI/CD"],
        "bonus_skills": ["AWS", "Azure", "Google Cloud (GCP)", "Kubernetes", "Terraform", "Ansible", "Python", "Bash", "GitHub Actions", "Nginx"],
        "certifications": [
            "AWS Certified Solutions Architect – Associate",
            "Certified Kubernetes Administrator (CKA)",
        ],
        "projects": [
            "Provision multi-environment cloud infrastructure using Terraform with automated GitHub Actions deployment.",
            "Deploy a monitored Kubernetes workload with health probes, autoscaling, and centralized logs.",
        ],
    },
]

CERTIFICATION_SUGGESTIONS_BY_SKILL: Dict[str, str] = {
    "AWS": "AWS Certified Cloud Practitioner or AWS Certified Developer – Associate",
    "Azure": "Microsoft Certified: Azure Fundamentals (AZ-900) or Azure Developer (AZ-204)",
    "Google Cloud (GCP)": "Google Cloud Digital Leader or Associate Cloud Engineer",
    "Docker": "Docker Certified Associate (DCA)",
    "Kubernetes": "Certified Kubernetes Application Developer (CKAD)",
    "Python": "PCAP – Certified Associate in Python Programming",
    "Java": "Oracle Certified Professional: Java SE Developer",
    "SQL": "Oracle Database SQL Certified Associate or MySQL Implementation Associate",
    "MySQL": "Oracle MySQL 8.0 Database Developer / Administrator",
    "Power BI": "Microsoft Certified: Power BI Data Analyst Associate (PL-300)",
    "Scikit-learn": "DeepLearning.AI Machine Learning Specialization",
    "PyTorch": "DeepLearning.AI Deep Learning Specialization",
    "React": "Meta Front-End Developer Professional Certificate",
    "Terraform": "HashiCorp Certified: Terraform Associate",
}

WEAK_ACTION_VERBS: Dict[str, List[str]] = {
    "worked on": ["Engineered", "Developed", "Implemented", "Built"],
    "helped with": ["Collaborated on", "Contributed to", "Accelerated", "Supported"],
    "responsible for": ["Led", "Owned", "Managed", "Architected", "Directed"],
    "did": ["Executed", "Delivered", "Performed", "Completed"],
    "made": ["Designed", "Created", "Built", "Constructed"],
    "used": ["Leveraged", "Applied", "Utilized", "Integrated"],
    "assisted": ["Partnered with", "Facilitated", "Coordinated", "Enabled"],
    "handled": ["Orchestrated", "Administered", "Resolved", "Streamlined"],
}


def extract_skills_from_text(text: str) -> Dict[str, List[str]]:
    """Extract categorized skills from free-form text using regex matching."""
    categorized: Dict[str, List[str]] = {cat: [] for cat in CATEGORY_LABELS}
    if not text or not text.strip():
        return categorized

    for skill_name, (category, patterns) in COMPILED_SKILL_PATTERNS.items():
        if any(pattern.search(text) for pattern in patterns):
            categorized[category].append(skill_name)

    for cat in categorized:
        categorized[cat] = sorted(set(categorized[cat]))

    return categorized


def flatten_skills(categorized: Dict[str, List[str]]) -> List[str]:
    """Flatten categorized skills dict into a sorted unique list."""
    seen = set()
    result: List[str] = []
    for cat in CATEGORY_LABELS:
        for s in categorized.get(cat, []):
            if s not in seen:
                seen.add(s)
                result.append(s)
    return result
