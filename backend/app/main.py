"""FastAPI application for Resume vs. Job Description Matcher."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.matcher import analyze_match
from app.pdf_parser import ParsedDocument, parse_text_resume, parse_uploaded_file
from app.samples import SAMPLE_CASES

app = FastAPI(
    title="Resume vs. JD Matcher API",
    version="1.0.0",
    description="Deterministic + optional LLM-enhanced resume-to-JD matching with PDF edge-case resilience.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict:
    return {"status": "ok", "mode": "no-key-ready"}


@app.get("/api/samples")
def list_samples() -> dict:
    return {"samples": SAMPLE_CASES}


@app.post("/api/match")
async def match_resume_and_jd(
    jd_text: str = Form(..., description="Pasted Job Description text"),
    resume_text: Optional[str] = Form(None, description="Pasted Resume text (optional if file uploaded)"),
    candidate_label: Optional[str] = Form(None, description="Optional label for candidate/file"),
    resume_file: Optional[UploadFile] = File(None, description="Uploaded PDF or TXT/MD resume"),
    x_gemini_api_key: Optional[str] = Header(None, alias="X-Gemini-Api-Key"),
) -> dict:
    cleaned_jd = (jd_text or "").strip()
    if not cleaned_jd:
        raise HTTPException(
            status_code=400,
            detail="Job Description is empty. Please paste a Job Description to compare against.",
        )
    if len(cleaned_jd.split()) < 8:
        raise HTTPException(
            status_code=400,
            detail="Job Description is too short (under 8 words). Please paste a full Job Description.",
        )

    parsed_doc: Optional[ParsedDocument] = None
    label = (candidate_label or "").strip()

    if resume_file is not None and resume_file.filename:
        raw_bytes = await resume_file.read()
        # Cap at 10 MB to prevent memory abuse
        if len(raw_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Uploaded file exceeds 10 MB limit. Please upload a smaller PDF or text file.",
            )
        parsed_doc = parse_uploaded_file(resume_file.filename, raw_bytes)
        if not label:
            label = resume_file.filename
    elif resume_text is not None and resume_text.strip():
        parsed_doc = parse_text_resume(resume_text)
        if not label:
            label = "Pasted Resume"
    else:
        raise HTTPException(
            status_code=400,
            detail="No resume provided. Please upload a PDF/TXT resume or paste resume text.",
        )

    if parsed_doc.error:
        raise HTTPException(status_code=422, detail=parsed_doc.error)

    result = await analyze_match(
        resume_doc=parsed_doc,
        jd_text=cleaned_jd,
        candidate_label=label,
        gemini_api_key=x_gemini_api_key,
    )
    return result


# Serve built React frontend in production (e.g., Vercel) when frontend/dist exists
_FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="frontend")
