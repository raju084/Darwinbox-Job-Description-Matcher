"""Built-in realistic test cases (Normal Match, Partial Match with Gaps, Low/Mismatch) for instant evaluation."""

from typing import Dict, List

SAMPLE_CASES: List[Dict[str, str]] = [
    {
        "id": "strong-fullstack",
        "title": "Strong Match — Senior Full-Stack (Python + React)",
        "description": "Candidate matches almost all required skills with quantified project claims.",
        "candidate_label": "Aarav_Mehta_Senior_FullStack.pdf",
        "jd_text": """Senior Full-Stack Engineer (Python & React)

About the Role
We are looking for a Senior Full-Stack Engineer with 4+ years of experience to build high-throughput HR & workflow automation products.

Required Qualifications
- 4+ years of production experience with Python (FastAPI or Django) and TypeScript / React
- Strong database design skills with PostgreSQL and Redis
- Experience designing REST APIs and Microservices
- Hands-on experience with Docker, Kubernetes, and AWS
- Automated testing with Pytest and Jest, plus CI/CD pipelines (GitHub Actions)

Nice to Have
- Experience with GraphQL or Apache Kafka
- Familiarity with LLMs / GenAI integrations (RAG, Gemini, OpenAI)
- Observability tools like Datadog or OpenTelemetry
""",
        "resume_text": """Aarav Mehta
Senior Full-Stack Software Engineer | 5+ years of experience

SUMMARY
Full-stack engineer specializing in Python, FastAPI, React, TypeScript, and cloud-native SaaS platforms.

EXPERIENCE
Senior Software Engineer — PeoplePulse Tech (2022 - Present)
- Architected microservices in Python (FastAPI) and PostgreSQL serving 120k daily active users at 99.95% uptime.
- Built a React + TypeScript analytics dashboard with Vite and Redux, reducing page load latency by 42%.
- Containerized 14 services with Docker and deployed on AWS ECS & Kubernetes with GitHub Actions CI/CD.
- Implemented Redis caching and async task queues, cutting p95 API latency from 480ms to 110ms.
- Wrote comprehensive Pytest and Jest test suites, raising code coverage from 54% to 89%.

Software Engineer — FinStack Labs (2020 - 2022)
- Developed REST APIs using Django and PostgreSQL for automated payroll reconciliation.
- Integrated OAuth2 / JWT authentication and RBAC across customer-facing portals.

PROJECTS
- Built an internal RAG assistant using Python, FastAPI, and Gemini API to summarize policy documents.

SKILLS
Python, TypeScript, JavaScript, React, FastAPI, Django, PostgreSQL, Redis, Docker, Kubernetes, AWS, CI/CD, Pytest, Jest, Git, REST APIs, Microservices, LLMs / GenAI

EDUCATION
B.Tech in Computer Science, NIT Surathkal (2016 - 2020)
""",
    },
    {
        "id": "partial-backend-gaps",
        "title": "Partial Match — Backend Engineer (Missing Cloud/K8s)",
        "description": "Strong Python/SQL fundamentals but missing Kubernetes, Terraform, and Kafka.",
        "candidate_label": "Priya_Nair_Backend_Resume.pdf",
        "jd_text": """Platform Backend Engineer

Requirements
- 3+ years of experience in Python and FastAPI
- Production experience with PostgreSQL, Redis, and Apache Kafka
- Cloud infrastructure with AWS, Docker, Kubernetes, and Terraform
- Strong testing discipline with Pytest and CI/CD

Preferred Skills
- Go (Golang) for high-concurrency workers
- Observability with Prometheus and Grafana
""",
        "resume_text": """Priya Nair
Backend Developer | 3.5 years of experience

EXPERIENCE
Backend Engineer — CartFlow Commerce (2023 - Present)
- Built REST APIs in Python and FastAPI backed by PostgreSQL and Redis for order tracking.
- Migrated legacy Flask endpoints to FastAPI, improving request throughput by 2.4x.
- Automated unit and integration tests using Pytest and GitHub Actions CI/CD.

Junior Developer — WebCraft Studio (2021 - 2023)
- Developed internal reporting tools using Python, SQL, and Docker.
- Maintained MySQL schemas and wrote ETL scripts in Pandas.

SKILLS
Python, FastAPI, Flask, SQL, PostgreSQL, MySQL, Redis, Docker, Pytest, CI/CD, Git, REST APIs, Pandas

EDUCATION
B.E. in Information Technology, Pune University (2017 - 2021)
""",
    },
    {
        "id": "mismatch-frontend-to-ml",
        "title": "Low Match — Frontend Dev vs. ML Infrastructure Role",
        "description": "Demonstrates honest low scoring and clear gap reporting when roles don't align.",
        "candidate_label": "Rohan_Kapoor_Frontend.txt",
        "jd_text": """Machine Learning Infrastructure Engineer

Required Qualifications
- 4+ years building ML pipelines in Python, PyTorch / Deep Learning, and Apache Spark
- Experience with Kubernetes, Terraform, AWS, and Airflow
- Production experience with LLMs / GenAI and NLP systems
- Strong SQL and Snowflake data warehousing skills
""",
        "resume_text": """Rohan Kapoor
Frontend UI Developer | 3 years of experience

EXPERIENCE
UI Engineer — PixelMint Agency (2022 - Present)
- Built responsive marketing and e-commerce websites using React, Next.js, TypeScript, and Tailwind CSS.
- Improved Lighthouse performance scores from 62 to 96 across 8 client storefronts.
- Implemented unit tests with Jest and end-to-end flows with Playwright.

SKILLS
JavaScript, TypeScript, React, Next.js, HTML5, CSS3, Tailwind CSS, Redux, Jest, Playwright, Git
""",
    },
]
