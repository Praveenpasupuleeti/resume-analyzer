import streamlit as st
import os
import json
import re
from pypdf import PdfReader
from groq import Groq

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3, .big-title {
    font-family: 'Syne', sans-serif !important;
}

.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #111827 50%, #0d1117 100%);
    color: #e2e8f0;
    min-height: 100vh;
}

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #60a5fa, #a78bfa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
}

.hero-subtitle {
    font-size: 1.1rem;
    color: #94a3b8;
    margin-bottom: 2rem;
}

.score-ring {
    text-align: center;
    padding: 1.5rem;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(99,102,241,0.3);
    border-radius: 16px;
    margin-bottom: 1rem;
}

.score-number {
    font-family: 'Syne', sans-serif;
    font-size: 3.5rem;
    font-weight: 800;
    line-height: 1;
}

.score-label {
    font-size: 0.85rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 0.4rem;
}

.section-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}

.section-card h4 {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    color: #a78bfa;
    margin-bottom: 0.6rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.tag-pill {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 99px;
    font-size: 0.78rem;
    margin: 2px;
    font-weight: 500;
}

.tag-match   { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid rgba(52,211,153,0.3); }
.tag-missing { background: rgba(239,68,68,0.12);  color: #f87171; border: 1px solid rgba(239,68,68,0.3); }

.bullet-item {
    background: rgba(99,102,241,0.08);
    border-left: 3px solid #6366f1;
    padding: 0.6rem 1rem;
    border-radius: 0 8px 8px 0;
    margin-bottom: 0.5rem;
    font-size: 0.92rem;
    color: #cbd5e1;
}

.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.65rem 2rem !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99,102,241,0.35) !important;
}

.stTextArea textarea, .stFileUploader {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

.progress-bar-outer {
    background: rgba(255,255,255,0.08);
    border-radius: 99px;
    height: 10px;
    margin-top: 6px;
    overflow: hidden;
}

.divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.08);
    margin: 1.5rem 0;
}

.info-box {
    background: rgba(96,165,250,0.08);
    border: 1px solid rgba(96,165,250,0.2);
    border-radius: 10px;
    padding: 0.9rem 1.2rem;
    font-size: 0.9rem;
    color: #93c5fd;
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)


# ─── Helper: Extract text from PDF ────────────────────────────────────────────
def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text.strip()


# ─── Helper: Call Groq with streaming ─────────────────────────────────────────
def analyze_resume_stream(resume_text: str, job_description: str, api_key: str):
    client = Groq(api_key=api_key)

    system_prompt = """You are an expert resume coach and ATS (Applicant Tracking System) specialist.
Analyze the provided resume against the job description and return ONLY valid JSON — no markdown, no preamble.

JSON schema:
{
  "match_score": <integer 0-100>,
  "score_breakdown": {
    "skills_match": <int 0-100>,
    "experience_relevance": <int 0-100>,
    "keyword_density": <int 0-100>
  },
  "matched_skills": ["skill1", "skill2"],
  "missing_skills": ["skill1", "skill2"],
  "strengths": ["strength1", "strength2", "strength3"],
  "improvements": ["improvement1", "improvement2", "improvement3"],
  "suggested_bullets": [
    "Bullet point 1 starting with strong action verb, quantified",
    "Bullet point 2 starting with strong action verb, quantified",
    "Bullet point 3 starting with strong action verb, quantified"
  ],
  "ats_tips": ["tip1", "tip2"],
  "overall_verdict": "One-sentence summary of the resume's fit"
}"""

    user_prompt = f"""RESUME:\n{resume_text[:4000]}\n\nJOB DESCRIPTION:\n{job_description[:2000]}"""

    full_response = ""
    stream = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=1500,
        temperature=0.3,
        stream=True,
    )

    placeholder = st.empty()
    with placeholder.container():
        st.markdown('<div class="info-box">⚡ Analyzing with Groq LLaMA-3 70B...</div>', unsafe_allow_html=True)

    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        full_response += delta

    placeholder.empty()
    return full_response


# ─── Helper: Parse JSON safely ─────────────────────────────────────────────────
def safe_parse(raw: str) -> dict | None:
    raw = raw.strip()
    # strip markdown fences if present
    raw = re.sub(r"^```(?:json)?", "", raw).rstrip("```").strip()
    try:
        return json.loads(raw)
    except Exception:
        # try to find JSON object in the string
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except Exception:
                pass
    return None


# ─── Helper: Score color ───────────────────────────────────────────────────────
def score_color(score: int) -> str:
    if score >= 75:
        return "#34d399"
    elif score >= 50:
        return "#fbbf24"
    else:
        return "#f87171"


# ─── UI ────────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">AI Resume Analyzer</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Match your resume to any job description • ATS optimization • Groq-powered instant analysis</div>', unsafe_allow_html=True)

# Sidebar: API key
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...",
                             help="Get your free key at console.groq.com")
    st.markdown("---")
    st.markdown("**Model:** LLaMA-3 70B (via Groq)\n\n**PDF Extraction:** pypdf\n\n**Framework:** Streamlit")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("#### 📄 Upload Resume (PDF)")
    uploaded_file = st.file_uploader("", type=["pdf"], label_visibility="collapsed")

    if uploaded_file:
        try:
            resume_text = extract_pdf_text(uploaded_file)
            word_count = len(resume_text.split())
            st.success(f"✅ Resume loaded — {word_count} words extracted")
            with st.expander("Preview extracted text"):
                st.text(resume_text[:800] + ("…" if len(resume_text) > 800 else ""))
        except Exception as e:
            st.error(f"Failed to extract PDF: {e}")
            resume_text = ""
    else:
        resume_text = ""

with col2:
    st.markdown("#### 💼 Job Description")
    job_description = st.text_area("", height=200, placeholder="Paste the full job description here…",
                                    label_visibility="collapsed")

st.markdown('<hr class="divider">', unsafe_allow_html=True)

analyze_btn = st.button("🔍 Analyze Resume", use_container_width=False)

if analyze_btn:
    if not api_key:
        st.error("⚠️ Please enter your Groq API key in the sidebar.")
    elif not resume_text:
        st.error("⚠️ Please upload a resume PDF.")
    elif not job_description.strip():
        st.error("⚠️ Please paste a job description.")
    else:
        raw = analyze_resume_stream(resume_text, job_description, api_key)
        result = safe_parse(raw)

        if not result:
            st.error("Could not parse AI response. Raw output:")
            st.code(raw)
        else:
            st.markdown("## 📊 Analysis Results")

            # ── Score overview ──────────────────────────────────────────────
            s1, s2, s3, s4 = st.columns(4)
            overall = result.get("match_score", 0)
            breakdown = result.get("score_breakdown", {})

            for col, label, value in [
                (s1, "Overall Match", overall),
                (s2, "Skills", breakdown.get("skills_match", 0)),
                (s3, "Experience", breakdown.get("experience_relevance", 0)),
                (s4, "Keywords", breakdown.get("keyword_density", 0)),
            ]:
                color = score_color(value)
                with col:
                    st.markdown(f"""
                    <div class="score-ring">
                        <div class="score-number" style="color:{color}">{value}%</div>
                        <div class="score-label">{label}</div>
                        <div class="progress-bar-outer">
                            <div style="width:{value}%; height:100%; background:{color}; border-radius:99px; transition:width 1s;"></div>
                        </div>
                    </div>""", unsafe_allow_html=True)

            st.markdown(f'<div class="info-box">💡 <b>Verdict:</b> {result.get("overall_verdict", "")}</div>',
                        unsafe_allow_html=True)

            # ── Skills ──────────────────────────────────────────────────────
            c1, c2 = st.columns(2)

            with c1:
                st.markdown('<div class="section-card"><h4>✅ Matched Skills</h4>', unsafe_allow_html=True)
                matched = result.get("matched_skills", [])
                if matched:
                    pills = "".join(f'<span class="tag-pill tag-match">{s}</span>' for s in matched)
                    st.markdown(pills, unsafe_allow_html=True)
                else:
                    st.markdown("<small>No matches found.</small>", unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with c2:
                st.markdown('<div class="section-card"><h4>❌ Missing Skills</h4>', unsafe_allow_html=True)
                missing = result.get("missing_skills", [])
                if missing:
                    pills = "".join(f'<span class="tag-pill tag-missing">{s}</span>' for s in missing)
                    st.markdown(pills, unsafe_allow_html=True)
                else:
                    st.markdown("<small>No critical gaps found!</small>", unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # ── Strengths & Improvements ────────────────────────────────────
            c3, c4 = st.columns(2)

            with c3:
                st.markdown('<div class="section-card"><h4>💪 Strengths</h4>', unsafe_allow_html=True)
                for item in result.get("strengths", []):
                    st.markdown(f"<div class='bullet-item'>✦ {item}</div>", unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with c4:
                st.markdown('<div class="section-card"><h4>🔧 Improvements</h4>', unsafe_allow_html=True)
                for item in result.get("improvements", []):
                    st.markdown(f"<div class='bullet-item'>→ {item}</div>", unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # ── Suggested Bullet Points ─────────────────────────────────────
            st.markdown('<div class="section-card"><h4>✍️ Suggested Resume Bullet Points</h4>', unsafe_allow_html=True)
            for b in result.get("suggested_bullets", []):
                st.markdown(f"<div class='bullet-item'>• {b}</div>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── ATS Tips ────────────────────────────────────────────────────
            st.markdown('<div class="section-card"><h4>🤖 ATS Optimization Tips</h4>', unsafe_allow_html=True)
            for tip in result.get("ats_tips", []):
                st.markdown(f"<div class='bullet-item'>💡 {tip}</div>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── Download JSON ───────────────────────────────────────────────
            st.download_button(
                label="⬇️ Download Full Analysis (JSON)",
                data=json.dumps(result, indent=2),
                file_name="resume_analysis.json",
                mime="application/json",
            )
