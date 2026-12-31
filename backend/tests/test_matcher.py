"""Unit and integration tests for PDF ingestion, matching, edge cases, and FastAPI endpoints."""

from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[2]
TEST_DATA = ROOT / "test_data"


def test_health_and_samples():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    samples = client.get("/api/samples")
    assert samples.status_code == 200
    assert len(samples.json()["samples"]) == 3


def test_normal_pdf_strong_match():
    jd_text = (TEST_DATA / "jd_senior_fullstack.txt").read_text(encoding="utf-8")
    pdf_bytes = (TEST_DATA / "resume_aarav_fullstack.pdf").read_bytes()

    resp = client.post(
        "/api/match",
        data={"jd_text": jd_text},
        files={"resume_file": ("resume_aarav_fullstack.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["match_score"] >= 75
    assert body["analysis_mode"] == "local_nlp"
    assert len(body["screening_questions"]) == 3
    assert len(body["five_line_summary"]) == 5
    matched_names = {s["name"] for s in body["matched_skills"]}
    assert {"Python", "React", "FastAPI", "PostgreSQL", "Docker"}.issubset(matched_names)


def test_normal_pdf_partial_match_with_gaps():
    jd_text = (TEST_DATA / "jd_platform_backend.txt").read_text(encoding="utf-8")
    pdf_bytes = (TEST_DATA / "resume_priya_backend.pdf").read_bytes()

    resp = client.post(
        "/api/match",
        data={"jd_text": jd_text},
        files={"resume_file": ("resume_priya_backend.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert 40 <= body["match_score"] <= 85
    missing_names = {s["name"] for s in body["missing_skills"]}
    assert {"Kubernetes", "Terraform", "Apache Kafka"}.issubset(missing_names)
    assert len(body["screening_questions"]) == 3
    assert any("Kubernetes" in q["question"] or "Apache Kafka" in q["question"] or "Terraform" in q["question"] for q in body["screening_questions"])


def test_edge_scanned_image_only_pdf():
    jd_text = (TEST_DATA / "jd_senior_fullstack.txt").read_text(encoding="utf-8")
    pdf_bytes = (TEST_DATA / "edge_scanned_image_only.pdf").read_bytes()

    resp = client.post(
        "/api/match",
        data={"jd_text": jd_text},
        files={"resume_file": ("edge_scanned_image_only.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 422
    assert "scanned or image-only PDF" in resp.json()["detail"]


def test_edge_empty_0bytes_pdf():
    jd_text = (TEST_DATA / "jd_senior_fullstack.txt").read_text(encoding="utf-8")
    pdf_bytes = (TEST_DATA / "edge_empty_0bytes.pdf").read_bytes()

    resp = client.post(
        "/api/match",
        data={"jd_text": jd_text},
        files={"resume_file": ("edge_empty_0bytes.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 422
    assert "empty" in resp.json()["detail"].lower()


def test_edge_malformed_corrupted_pdf():
    jd_text = (TEST_DATA / "jd_senior_fullstack.txt").read_text(encoding="utf-8")
    pdf_bytes = (TEST_DATA / "edge_malformed_corrupted.pdf").read_bytes()

    resp = client.post(
        "/api/match",
        data={"jd_text": jd_text},
        files={"resume_file": ("edge_malformed_corrupted.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 422
    assert "pdf" in resp.json()["detail"].lower()


def test_edge_non_pdf_renamed_as_pdf():
    jd_text = (TEST_DATA / "jd_senior_fullstack.txt").read_text(encoding="utf-8")
    pdf_bytes = (TEST_DATA / "edge_not_a_pdf_renamed.pdf").read_bytes()

    resp = client.post(
        "/api/match",
        data={"jd_text": jd_text},
        files={"resume_file": ("edge_not_a_pdf_renamed.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 422
    assert "%PDF" in resp.json()["detail"]


def test_edge_empty_jd():
    resp = client.post(
        "/api/match",
        data={"jd_text": "   ", "resume_text": "Python developer with 4 years experience"},
    )
    assert resp.status_code == 400
    assert "empty" in resp.json()["detail"].lower()
