"""Core Resume vs. Job Description matching, transparent scoring, question generation, and 5-line export."""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

import httpx

from app.pdf_parser import ParsedDocument
from app.skills_db import (
    extract_skills_with_evidence,
    get_skill_category,
)

STOPWORDS: Set[str] = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "as", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "must", "can", "we", "you", "our", "your", "their", "they",
    "this", "that", "these", "those", "it", "its", "who", "which", "what", "when",
    "where", "why", "how", "all", "each", "every", "both", "few", "more", "most",
    "other", "some", "such", "no", "nor", "not", "only", "own", "same", "so",
    "than", "too", "very", "just", "about", "into", "over", "after", "under",
    "role", "team", "work", "working", "experience", "years", "year", "strong",
    "ability", "skills", "skill", "using", "use", "used", "build", "building",
    "develop", "developing", "design", "designing", "including", "such", "etc",
    "plus", "preferred", "required", "requirements", "responsibilities", "looking",
    "candidate", "ideal", "join", "company", "engineering", "engineer", "developer",
    "software", "solutions", "systems", "application", "applications", "data",
    "good", "great", "excellent", "well", "high", "new", "across", "within",
}

PREFERRED_SECTION_MARKERS = [
    r"nice\s+to\s+have",
    r"preferred\s+(qualifications|skills|experience)",
    r"bonus\s+(points|skills|qualifications)",
    r"good\s+to\s+have",
    r"optional\s+skills",
    r"plus\s*:",
]

ACTION_CLAIM_VERBS = (
    "built", "designed", "architected", "led", "implemented", "developed",
    "migrated", "optimized", "reduced", "improved", "scaled", "launched",
    "created", "automated", "deployed", "integrated", "spearheaded",
)


@dataclass
class SkillDetail:
    name: str
    category: str
    priority: str  # "required" | "preferred" | "bonus"
    evidence: List[str] = field(default_factory=list)


@dataclass
class ScoreComponent:
    label: str
    weight: int  # percentage weight summing to 100
    score: int   # 0-100
    detail: str


@dataclass
class ScreeningQuestion:
    question: str
    target_type: str  # "missing_skill" | "project_claim" | "depth_probe"
    target_label: str
    rationale: str
    what_to_listen_for: str


def _split_jd_sections(jd_text: str) -> Tuple[str, str]:
    """Split JD into (required_text, preferred_text) based on common section headings."""
    lines = jd_text.splitlines()
    req_lines: List[str] = []
    pref_lines: List[str] = []
    in_preferred = False

    pref_regex = re.compile("|".join(PREFERRED_SECTION_MARKERS), re.IGNORECASE)
    req_reset_regex = re.compile(
        r"^(responsibilities|what you'll do|about the role|benefits|compensation)\b",
        re.IGNORECASE,
    )

    for line in lines:
        stripped = line.strip()
        if pref_regex.search(stripped):
            in_preferred = True
            pref_lines.append(line)
            continue
        if in_preferred and req_reset_regex.search(stripped):
            in_preferred = False
        if in_preferred:
            pref_lines.append(line)
        else:
            req_lines.append(line)

    return "\n".join(req_lines), "\n".join(pref_lines)


def _extract_years_required(jd_text: str) -> Optional[int]:
    matches = re.findall(r"(\d{1,2})\s*(?:\+|-\s*\d{1,2})?\s*years?\s+(?:of\s+)?(?:experience|exp)", jd_text, re.IGNORECASE)
    if not matches:
        matches = re.findall(r"(\d{1,2})\+\s*years?", jd_text, re.IGNORECASE)
    if not matches:
        return None
    nums = [int(m) for m in matches if 0 < int(m) <= 25]
    return max(nums) if nums else None


def _extract_candidate_years(resume_text: str) -> Optional[float]:
    explicit = re.findall(r"(\d{1,2}(?:\.\d)?)\s*\+?\s*years?\s+(?:of\s+)?(?:experience|exp)", resume_text, re.IGNORECASE)
    if explicit:
        vals = [float(x) for x in explicit if 0 < float(x) <= 35]
        if vals:
            return max(vals)

    # Estimate from year ranges like 2020 - 2024 or 2021 - Present
    ranges = re.findall(r"(20\d{2}|19\d{2})\s*[-–—to]+\s*(20\d{2}|present|current|now)", resume_text, re.IGNORECASE)
    if ranges:
        starts: List[int] = []
        ends: List[int] = []
        for s, e in ranges:
            si = int(s)
            ei = 2026 if e.lower() in {"present", "current", "now"} else int(e)
            if 1985 <= si <= ei <= 2027:
                starts.append(si)
                ends.append(ei)
        if starts and ends:
            span = max(ends) - min(starts)
            return float(min(span, 35))
    return None


def _extract_keywords(text: str) -> Set[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.\-]{2,}", text.lower())
    return {t.strip(".-") for t in tokens if t.strip(".-") not in STOPWORDS and len(t.strip(".-")) >= 3}


def _extract_role_title(jd_text: str) -> str:
    for line in jd_text.splitlines():
        clean = line.strip().strip("#*-: ")
        if 3 <= len(clean) <= 80:
            # Skip generic intro lines
            if clean.lower().startswith(("about us", "company", "overview", "we are")):
                continue
            return clean
    return "Target Role"


def _extract_project_claims(resume_text: str) -> List[str]:
    claims: List[str] = []
    for raw_line in resume_text.splitlines():
        line = raw_line.strip().lstrip("•-*▪◦· ")
        if len(line) < 30 or len(line) > 220:
            continue
        lower = line.lower()
        has_metric = bool(re.search(r"\b\d+(?:\.\d+)?\s*(?:%|x|ms|s|k|m|rps|qps|users|requests|hrs|hours)\b", lower))
        has_action = any(re.search(rf"\b{v}\b", lower) for v in ACTION_CLAIM_VERBS)
        if has_metric or has_action:
            claims.append(line)
    # Prioritize lines with metrics first
    claims.sort(key=lambda c: (bool(re.search(r"\d", c)), len(c)), reverse=True)
    return claims[:5]


def _compute_tier(score: int) -> str:
    if score >= 80:
        return "Strong Match"
    if score >= 60:
        return "Moderate Match"
    if score >= 40:
        return "Partial Match"
    return "Low Match"


def _generate_local_questions(
    missing_required: List[str],
    missing_preferred: List[str],
    matched_skills: List[str],
    project_claims: List[str],
    role_title: str,
) -> List[ScreeningQuestion]:
    questions: List[ScreeningQuestion] = []

    # 1 & 2: Target top missing required skills (or preferred if no required gaps)
    gap_pool = [(s, "required") for s in missing_required] + [(s, "preferred") for s in missing_preferred]
    for skill, priority in gap_pool[:2]:
        adjacent = matched_skills[0] if matched_skills else "your current stack"
        questions.append(
            ScreeningQuestion(
                question=(
                    f"This {role_title} role relies on {skill}, which isn't listed on your resume. "
                    f"Have you worked with {skill} in production or adjacent tools (such as {adjacent}), "
                    f"and how would you ramp up on {skill} in your first 30 days?"
                ),
                target_type="missing_skill",
                target_label=f"Missing {priority.title()} Skill: {skill}",
                rationale=f"{skill} is listed in the JD ({priority}) but was not detected in the resume.",
                what_to_listen_for=(
                    f"Honest acknowledgement of the gap, transferable concepts from {adjacent}, "
                    f"and concrete examples of learning similar tools quickly."
                ),
            )
        )

    # Fill remaining slots up to 3 with specific project claim probes
    for claim in project_claims:
        if len(questions) >= 3:
            break
        snippet = claim if len(claim) <= 130 else claim[:127] + "..."
        questions.append(
            ScreeningQuestion(
                question=(
                    f"Your resume notes: \"{snippet}\" — can you walk me through your specific role, "
                    f"the key architectural trade-offs you made, and how you measured the outcome?"
                ),
                target_type="project_claim",
                target_label="Project Claim Verification",
                rationale="Validates ownership, technical depth, and real impact behind a concrete resume claim.",
                what_to_listen_for=(
                    "Clear distinction between personal vs. team contributions, specific metrics/bottlenecks, "
                    "and thoughtful reflection on trade-offs."
                ),
            )
        )

    # Fallback depth probes if fewer than 3 questions so far
    depth_pool = matched_skills[:3] if matched_skills else ["system design", "production debugging", "cross-team collaboration"]
    idx = 0
    while len(questions) < 3:
        focus = depth_pool[idx % len(depth_pool)]
        idx += 1
        questions.append(
            ScreeningQuestion(
                question=(
                    f"Can you describe the most complex production issue or scaling challenge you solved "
                    f"using {focus}, including how you diagnosed the root cause and prevented recurrence?"
                ),
                target_type="depth_probe",
                target_label=f"Depth Probe: {focus}",
                rationale=f"Tests hands-on seniority in {focus} beyond keyword presence.",
                what_to_listen_for=(
                    "Structured debugging methodology, observability/testing practices, and measurable reliability gains."
                ),
            )
        )

    return questions[:3]


def _build_five_line_summary(
    score: int,
    tier: str,
    role_title: str,
    candidate_label: str,
    matched_required: List[str],
    matched_preferred: List[str],
    missing_required: List[str],
    candidate_years: Optional[float],
    required_years: Optional[int],
    project_claims: List[str],
) -> List[str]:
    all_matched = matched_required + [s for s in matched_preferred if s not in matched_required]
    matched_str = ", ".join(all_matched[:7]) + ("..." if len(all_matched) > 7 else "") if all_matched else "None from taxonomy"
    gaps_str = ", ".join(missing_required[:6]) + ("..." if len(missing_required) > 6 else "") if missing_required else "None identified"

    exp_parts: List[str] = []
    if candidate_years is not None:
        exp_str = f"~{candidate_years:g} yrs exp"
        if required_years is not None:
            exp_str += f" (JD asks {required_years}+ yrs)"
        exp_parts.append(exp_str)
    if project_claims:
        short_claim = project_claims[0][:85] + ("..." if len(project_claims[0]) > 85 else "")
        exp_parts.append(f"Highlight: \"{short_claim}\"")
    exp_line = " | ".join(exp_parts) if exp_parts else "Experience duration not explicitly stated; review resume timeline."

    if score >= 80:
        next_step = "Advance to technical screen; probe depth on recent project architecture."
    elif score >= 60:
        next_step = f"Proceed with targeted 20-min screen focusing on {missing_required[0] if missing_required else 'core domain depth'}."
    elif score >= 40:
        next_step = f"Hold or screen only if {missing_required[0] if missing_required else 'missing core skills'} can be trained on the job."
    else:
        next_step = "Pass for this role due to significant core skill gaps; consider for better-aligned openings."

    return [
        f"Match Verdict: {score}% ({tier}) — {candidate_label} vs. {role_title}",
        f"Matched Skills ({len(all_matched)}): {matched_str}",
        f"Missing Required Skills ({len(missing_required)}): {gaps_str}",
        f"Experience & Signal: {exp_line}",
        f"Next Step: {next_step}",
    ]


async def _try_gemini_enhancement(
    api_key: str,
    resume_text: str,
    jd_text: str,
    score: int,
    matched_skills: List[str],
    missing_required: List[str],
    project_claims: List[str],
) -> Tuple[Optional[Dict[str, Any]], str]:
    """Optional free-tier Gemini Flash enhancement. Returns (result_or_none, status_reason)."""
    prompt = (
        "You are a senior technical recruiter. Given the resume, job description, and deterministic skill analysis below, "
        "return ONLY valid JSON with two keys:\n"
        '1. "questions": array of exactly 3 objects, each with keys "question", "target_type" ("missing_skill" or "project_claim"), '
        '"target_label", "rationale", "what_to_listen_for".\n'
        '2. "summary_lines": array of exactly 5 concise strings summarizing the candidate for a hiring manager.\n\n'
        f"Deterministic Score: {score}%\n"
        f"Matched Skills: {', '.join(matched_skills)}\n"
        f"Missing Required Skills: {', '.join(missing_required)}\n"
        f"Top Project Claims: {json.dumps(project_claims[:3])}\n\n"
        f"JOB DESCRIPTION:\n{jd_text[:2500]}\n\n"
        f"RESUME:\n{resume_text[:3000]}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3},
    }

    try:
        async with httpx.AsyncClient(timeout=12.0) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code != 200:
                err_msg = f"HTTP {resp.status_code}"
                try:
                    err_detail = resp.json().get("error", {}).get("message")
                    if err_detail:
                        err_msg = f"HTTP {resp.status_code}: {err_detail}"
                except Exception:
                    pass
                return None, err_msg
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(text)
            if (
                isinstance(parsed.get("questions"), list)
                and len(parsed["questions"]) == 3
                and isinstance(parsed.get("summary_lines"), list)
                and len(parsed["summary_lines"]) == 5
            ):
                return parsed, "active"
            return None, "Unexpected Gemini JSON format"
    except Exception as exc:
        return None, f"Connection/timeout error ({type(exc).__name__})"
    return None, "Unknown Gemini error"


async def analyze_match(
    resume_doc: ParsedDocument,
    jd_text: str,
    candidate_label: str = "Candidate Resume",
    gemini_api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Run full deterministic matching + optional LLM question/summary refinement."""
    jd_req_text, jd_pref_text = _split_jd_sections(jd_text)

    jd_req_skills = extract_skills_with_evidence(jd_req_text)
    jd_pref_skills = {
        k: v for k, v in extract_skills_with_evidence(jd_pref_text).items() if k not in jd_req_skills
    }
    resume_skills = extract_skills_with_evidence(resume_doc.text)

    matched_required = sorted([s for s in jd_req_skills if s in resume_skills])
    missing_required = sorted([s for s in jd_req_skills if s not in resume_skills])

    matched_preferred = sorted([s for s in jd_pref_skills if s in resume_skills])
    missing_preferred = sorted([s for s in jd_pref_skills if s not in resume_skills])

    bonus_skills = sorted(
        [s for s in resume_skills if s not in jd_req_skills and s not in jd_pref_skills]
    )

    # Experience alignment
    req_years = _extract_years_required(jd_text)
    cand_years = _extract_candidate_years(resume_doc.text)
    if req_years is None:
        exp_score = 80 if cand_years is not None else 65
        exp_detail = (
            f"JD does not specify years; candidate shows ~{cand_years:g} yrs."
            if cand_years is not None
            else "No explicit years requirement in JD."
        )
    elif cand_years is None:
        exp_score = 50
        exp_detail = f"JD asks {req_years}+ yrs; candidate years could not be auto-extracted."
    else:
        ratio = min(cand_years / max(req_years, 1), 1.0)
        exp_score = int(round(ratio * 100))
        exp_detail = f"Candidate ~{cand_years:g} yrs vs. JD {req_years}+ yrs required."

    # Keyword / domain overlap (Jaccard-weighted recall against JD keywords)
    jd_kw = _extract_keywords(jd_text)
    res_kw = _extract_keywords(resume_doc.text)
    overlap_kw = jd_kw & res_kw
    kw_recall = (len(overlap_kw) / max(len(jd_kw), 1)) if jd_kw else 0.0
    # Scale recall realistically (typical strong resume shares ~35-55% of JD non-stopword tokens)
    kw_score = int(min(100, round((kw_recall / 0.50) * 100)))
    kw_detail = f"{len(overlap_kw)} of {len(jd_kw)} unique JD domain terms appear in resume."

    # Transparent weighted scoring
    breakdown: List[ScoreComponent] = []
    if jd_req_skills and jd_pref_skills:
        req_pct = int(round(len(matched_required) / len(jd_req_skills) * 100))
        pref_pct = int(round(len(matched_preferred) / len(jd_pref_skills) * 100))
        breakdown = [
            ScoreComponent("Required Skills", 55, req_pct, f"{len(matched_required)}/{len(jd_req_skills)} required skills matched"),
            ScoreComponent("Preferred Skills", 15, pref_pct, f"{len(matched_preferred)}/{len(jd_pref_skills)} preferred skills matched"),
            ScoreComponent("Experience Alignment", 15, exp_score, exp_detail),
            ScoreComponent("Domain Keyword Overlap", 15, kw_score, kw_detail),
        ]
    elif jd_req_skills:
        req_pct = int(round(len(matched_required) / len(jd_req_skills) * 100))
        breakdown = [
            ScoreComponent("Required Skills", 70, req_pct, f"{len(matched_required)}/{len(jd_req_skills)} required skills matched"),
            ScoreComponent("Experience Alignment", 15, exp_score, exp_detail),
            ScoreComponent("Domain Keyword Overlap", 15, kw_score, kw_detail),
        ]
    else:
        # Non-technical or skill-sparse JD fallback
        breakdown = [
            ScoreComponent("Domain Keyword Overlap", 70, kw_score, kw_detail),
            ScoreComponent("Experience Alignment", 30, exp_score, exp_detail),
        ]

    overall_score = int(round(sum(c.weight * c.score for c in breakdown) / 100.0))
    overall_score = max(0, min(100, overall_score))
    tier = _compute_tier(overall_score)

    role_title = _extract_role_title(jd_text)
    project_claims = _extract_project_claims(resume_doc.text)

    all_matched_names = matched_required + matched_preferred
    questions = _generate_local_questions(
        missing_required=missing_required,
        missing_preferred=missing_preferred,
        matched_skills=all_matched_names,
        project_claims=project_claims,
        role_title=role_title,
    )

    summary_lines = _build_five_line_summary(
        score=overall_score,
        tier=tier,
        role_title=role_title,
        candidate_label=candidate_label,
        matched_required=matched_required,
        matched_preferred=matched_preferred,
        missing_required=missing_required,
        candidate_years=cand_years,
        required_years=req_years,
        project_claims=project_claims,
    )

    analysis_mode = "local_nlp"
    gemini_status = "not_provided"
    effective_key = (gemini_api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    if effective_key:
        enhanced, gemini_status = await _try_gemini_enhancement(
            api_key=effective_key,
            resume_text=resume_doc.text,
            jd_text=jd_text,
            score=overall_score,
            matched_skills=all_matched_names,
            missing_required=missing_required,
            project_claims=project_claims,
        )
        if enhanced:
            analysis_mode = "gemini_enhanced"
            questions = [
                ScreeningQuestion(
                    question=str(q.get("question", "")),
                    target_type=str(q.get("target_type", "project_claim")),
                    target_label=str(q.get("target_label", "Screening Probe")),
                    rationale=str(q.get("rationale", "")),
                    what_to_listen_for=str(q.get("what_to_listen_for", "")),
                )
                for q in enhanced["questions"]
            ]
            summary_lines = [str(ln) for ln in enhanced["summary_lines"]]

    matched_details = [
        asdict(
            SkillDetail(
                name=s,
                category=get_skill_category(s),
                priority="required" if s in jd_req_skills else "preferred",
                evidence=resume_skills.get(s, []),
            )
        )
        for s in all_matched_names
    ]

    missing_details = [
        asdict(
            SkillDetail(
                name=s,
                category=get_skill_category(s),
                priority="required" if s in jd_req_skills else "preferred",
                evidence=jd_req_skills.get(s, jd_pref_skills.get(s, [])),
            )
        )
        for s in (missing_required + missing_preferred)
    ]

    bonus_details = [
        asdict(
            SkillDetail(
                name=s,
                category=get_skill_category(s),
                priority="bonus",
                evidence=resume_skills.get(s, []),
            )
        )
        for s in bonus_skills
    ]

    return {
        "match_score": overall_score,
        "match_tier": tier,
        "role_title": role_title,
        "candidate_label": candidate_label,
        "analysis_mode": analysis_mode,
        "gemini_status": gemini_status,
        "score_breakdown": [asdict(c) for c in breakdown],
        "matched_skills": matched_details,
        "missing_skills": missing_details,
        "bonus_skills": bonus_details,
        "screening_questions": [asdict(q) for q in questions],
        "five_line_summary": summary_lines,
        "five_line_summary_text": "\n".join(summary_lines),
        "diagnostics": {
            "source_type": resume_doc.source_type,
            "page_count": resume_doc.page_count,
            "char_count": resume_doc.char_count,
            "word_count": resume_doc.word_count,
            "detected_sections": resume_doc.detected_sections,
            "warnings": resume_doc.warnings,
            "is_scanned_likely": resume_doc.is_scanned_likely,
            "candidate_years_detected": cand_years,
            "jd_years_required": req_years,
            "project_claims_found": project_claims,
        },
    }
