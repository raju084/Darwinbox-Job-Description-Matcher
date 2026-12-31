"""Generate realistic test resumes (including real PDFs and edge-case PDFs) and JDs in test_data/."""

from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas

OUT_DIR = Path(__file__).resolve().parent


def write_text_pdf(path: Path, lines: list[str]) -> None:
    c = canvas.Canvas(str(path), pagesize=LETTER)
    width, height = LETTER
    y = height - 50
    c.setFont("Helvetica", 10)
    for line in lines:
        if y < 50:
            c.showPage()
            c.setFont("Helvetica", 10)
            y = height - 50
        if line.isupper() and len(line.strip()) > 2:
            c.setFont("Helvetica-Bold", 11)
        else:
            c.setFont("Helvetica", 10)
        c.drawString(45, y, line[:105])
        y -= 15
    c.save()


def write_scanned_like_pdf(path: Path) -> None:
    """Creates a valid PDF page with vector/graphic shapes and ZERO text, simulating a scanned PDF."""
    c = canvas.Canvas(str(path), pagesize=LETTER)
    c.setStrokeColorRGB(0.2, 0.2, 0.2)
    c.rect(60, 120, 480, 600, stroke=1, fill=0)
    c.line(80, 650, 500, 650)
    c.line(80, 580, 460, 580)
    c.line(80, 520, 490, 520)
    c.save()


def main() -> None:
    aarav_lines = [
        "Aarav Mehta",
        "Senior Full-Stack Software Engineer | 5+ years of experience",
        "Email: aarav.mehta@example.com | GitHub: github.com/aaravm",
        "",
        "SUMMARY",
        "Full-stack engineer specializing in Python, FastAPI, React, TypeScript, and cloud-native SaaS.",
        "",
        "EXPERIENCE",
        "Senior Software Engineer - PeoplePulse Tech (2022 - Present)",
        "- Architected microservices in Python (FastAPI) and PostgreSQL serving 120k daily active users.",
        "- Built a React + TypeScript analytics dashboard with Vite and Redux, cutting load time by 42%.",
        "- Containerized 14 services with Docker and deployed on AWS ECS & Kubernetes via GitHub Actions CI/CD.",
        "- Implemented Redis caching, reducing p95 API latency from 480ms to 110ms.",
        "- Wrote Pytest and Jest test suites, raising code coverage from 54% to 89%.",
        "",
        "Software Engineer - FinStack Labs (2020 - 2022)",
        "- Developed REST APIs using Django and PostgreSQL for automated payroll reconciliation.",
        "- Integrated OAuth2 / JWT authentication and RBAC across customer portals.",
        "",
        "PROJECTS",
        "- Built an internal RAG assistant using Python, FastAPI, and Gemini API for policy summaries.",
        "",
        "SKILLS",
        "Python, TypeScript, JavaScript, React, FastAPI, Django, PostgreSQL, Redis, Docker,",
        "Kubernetes, AWS, CI/CD, Pytest, Jest, Git, REST APIs, Microservices, LLMs / GenAI",
        "",
        "EDUCATION",
        "B.Tech in Computer Science, NIT Surathkal (2016 - 2020)",
    ]
    write_text_pdf(OUT_DIR / "resume_aarav_fullstack.pdf", aarav_lines)

    priya_lines = [
        "Priya Nair",
        "Backend Developer | 3.5 years of experience",
        "",
        "EXPERIENCE",
        "Backend Engineer - CartFlow Commerce (2023 - Present)",
        "- Built REST APIs in Python and FastAPI backed by PostgreSQL and Redis for order tracking.",
        "- Migrated legacy Flask endpoints to FastAPI, improving throughput by 2.4x.",
        "- Automated unit and integration tests using Pytest and GitHub Actions CI/CD.",
        "",
        "Junior Developer - WebCraft Studio (2021 - 2023)",
        "- Developed internal reporting tools using Python, SQL, and Docker.",
        "- Maintained MySQL schemas and wrote ETL scripts in Pandas.",
        "",
        "SKILLS",
        "Python, FastAPI, Flask, SQL, PostgreSQL, MySQL, Redis, Docker, Pytest, CI/CD, Git, REST APIs, Pandas",
        "",
        "EDUCATION",
        "B.E. in Information Technology, Pune University (2017 - 2021)",
    ]
    write_text_pdf(OUT_DIR / "resume_priya_backend.pdf", priya_lines)

    # Edge-case PDFs
    write_scanned_like_pdf(OUT_DIR / "edge_scanned_image_only.pdf")
    (OUT_DIR / "edge_empty_0bytes.pdf").write_bytes(b"")
    (OUT_DIR / "edge_malformed_corrupted.pdf").write_bytes(
        b"%PDF-1.4\n1 0 obj\n<< /Corrupted_Stream_Without_EOF >>\n%%not-valid-xref"
    )
    (OUT_DIR / "edge_not_a_pdf_renamed.pdf").write_text(
        "This is actually plain text pretending to be a PDF.", encoding="utf-8"
    )

    # JDs
    (OUT_DIR / "jd_senior_fullstack.txt").write_text(
        """Senior Full-Stack Engineer (Python & React)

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
        encoding="utf-8",
    )

    (OUT_DIR / "jd_platform_backend.txt").write_text(
        """Platform Backend Engineer

Requirements
- 3+ years of experience in Python and FastAPI
- Production experience with PostgreSQL, Redis, and Apache Kafka
- Cloud infrastructure with AWS, Docker, Kubernetes, and Terraform
- Strong testing discipline with Pytest and CI/CD

Preferred Skills
- Go (Golang) for high-concurrency workers
- Observability with Prometheus and Grafana
""",
        encoding="utf-8",
    )
    print(f"Generated test data in {OUT_DIR}")


if __name__ == "__main__":
    main()
