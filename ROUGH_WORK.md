# Rough Work & Engineering Notes

## 1. Initial Problem Decomposition
- **Core user**: Recruiter doing pre-screening calls.
- **Key pain points**:
  1. PDFs in the wild are messy (scanned images with 0 text, renamed `.txt` files, corrupted headers, encrypted files).
  2. Pure LLM scores are non-deterministic and hard to justify to hiring managers.
  3. Recruiters need actionable outputs: exact skill gaps, 3 call-ready questions, and a 5-line summary to paste into Slack/ATS.

## 2. Design Decisions & Trade-offs
- **Dual PDF parser (`pypdf` + `pdfplumber`)**:
  - `pypdf` is fast for standard text PDFs; `pdfplumber` acts as a fallback when `pypdf` extracts < 40 characters.
  - Added `%PDF-` magic-header check before parsing so renamed `.txt` files fail fast with a clear message.
  - Added low-text-density warning (`< 120 chars/page`) to flag partially scanned PDFs.
- **Deterministic Scoring vs. LLM-only**:
  - Scoring is 100% deterministic (`Required Skills` + `Preferred Skills` + `Experience Alignment` + `Domain Keyword Overlap`) so identical inputs always yield identical, auditable scores.
  - Optional Gemini 2.0 Flash key (`X-Gemini-Api-Key`) only refines the **3 screening questions** and **5-line summary**—and falls back automatically to local NLP if the key fails or is omitted.
- **Single-origin Deployment on Vercel**:
  - `api/index.py` exposes the FastAPI app as a Vercel Python Serverless Function.
  - `backend/app/main.py` mounts `frontend/dist` at `/` when built, so both UI and `/api/*` run seamlessly under `https://darwinbox-jd-matcher.vercel.app`.

## 3. Edge-Case Verification Log
| Test Case | Input | Observed Result |
|---|---|---|
| Normal strong match PDF | `resume_aarav_fullstack.pdf` vs `jd_senior_fullstack.txt` | HTTP 200, score >= 75%, 3 questions, 5-line summary |
| Partial match with gaps | `resume_priya_backend.pdf` vs `jd_platform_backend.txt` | HTTP 200, flags missing `Kubernetes`, `Terraform`, `Apache Kafka` |
| Scanned / image-only PDF | `edge_scanned_image_only.pdf` | HTTP 422 with clear scanned-PDF guidance |
| Empty 0-byte PDF | `edge_empty_0bytes.pdf` | HTTP 422 stating file is empty |
| Corrupted PDF | `edge_malformed_corrupted.pdf` | HTTP 422 without server crash |
| Renamed text file | `edge_not_a_pdf_renamed.pdf` | HTTP 422 catching missing `%PDF-` header |
| Empty JD | Whitespace-only JD | HTTP 400 validation error |
