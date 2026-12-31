"""Curated skill taxonomy, aliases, and domain categories for deterministic matching."""

from __future__ import annotations

import re
from typing import Dict, List, Set, Tuple

# Canonical skill -> list of regex/alias patterns (case-insensitive)
SKILL_TAXONOMY: Dict[str, Dict[str, object]] = {
    # Languages
    "Python": {"category": "Languages", "aliases": ["python", "python3", "py"]},
    "JavaScript": {"category": "Languages", "aliases": ["javascript", "js", "ecmascript", "es6"]},
    "TypeScript": {"category": "Languages", "aliases": ["typescript", "ts"]},
    "Java": {"category": "Languages", "aliases": ["java", "jdk", "j2ee"]},
    "Go": {"category": "Languages", "aliases": ["golang", r"\bgo\b"]},
    "C++": {"category": "Languages", "aliases": [r"c\+\+", "cpp"]},
    "C#": {"category": "Languages", "aliases": [r"c#", "csharp", r"\.net"]},
    "SQL": {"category": "Languages", "aliases": ["sql", "t-sql", "pl/sql"]},
    "Ruby": {"category": "Languages", "aliases": ["ruby", "ruby on rails", "rails"]},
    "Rust": {"category": "Languages", "aliases": ["rust", "rustlang"]},
    "Scala": {"category": "Languages", "aliases": ["scala"]},
    "PHP": {"category": "Languages", "aliases": ["php", "laravel"]},
    "Bash/Shell": {"category": "Languages", "aliases": ["bash", "shell scripting", "powershell", "zsh"]},

    # Frontend
    "React": {"category": "Frontend", "aliases": ["react", "reactjs", "react.js"]},
    "Next.js": {"category": "Frontend", "aliases": ["next.js", "nextjs"]},
    "Vue.js": {"category": "Frontend", "aliases": ["vue", "vuejs", "vue.js"]},
    "Angular": {"category": "Frontend", "aliases": ["angular", "angularjs"]},
    "HTML5": {"category": "Frontend", "aliases": ["html", "html5"]},
    "CSS3": {"category": "Frontend", "aliases": ["css", "css3", "scss", "sass"]},
    "Tailwind CSS": {"category": "Frontend", "aliases": ["tailwind", "tailwindcss", "tailwind css"]},
    "Redux": {"category": "Frontend", "aliases": ["redux", "rtk", "redux toolkit"]},
    "Vite": {"category": "Frontend", "aliases": ["vite"]},
    "Webpack": {"category": "Frontend", "aliases": ["webpack"]},

    # Backend & APIs
    "FastAPI": {"category": "Backend", "aliases": ["fastapi"]},
    "Django": {"category": "Backend", "aliases": ["django", "drf", "django rest framework"]},
    "Flask": {"category": "Backend", "aliases": ["flask"]},
    "Node.js": {"category": "Backend", "aliases": ["node.js", "nodejs", "node"]},
    "Express.js": {"category": "Backend", "aliases": ["express", "express.js", "expressjs"]},
    "Spring Boot": {"category": "Backend", "aliases": ["spring boot", "springboot", "spring"]},
    "REST APIs": {"category": "Backend", "aliases": ["rest", "restful", "rest api", "rest apis"]},
    "GraphQL": {"category": "Backend", "aliases": ["graphql", "apollo"]},
    "gRPC": {"category": "Backend", "aliases": ["grpc", "protobuf"]},
    "Microservices": {"category": "Backend", "aliases": ["microservices", "microservice architecture"]},

    # Data & Databases
    "PostgreSQL": {"category": "Databases", "aliases": ["postgresql", "postgres", "psql"]},
    "MySQL": {"category": "Databases", "aliases": ["mysql", "mariadb"]},
    "MongoDB": {"category": "Databases", "aliases": ["mongodb", "mongo"]},
    "Redis": {"category": "Databases", "aliases": ["redis"]},
    "Elasticsearch": {"category": "Databases", "aliases": ["elasticsearch", "elastic search", "elk"]},
    "Snowflake": {"category": "Databases", "aliases": ["snowflake"]},
    "Apache Kafka": {"category": "Data & Messaging", "aliases": ["kafka", "apache kafka"]},
    "RabbitMQ": {"category": "Data & Messaging", "aliases": ["rabbitmq"]},
    "Apache Spark": {"category": "Data & Messaging", "aliases": ["spark", "pyspark", "apache spark"]},
    "Airflow": {"category": "Data & Messaging", "aliases": ["airflow", "apache airflow"]},
    "dbt": {"category": "Data & Messaging", "aliases": ["dbt"]},

    # Cloud & DevOps
    "AWS": {"category": "Cloud & DevOps", "aliases": ["aws", "amazon web services", "ec2", "s3", "lambda", "rds", "ecs", "eks"]},
    "GCP": {"category": "Cloud & DevOps", "aliases": ["gcp", "google cloud", "google cloud platform", "bigquery", "cloud run"]},
    "Azure": {"category": "Cloud & DevOps", "aliases": ["azure", "microsoft azure"]},
    "Docker": {"category": "Cloud & DevOps", "aliases": ["docker", "containerization", "containers"]},
    "Kubernetes": {"category": "Cloud & DevOps", "aliases": ["kubernetes", "k8s", "helm"]},
    "Terraform": {"category": "Cloud & DevOps", "aliases": ["terraform", "iac", "infrastructure as code"]},
    "CI/CD": {"category": "Cloud & DevOps", "aliases": ["ci/cd", "cicd", "github actions", "jenkins", "gitlab ci", "circleci"]},
    "Linux": {"category": "Cloud & DevOps", "aliases": ["linux", "ubuntu", "debian"]},
    "Nginx": {"category": "Cloud & DevOps", "aliases": ["nginx"]},

    # AI / ML / Data Science
    "Machine Learning": {"category": "AI / ML", "aliases": ["machine learning", "ml", "scikit-learn", "sklearn"]},
    "Deep Learning": {"category": "AI / ML", "aliases": ["deep learning", "pytorch", "tensorflow", "keras"]},
    "NLP": {"category": "AI / ML", "aliases": ["nlp", "natural language processing", "spacy", "nltk", "transformers", "hugging face"]},
    "LLMs / GenAI": {"category": "AI / ML", "aliases": ["llm", "llms", "large language models", "genai", "generative ai", "rag", "langchain", "openai", "gemini"]},
    "Pandas": {"category": "AI / ML", "aliases": ["pandas"]},
    "NumPy": {"category": "AI / ML", "aliases": ["numpy"]},

    # Testing, Observability & Practices
    "Pytest": {"category": "Testing & Quality", "aliases": ["pytest", "unittest"]},
    "Jest": {"category": "Testing & Quality", "aliases": ["jest", "vitest", "react testing library"]},
    "Playwright / Cypress": {"category": "Testing & Quality", "aliases": ["playwright", "cypress", "selenium"]},
    "Git": {"category": "Practices", "aliases": ["git", "github", "gitlab", "bitbucket"]},
    "Agile / Scrum": {"category": "Practices", "aliases": ["agile", "scrum", "kanban", "jira"]},
    "System Design": {"category": "Practices", "aliases": ["system design", "distributed systems", "scalability", "high availability"]},
    "Observability": {"category": "Cloud & DevOps", "aliases": ["prometheus", "grafana", "datadog", "opentelemetry", "sentry"]},
    "Security / Auth": {"category": "Backend", "aliases": ["oauth", "oauth2", "jwt", "sso", "rbac", "saml"]},
}

# Precompile regex patterns for fast, accurate boundary-aware matching
_COMPILED_PATTERNS: Dict[str, List[re.Pattern[str]]] = {}


def _build_pattern(alias: str) -> re.Pattern[str]:
    # If alias already contains regex word-boundary or escaped chars, use as-is
    if alias.startswith(r"\b") or "\\" in alias:
        return re.compile(alias, re.IGNORECASE)
    escaped = re.escape(alias)
    # Use custom boundaries so C++, C#, .NET, Node.js match cleanly
    return re.compile(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])", re.IGNORECASE)


for skill_name, meta in SKILL_TAXONOMY.items():
    aliases: List[str] = meta["aliases"]  # type: ignore[assignment]
    _COMPILED_PATTERNS[skill_name] = [_build_pattern(a) for a in aliases]


def extract_skills_with_evidence(text: str) -> Dict[str, List[str]]:
    """Return {canonical_skill: [evidence_snippets]} found in text."""
    if not text or not text.strip():
        return {}

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    found: Dict[str, List[str]] = {}

    for skill_name, patterns in _COMPILED_PATTERNS.items():
        snippets: List[str] = []
        matched = False
        for pat in patterns:
            if pat.search(text):
                matched = True
                for ln in lines:
                    if pat.search(ln) and ln not in snippets:
                        snippets.append(ln[:160])
                        if len(snippets) >= 2:
                            break
            if len(snippets) >= 2:
                break
        if matched:
            found[skill_name] = snippets

    return found


def get_skill_category(skill_name: str) -> str:
    meta = SKILL_TAXONOMY.get(skill_name)
    if meta:
        return str(meta["category"])
    return "Other"


def extract_all_skill_names(text: str) -> Set[str]:
    return set(extract_skills_with_evidence(text).keys())
