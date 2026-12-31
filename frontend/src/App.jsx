import React, { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardCheck,
  Copy,
  Download,
  FileText,
  KeyRound,
  RotateCcw,
  Sparkles,
  Upload,
  X,
  XCircle,
} from "lucide-react";

const API_BASE = "";

function getScoreTone(score) {
  if (score >= 75) return "high";
  if (score >= 50) return "mid";
  return "low";
}

export default function App() {
  const [samples, setSamples] = useState([]);
  const [resumeMode, setResumeMode] = useState("upload"); // "upload" | "paste"
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeText, setResumeText] = useState("");
  const [candidateLabel, setCandidateLabel] = useState("");
  const [jdText, setJdText] = useState("");

  const [showKeyBar, setShowKeyBar] = useState(false);
  const [geminiKey, setGeminiKey] = useState("");

  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [result, setResult] = useState(null);
  const [selectedSkillEvidence, setSelectedSkillEvidence] = useState(null);
  const [copied, setCopied] = useState(false);

  const fileInputRef = useRef(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/samples`)
      .then((res) => (res.ok ? res.json() : Promise.reject()))
      .then((data) => setSamples(data.samples || []))
      .catch(() => setSamples([]));
  }, []);

  const handleLoadSample = (sample) => {
    setResumeMode("paste");
    setResumeFile(null);
    setResumeText(sample.resume_text);
    setJdText(sample.jd_text);
    setCandidateLabel(sample.candidate_label);
    setErrorMsg("");
    setResult(null);
    setSelectedSkillEvidence(null);
  };

  const handleReset = () => {
    setResumeFile(null);
    setResumeText("");
    setCandidateLabel("");
    setJdText("");
    setErrorMsg("");
    setResult(null);
    setSelectedSkillEvidence(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleFilePick = (file) => {
    if (!file) return;
    setResumeFile(file);
    setCandidateLabel(file.name);
    setErrorMsg("");
    setResult(null);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) {
      setResumeMode("upload");
      handleFilePick(file);
    }
  };

  const handleAnalyze = async () => {
    setErrorMsg("");
    setResult(null);
    setSelectedSkillEvidence(null);

    if (!jdText.trim()) {
      setErrorMsg("Please paste a Job Description before analyzing.");
      return;
    }

    if (resumeMode === "upload" && !resumeFile) {
      setErrorMsg("Please upload a resume file (.pdf, .txt, or .md) or switch to Paste Text.");
      return;
    }

    if (resumeMode === "paste" && !resumeText.trim()) {
      setErrorMsg("Please paste the candidate's resume text.");
      return;
    }

    const formData = new FormData();
    formData.append("jd_text", jdText);
    if (candidateLabel.trim()) {
      formData.append("candidate_label", candidateLabel.trim());
    }

    if (resumeMode === "upload" && resumeFile) {
      formData.append("resume_file", resumeFile);
    } else {
      formData.append("resume_text", resumeText);
    }

    const headers = {};
    if (geminiKey.trim()) {
      headers["X-Gemini-Api-Key"] = geminiKey.trim();
    }

    setLoading(true);
    try {
      const resp = await fetch(`${API_BASE}/api/match`, {
        method: "POST",
        body: formData,
        headers,
      });
      const data = await resp.json();
      if (!resp.ok) {
        setErrorMsg(data.detail || "Unable to analyze resume and JD.");
        return;
      }
      setResult(data);
    } catch {
      setErrorMsg(
        "Could not reach the Python backend. Make sure FastAPI is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleCopySummary = async () => {
    if (!result?.five_line_summary_text) return;
    try {
      await navigator.clipboard.writeText(result.five_line_summary_text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setErrorMsg("Clipboard copy failed. You can still select and copy the summary text.");
    }
  };

  const handleDownloadSummary = () => {
    if (!result?.five_line_summary_text) return;
    const blob = new Blob([result.five_line_summary_text + "\n"], {
      type: "text/plain;charset=utf-8",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    const safeName = (result.candidate_label || "candidate")
      .replace(/[^a-zA-Z0-9._-]/g, "_")
      .replace(/\.[^.]+$/, "");
    a.download = `${safeName}_match_summary.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const jdWordCount = jdText.trim() ? jdText.trim().split(/\s+/).length : 0;
  const tone = result ? getScoreTone(result.match_score) : "mid";

  return (
    <div className="container">
      {/* Header */}
      <header className="header">
        <div className="header-title">
          <div className="logo-badge">
            <Sparkles size={22} />
          </div>
          <div>
            <h1>Resume vs. Job Description Matcher</h1>
            <p>Transparent skill-gap scoring, tailored screening questions &amp; 5-line recruiter export</p>
          </div>
        </div>
        <div className="header-actions">
          <span className="mode-pill">
            <CheckCircle2 size={14} />
            {geminiKey.trim() ? "Gemini Enhanced + Local Fallback" : "No-Key Local NLP Ready"}
          </span>
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => setShowKeyBar((v) => !v)}
          >
            <KeyRound size={14} />
            Optional API Key
          </button>
        </div>
      </header>

      {/* Optional Gemini Key Drawer */}
      {showKeyBar && (
        <div className="key-drawer">
          <KeyRound size={16} />
          <label htmlFor="gemini-key-input" style={{ fontSize: "0.85rem", fontWeight: 600 }}>
            Gemini API Key:
          </label>
          <input
            id="gemini-key-input"
            type="password"
            placeholder="Paste free-tier Gemini API key (auto-applied when you click Analyze Match)"
            value={geminiKey}
            onChange={(e) => setGeminiKey(e.target.value)}
          />
          {geminiKey && (
            <button
              type="button"
              className="btn btn-sm"
              onClick={() => setGeminiKey("")}
            >
              Clear Key
            </button>
          )}
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => setShowKeyBar(false)}
          >
            Done
          </button>
        </div>
      )}

      {/* Sample Presets */}
      <div className="samples-bar">
        <span className="samples-label">Quick Test Cases:</span>
        {samples.map((s) => (
          <button
            key={s.id}
            type="button"
            className="btn btn-sm"
            onClick={() => handleLoadSample(s)}
            title={s.description}
          >
            {s.title.split("—")[0].trim()}
          </button>
        ))}
        <button type="button" className="btn btn-sm" onClick={handleReset}>
          <RotateCcw size={13} />
          Reset
        </button>
      </div>

      {/* Input Grid */}
      <div className="input-grid">
        {/* Resume Card */}
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">
              <FileText size={18} />
              1. Candidate Resume
            </h2>
            <div className="tab-group">
              <button
                type="button"
                className={`tab-btn ${resumeMode === "upload" ? "active" : ""}`}
                onClick={() => setResumeMode("upload")}
              >
                Upload PDF / TXT
              </button>
              <button
                type="button"
                className={`tab-btn ${resumeMode === "paste" ? "active" : ""}`}
                onClick={() => setResumeMode("paste")}
              >
                Paste Text
              </button>
            </div>
          </div>

          {resumeMode === "upload" ? (
            <div>
              <div
                className={`dropzone ${dragging ? "dragging" : ""}`}
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragging(true);
                }}
                onDragLeave={() => setDragging(false)}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
              >
                <Upload size={28} color="#2563eb" />
                <strong>Drop a PDF, TXT, or MD resume here</strong>
                <span className="muted-meta">
                  or click to browse (handles empty, scanned, or malformed PDFs gracefully)
                </span>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.txt,.md"
                  hidden
                  onChange={(e) => handleFilePick(e.target.files?.[0])}
                />
              </div>

              {resumeFile && (
                <div className="file-selected">
                  <div>
                    <strong>{resumeFile.name}</strong>
                    <div className="muted-meta">
                      {(resumeFile.size / 1024).toFixed(1)} KB
                    </div>
                  </div>
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => {
                      setResumeFile(null);
                      if (fileInputRef.current) fileInputRef.current.value = "";
                    }}
                  >
                    <X size={14} />
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div>
              <textarea
                placeholder="Paste the candidate's resume text here..."
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
              />
              <div className="muted-meta" style={{ marginTop: 6 }}>
                {resumeText.trim() ? resumeText.trim().split(/\s+/).length : 0} words
              </div>
            </div>
          )}
        </section>

        {/* JD Card */}
        <section className="card">
          <div className="card-header">
            <h2 className="card-title">
              <FileText size={18} />
              2. Job Description
            </h2>
            <span className="muted-meta">{jdWordCount} words</span>
          </div>
          <textarea
            placeholder="Paste the Job Description here (include Required vs. Nice-to-Have sections if available)..."
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
          />
          <div className="muted-meta" style={{ marginTop: 6 }}>
            Tip: Sections like "Nice to Have" or "Preferred" are automatically weighted separately from Required skills.
          </div>
        </section>
      </div>

      {/* Analyze CTA */}
      <div className="analyze-bar">
        <button
          type="button"
          className="btn btn-primary"
          onClick={handleAnalyze}
          disabled={loading}
        >
          {loading ? "Analyzing Resume vs. JD..." : "Analyze Match"}
        </button>
      </div>

      {/* Error Banner */}
      {errorMsg && (
        <div className="alert alert-error" role="alert">
          <XCircle size={20} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>Ingestion / Validation Issue:</strong> {errorMsg}
          </div>
        </div>
      )}

      {/* Results */}
      {result && (
        <div className="results-stack">
          {/* Warnings from PDF parser */}
          {result.diagnostics?.warnings?.length > 0 && (
            <div className="alert alert-warning">
              <AlertTriangle size={20} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Document Warning:</strong>{" "}
                {result.diagnostics.warnings.join(" ")}
              </div>
            </div>
          )}

          {/* Gemini API Key Verification Feedback */}
          {result.gemini_status && result.gemini_status !== "not_provided" && result.gemini_status !== "active" && (
            <div className="alert alert-warning">
              <AlertTriangle size={20} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Gemini API Key Did Not Succeed ({result.gemini_status}):</strong>{" "}
                Automatically fell back to Deterministic Local NLP so your results still completed.
              </div>
            </div>
          )}

          {/* Match Score + Scoring Transparency */}
          <section className="card">
            <div className="score-hero">
              <div className="score-box">
                <div className={`score-number score-${tone}`}>
                  {result.match_score}%
                </div>
                <span className={`tier-badge tier-${tone}`}>
                  {result.match_tier}
                </span>
                <div className="muted-meta" style={{ marginTop: 10 }}>
                  <div>
                    <strong>Role:</strong> {result.role_title}
                  </div>
                  <div>
                    <strong>Candidate:</strong> {result.candidate_label}
                  </div>
                </div>
              </div>

              <div>
                <div className="card-header" style={{ marginBottom: 10 }}>
                  <h3 className="card-title">Scoring Transparency Breakdown</h3>
                  <span className="muted-meta">
                    Engine: {result.analysis_mode === "gemini_enhanced" ? "Gemini Flash + Deterministic" : "Deterministic Local NLP"}
                  </span>
                </div>
                <div className="breakdown-list">
                  {result.score_breakdown.map((item) => (
                    <div key={item.label}>
                      <div className="breakdown-item-head">
                        <span>
                          {item.label} ({item.weight}% weight)
                        </span>
                        <span>{item.score}%</span>
                      </div>
                      <div className="progress-track">
                        <div
                          className="progress-fill"
                          style={{ width: `${item.score}%` }}
                        />
                      </div>
                      <div className="muted-meta" style={{ marginTop: 2 }}>
                        {item.detail}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </section>

          {/* Matched vs Missing Skills */}
          <section className="skills-grid">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">
                  <CheckCircle2 size={18} color="#15803d" />
                  Matched Skills ({result.matched_skills.length})
                </h3>
                <span className="muted-meta">Click a skill for resume evidence</span>
              </div>
              {result.matched_skills.length === 0 ? (
                <p className="muted-meta">No taxonomy skills from the JD were found in this resume.</p>
              ) : (
                <div className="pill-wrap">
                  {result.matched_skills.map((skill) => (
                    <button
                      key={skill.name}
                      type="button"
                      className="skill-pill pill-matched"
                      style={{ cursor: "pointer" }}
                      onClick={() => setSelectedSkillEvidence(skill)}
                    >
                      {skill.name}
                      <span className="pill-tag">{skill.priority}</span>
                    </button>
                  ))}
                </div>
              )}

              {selectedSkillEvidence && (
                <div className="evidence-list">
                  <strong>
                    Evidence for "{selectedSkillEvidence.name}" in Resume:
                  </strong>
                  {selectedSkillEvidence.evidence?.length > 0 ? (
                    selectedSkillEvidence.evidence.map((line, i) => (
                      <div key={i} className="evidence-item">
                        {line}
                      </div>
                    ))
                  ) : (
                    <div className="evidence-item">Matched via alias in resume text.</div>
                  )}
                </div>
              )}

              {result.bonus_skills.length > 0 && (
                <div style={{ marginTop: 16 }}>
                  <div className="muted-meta" style={{ marginBottom: 6, fontWeight: 600 }}>
                    Additional Skills on Resume ({result.bonus_skills.length})
                  </div>
                  <div className="pill-wrap">
                    {result.bonus_skills.slice(0, 12).map((skill) => (
                      <span key={skill.name} className="skill-pill pill-bonus">
                        {skill.name}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="card-title">
                  <XCircle size={18} color="#b91c1c" />
                  Missing / Gap Skills ({result.missing_skills.length})
                </h3>
              </div>
              {result.missing_skills.length === 0 ? (
                <p className="muted-meta">
                  All detected JD skills were found on the candidate's resume.
                </p>
              ) : (
                <div className="pill-wrap">
                  {result.missing_skills.map((skill) => (
                    <span key={skill.name} className="skill-pill pill-missing">
                      {skill.name}
                      <span className="pill-tag">{skill.priority}</span>
                    </span>
                  ))}
                </div>
              )}
            </div>
          </section>

          {/* 3 Tailored Screening Questions */}
          <section className="card">
            <div className="card-header">
              <h3 className="card-title">3 Tailored Screening Questions</h3>
              <span className="muted-meta">
                Targeted at missing skills &amp; specific resume claims
              </span>
            </div>
            <div className="questions-grid">
              {result.screening_questions.map((q, idx) => (
                <div key={idx} className="question-card">
                  <span className="q-badge">
                    Q{idx + 1} · {q.target_label}
                  </span>
                  <p className="q-text">{q.question}</p>
                  <p className="q-meta">
                    <strong>Why ask:</strong> {q.rationale}
                  </p>
                  <p className="q-meta">
                    <strong>Listen for:</strong> {q.what_to_listen_for}
                  </p>
                </div>
              ))}
            </div>
          </section>

          {/* Recruiter-Ready 5-Line Export */}
          <section className="card">
            <div className="card-header">
              <h3 className="card-title">Recruiter-Ready 5-Line Summary</h3>
              <div className="header-actions">
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={handleCopySummary}
                >
                  {copied ? <ClipboardCheck size={14} /> : <Copy size={14} />}
                  {copied ? "Copied!" : "Copy Summary"}
                </button>
                <button
                  type="button"
                  className="btn btn-sm"
                  onClick={handleDownloadSummary}
                >
                  <Download size={14} />
                  Download .txt
                </button>
              </div>
            </div>
            <div className="summary-box">{result.five_line_summary_text}</div>
          </section>

          {/* Diagnostics */}
          <section className="card">
            <div className="card-header" style={{ marginBottom: 8 }}>
              <h3 className="card-title">Resume Ingestion Diagnostics</h3>
            </div>
            <div className="diagnostics-row">
              <span>
                <strong>Source:</strong> {result.diagnostics.source_type.toUpperCase()}
              </span>
              <span>
                <strong>Pages:</strong> {result.diagnostics.page_count}
              </span>
              <span>
                <strong>Words:</strong> {result.diagnostics.word_count}
              </span>
              <span>
                <strong>Sections:</strong>{" "}
                {result.diagnostics.detected_sections.length > 0
                  ? result.diagnostics.detected_sections.join(", ")
                  : "Unstructured"}
              </span>
              {result.diagnostics.candidate_years_detected !== null && (
                <span>
                  <strong>Detected Exp:</strong> ~{result.diagnostics.candidate_years_detected} yrs
                </span>
              )}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
