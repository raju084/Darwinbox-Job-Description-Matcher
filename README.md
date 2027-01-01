# Resume vs. Job Description Matcher

> **Live Demo App:** https://darwinbox-jd-matcher.vercel.app  
> **Video Demo:** *(Add your 2-minute Loom/Drive recording link here if required, or test directly on the Live Demo App above using the files in [`test_data/`](test_data/))*

An end-to-end **Python (FastAPI) + React (Vite)** web application that helps recruiters compare candidate resumes (PDF or text) against Job Descriptions — delivering an honest, transparent match score, exact skill gaps, 3 tailored screening questions, and a copy/downloadable 5-line recruiter summary.

**Runs 100% out of the box with zero API keys required** (deterministic NLP + curated skill taxonomy + rule-based question/summary engine), with optional free-tier **Gemini 2.0 Flash** enhancement when an API key is provided.

### Repository Contents
- [`frontend/`](frontend/) — React + Vite web UI
- [`backend/`](backend/) — FastAPI API, PDF parser, skill taxonomy, matching engine, and `pytest` suite
- [`test_data/`](test_data/) — Self-created test resumes (valid PDFs, scanned/image-only PDF, 0-byte PDF, malformed PDF) & JDs
- [`ROUGH_WORK.md`](ROUGH_WORK.md) — Problem breakdown, scoring design notes, and edge-case verification log

---

## 1. Problem Breakdown

Recruiters screening resumes manually face three core bottlenecks:
1. **Messy real-world files**: Resumes arrive as multi-page PDFs, text files, image-only scanned PDFs, renamed `.txt` files, or corrupted exports.
2. **Opaque "black-box" AI scores**: Generic LLM scores fluctuate across runs and hide *why* a candidate scored 72%.
3. **Actionability**: A score alone doesn't run the screening call — recruiters need exact **Matched vs. Missing skills**, **targeted screening questions** probing gaps or claims, and a **crisp 5-line summary** to paste into Slack/ATS.

### Architecture
- **Backend (`backend/app/`)**:
  - `pdf_parser.py`: Dual-engine PDF extraction (`pypdf` primary + `pdfplumber` fallback) with magic-header validation, encryption detection, 0-byte checks, scanned/image-only PDF detection, and low-text-density warnings.
  - `skills_db.py`: Curated 60+ skill taxonomy with boundary-aware regex aliases (`k8s` → `Kubernetes`, `ts` → `TypeScript`, `postgres` → `PostgreSQL`, etc.) and resume evidence snippet extraction.
  - `matcher.py`: Splits JD into **Required** vs. **Preferred/Nice-to-Have** sections, computes a transparent weighted score, extracts quantified project claims, generates **3 targeted screening questions**, and formats a **5-line recruiter summary**.
  - `main.py`: FastAPI REST API (`/api/health`, `/api/samples`, `/api/match`).
- **Frontend (`frontend/src/`)**:
  - React + Vite UI with drag-and-drop PDF/TXT upload, paste-text toggle, one-click sample presets, interactive skill evidence inspection, scoring transparency bars, and 1-click Copy / `.txt` Download for the 5-line summary.

---

## 2. Scoring Transparency

Every match score (0–100%) is computed deterministically from four weighted components (weights adapt automatically if the JD has no Preferred section):

| Component | Weight (with Preferred) | Weight (Required only) | How it's calculated |
|---|---|---|---|
| **Required Skills** | 55% | 70% | `%` of JD Required taxonomy skills found in resume |
| **Preferred Skills** | 15% | — | `%` of JD Nice-to-Have skills found in resume |
| **Experience Alignment** | 15% | 15% | Candidate years (explicit or date-range span) vs. JD required years |
| **Domain Keyword Overlap** | 15% | 15% | Non-stopword JD domain term recall in resume |

---

## 3. Setup & Run Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+ & npm

### 1. Start the Python Backend (Port 8000)
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Start the React Frontend (Port 5173)
```powershell
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173** in your browser.

---

## 4. Test Data & Edge Cases Tested

All test files are in `test_data/` (generated reproducibly via `test_data/generate_test_data.py`):

| File | Scenario | Expected Behavior |
|---|---|---|
| `resume_aarav_fullstack.pdf` | Normal text PDF (Strong Match) | Extracts all sections, high score, 3 targeted questions, 5-line summary |
| `resume_priya_backend.pdf` | Normal text PDF (Partial Match) | Flags missing `Kubernetes`, `Terraform`, `Apache Kafka` and targets questions at them |
| `edge_scanned_image_only.pdf` | Valid PDF with vector shapes & 0 text | Returns HTTP 422 with clear scanned/image-only PDF guidance (no crash) |
| `edge_empty_0bytes.pdf` | 0-byte empty file | Returns HTTP 422 stating file is empty |
| `edge_malformed_corrupted.pdf` | Truncated/corrupted PDF bytes | Returns HTTP 422 with malformed PDF error |
| `edge_not_a_pdf_renamed.pdf` | Plain text renamed to `.pdf` | Catches missing `%PDF-` magic header cleanly |

Run the automated backend test suite:
```powershell
backend\.venv\Scripts\pytest backend\tests -v
```

---

## 5. What I'd Build Next
1. **OCR fallback (`pytesseract` / `pdf2image`)** for scanned image-only PDFs so recruiters don't have to convert them manually.
2. **Batch candidate ranking** — upload 10–20 resumes against one JD and export a ranked CSV shortlist.
3. **Custom skill-weight calibration** — let recruiters star/unstar "must-have" skills in the UI and recalculate the score live.
4. **ATS & Calendar integration** — push the 5-line summary and 3 screening questions directly to Greenhouse/Lever/Darwinbox interview kits.
