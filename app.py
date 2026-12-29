"""
app.py
------
Main Streamlit application for:
    CareerLens – AI-Powered Resume Analyzer & Job Match Assistant

Run locally:
    streamlit run app.py
"""

from __future__ import annotations

import html
from typing import Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from interview_questions import (
    HR_QUESTION_BANK,
    TECHNICAL_QUESTION_BANK,
    generate_interview_questions,
)
from job_matcher import match_resume_to_job
from resume_processor import analyze_resume, extract_text_from_pdf
from sample_data import (
    SAMPLE_JOB_DESCRIPTIONS,
    SAMPLE_RESUMES,
    load_sample_pdf_bytes,
)
from skill_extractor import get_all_supported_skills, get_skill_category
from styles import CUSTOM_CSS

# ---------------------------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="CareerLens – AI-Powered Resume Analyzer & Job Match Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

NAV_PAGES = [
    "Home",
    "Resume Analyzer",
    "Job Matcher",
    "Interview Prep",
    "Dashboard",
]

NAV_LABELS = {
    "Home": "🏠  Home",
    "Resume Analyzer": "📄  Resume Analyzer",
    "Job Matcher": "🎯  Job Matcher & Gaps",
    "Interview Prep": "🎤  Interview Prep",
    "Dashboard": "📊  Dashboard",
}

BLUE = "#2563EB"
PURPLE = "#7C3AED"
INDIGO = "#4F46E5"
GREEN = "#10B981"
RED = "#EF4444"
SLATE = "#94A3B8"


# ---------------------------------------------------------------------------
# Session State Management
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    """Initialize all keys stored in Streamlit session state."""
    defaults = {
        "current_page": "Home",
        "resume_analysis": None,
        "resume_source_label": "",
        "upload_error": "",
        "jd_text": "",
        "jd_input_area": "",
        "jd_title": "",
        "match_result": None,
        "practiced_ids": set(),
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def navigate_to(page_name: str) -> None:
    """Switch active page safely and trigger a rerun."""
    if page_name in NAV_PAGES:
        st.session_state["current_page"] = page_name
        st.rerun()


def load_sample_workflow(sample_key: str, go_to_page: str = "Dashboard") -> None:
    """
    Load a real sample PDF resume through the genuine PyPDF extraction,
    resume analysis, and TF-IDF job matching pipeline.
    """
    pdf_bytes, file_name = load_sample_pdf_bytes(sample_key)
    extraction = extract_text_from_pdf(pdf_bytes, file_name=file_name)
    if not extraction.success:
        st.session_state["upload_error"] = extraction.error_message
        return

    analysis = analyze_resume(
        text=extraction.text,
        num_pages=extraction.num_pages,
        file_name=file_name,
    )
    analysis["warnings"] = extraction.warnings
    st.session_state["resume_analysis"] = analysis
    st.session_state["resume_source_label"] = f"Sample PDF: {sample_key}"
    st.session_state["upload_error"] = ""

    suggested_jd_name = SAMPLE_RESUMES[sample_key]["suggested_jd"]
    jd_text = SAMPLE_JOB_DESCRIPTIONS[suggested_jd_name]
    st.session_state["jd_title"] = suggested_jd_name
    st.session_state["jd_text"] = jd_text
    st.session_state["jd_input_area"] = jd_text
    st.session_state["match_result"] = match_resume_to_job(analysis, jd_text)
    st.session_state["current_page"] = go_to_page


# ---------------------------------------------------------------------------
# Reusable HTML & Plotly Helpers
# ---------------------------------------------------------------------------
def esc(value: object) -> str:
    """Safely HTML-escape user-provided strings."""
    return html.escape(str(value)) if value is not None else ""


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="cl-page-header">
            <h2>{esc(title)}</h2>
            <p>{esc(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "", variant: str = "blue") -> None:
    variant_class = {
        "blue": "",
        "purple": "cl-kpi-purple",
        "green": "cl-kpi-green",
        "red": "cl-kpi-red",
        "indigo": "cl-kpi-indigo",
    }.get(variant, "")
    st.markdown(
        f"""
        <div class="cl-kpi {variant_class}">
            <div class="cl-kpi-label">{esc(label)}</div>
            <div class="cl-kpi-value">{esc(value)}</div>
            <div class="cl-kpi-sub">{esc(sub)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_skill_chips(skills: List[str], tone: str = "blue", empty_text: str = "None detected") -> None:
    """Render a clean flexbox group of rounded skill badges."""
    if not skills:
        st.caption(empty_text)
        return
    chips_html = "".join(
        f'<span class="cl-chip cl-chip-{tone}">{esc(skill)}</span>'
        for skill in skills
    )
    st.markdown(f'<div class="cl-chip-wrap">{chips_html}</div>', unsafe_allow_html=True)


def make_match_gauge(score: float, title: str = "Overall Match Score") -> go.Figure:
    """Build a crisp SaaS-style Plotly gauge chart for a 0–100 match score."""
    bar_color = GREEN if score >= 75 else BLUE if score >= 55 else PURPLE if score >= 40 else RED
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100", "font": {"size": 34, "color": "#0F172A", "family": "Plus Jakarta Sans"}},
            title={"text": title, "font": {"size": 15, "color": "#475569", "family": "Plus Jakarta Sans"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#CBD5E1"},
                "bar": {"color": bar_color, "thickness": 0.72},
                "bgcolor": "#F1F5F9",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 45], "color": "#FEE2E2"},
                    {"range": [45, 65], "color": "#EDE9FE"},
                    {"range": [65, 80], "color": "#DBEAFE"},
                    {"range": [80, 100], "color": "#D1FAE5"},
                ],
                "threshold": {
                    "line": {"color": "#0F172A", "width": 2.5},
                    "thickness": 0.78,
                    "value": score,
                },
            },
        )
    )
    fig.update_layout(
        height=290,
        margin=dict(l=24, r=24, t=48, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def make_skill_donut(matched: int, missing: int, bonus: int) -> go.Figure:
    """Build a Plotly donut chart comparing matched, missing, and bonus skills."""
    labels = ["Matched Skills", "Missing Skills", "Bonus Resume Skills"]
    values = [matched, missing, bonus]
    colors = [GREEN, RED, BLUE]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.6,
                marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
                textinfo="value+percent",
                hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title=dict(text="Skill Match Breakdown", font=dict(size=15, color="#0F172A")),
        height=290,
        margin=dict(l=16, r=16, t=48, b=16),
        legend=dict(orientation="h", yanchor="bottom", y=-0.16, xanchor="center", x=0.5),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
        annotations=[
            dict(
                text=f"<b>{matched}/{matched + missing}</b><br>JD Skills" if (matched + missing) > 0 else "<b>0</b><br>JD Skills",
                x=0.5, y=0.5, font_size=14, showarrow=False, font_color="#0F172A",
            )
        ],
    )
    return fig


def make_category_bar(category_df: pd.DataFrame) -> go.Figure:
    """Stacked bar chart showing Matched vs Missing skills per category."""
    fig = go.Figure()
    if not category_df.empty:
        plot_df = category_df.sort_values("JD Required", ascending=True)
        fig.add_trace(
            go.Bar(
                name="Matched",
                y=plot_df["Category"],
                x=plot_df["Matched"],
                orientation="h",
                marker_color=BLUE,
            )
        )
        fig.add_trace(
            go.Bar(
                name="Missing",
                y=plot_df["Category"],
                x=plot_df["Missing"],
                orientation="h",
                marker_color="#F87171",
            )
        )
        fig.add_trace(
            go.Bar(
                name="Resume Extra",
                y=plot_df["Category"],
                x=plot_df["Resume Only"],
                orientation="h",
                marker_color="#C4B5FD",
            )
        )
    fig.update_layout(
        barmode="stack",
        title=dict(text="Skill Coverage by Category", font=dict(size=15, color="#0F172A")),
        height=320,
        margin=dict(l=10, r=20, t=46, b=20),
        xaxis_title="Number of Skills",
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248,250,252,0.7)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def make_tfidf_comparison_chart(term_df: pd.DataFrame) -> go.Figure:
    """Grouped horizontal bar chart of Resume vs JD TF-IDF term weights."""
    fig = go.Figure()
    if not term_df.empty:
        top_df = term_df.head(12).iloc[::-1]
        fig.add_trace(
            go.Bar(
                name="Job Description",
                y=top_df["Term"],
                x=top_df["Job Description TF-IDF"],
                orientation="h",
                marker_color=PURPLE,
            )
        )
        fig.add_trace(
            go.Bar(
                name="Your Resume",
                y=top_df["Term"],
                x=top_df["Resume TF-IDF"],
                orientation="h",
                marker_color=BLUE,
            )
        )
    fig.update_layout(
        barmode="group",
        title=dict(text="Top JD Keywords: TF-IDF Weight Comparison", font=dict(size=15, color="#0F172A")),
        height=340,
        margin=dict(l=10, r=20, t=46, b=20),
        xaxis_title="TF-IDF Weight",
        yaxis_title="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248,250,252,0.7)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def build_markdown_report(analysis: Dict, match: Dict | None) -> str:
    """Create a downloadable Markdown summary report."""
    lines = [
        "# CareerLens Analysis Report",
        "",
        f"**Resume File:** {analysis['file_name']}  ",
        f"**Pages:** {analysis['num_pages']} | **Words:** {analysis['word_count']}  ",
        f"**Candidate:** {analysis['contact'].get('name') or 'Not detected'}  ",
        f"**Estimated Experience:** {analysis['experience']['estimated_years']} years  ",
        f"**Resume Quality Score:** {analysis['quality']['score']}/100 ({analysis['quality']['passed']}/{analysis['quality']['total']} checks passed)",
        "",
        "## Detected Skills",
    ]
    for cat, items in analysis["skills_by_category"].items():
        lines.append(f"- **{cat}:** {', '.join(items)}")
    if not analysis["skills_by_category"]:
        lines.append("- No taxonomy skills detected.")

    if match:
        lines.extend([
            "",
            "## Job Match Summary",
            f"- **Overall Match Score:** {match['overall_score']}/100 ({match['tier']['label']})",
            f"- **Raw TF-IDF Cosine Similarity:** {match['tfidf_score']}/100 (cosine = {match['cosine_similarity']})",
            f"- **Skill Match Rate:** {match['skill_match_rate']}%",
            f"- **Formula:** {match['score_formula']}",
            "",
            f"### Matched Skills ({len(match['matched_skills'])})",
            ", ".join(match["matched_skills"]) or "None",
            "",
            f"### Missing Skills ({len(match['missing_skills'])})",
            ", ".join(match["missing_skills"]) or "None",
            "",
            "## Recommendations",
        ])
        for rec in match["recommendations"]:
            lines.append(f"- **[{rec['priority']}] {rec['title']}:** {rec['detail']}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Sidebar Navigation & Workspace Status
# ---------------------------------------------------------------------------
def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="cl-brand-box">
                <p class="cl-brand-title">🔍 CareerLens</p>
                <p class="cl-brand-sub">AI-Powered Resume Analyzer &amp; Job Match Assistant</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("NAVIGATION")
        current = st.session_state["current_page"]
        for page_name in NAV_PAGES:
            is_active = page_name == current
            if st.button(
                NAV_LABELS[page_name],
                key=f"nav_btn_{page_name}",
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                if not is_active:
                    st.session_state["current_page"] = page_name
                    st.rerun()

        st.markdown("---")
        st.caption("WORKSPACE STATUS")

        analysis = st.session_state["resume_analysis"]
        match = st.session_state["match_result"]
        practiced = len(st.session_state["practiced_ids"])

        res_dot = "cl-dot-on" if analysis else "cl-dot-off"
        res_txt = f"{len(analysis['skills'])} skills" if analysis else "Not uploaded"
        jd_dot = "cl-dot-on" if match else "cl-dot-off"
        jd_txt = f"{match['overall_score']}/100" if match else "Not matched"

        st.markdown(
            f"""
            <div class="cl-status-card">
                <div class="cl-status-row">
                    <span><span class="{res_dot}"></span>Resume</span>
                    <strong>{esc(res_txt)}</strong>
                </div>
                <div class="cl-status-row">
                    <span><span class="{jd_dot}"></span>Job Match</span>
                    <strong>{esc(jd_txt)}</strong>
                </div>
                <div class="cl-status-row">
                    <span><span class="{'cl-dot-on' if practiced else 'cl-dot-off'}"></span>Prep Done</span>
                    <strong>{practiced} Q(s)</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("")
        if not analysis:
            if st.button("⚡ Load Instant Demo", width="stretch", type="primary"):
                load_sample_workflow("Aarav Sharma — ML Engineer", go_to_page="Dashboard")
                st.rerun()
        else:
            if st.button("🔄 Reset Workspace", width="stretch"):
                for k in ["resume_analysis", "resume_source_label", "upload_error", "jd_text", "jd_input_area", "jd_title", "match_result"]:
                    st.session_state[k] = "" if isinstance(st.session_state[k], str) else None
                st.session_state["last_uploaded_sig"] = None
                st.session_state["practiced_ids"] = set()
                st.session_state["current_page"] = "Home"
                st.rerun()

        st.markdown("---")
        st.caption("100% free & local NLP · No API keys required · Built with Python, Streamlit, Scikit-learn, PyPDF & Plotly.")

    return st.session_state["current_page"]


# ---------------------------------------------------------------------------
# Page 1: Landing Page (Home)
# ---------------------------------------------------------------------------
def render_home_page() -> None:
    total_skills = len(get_all_supported_skills())
    total_questions = sum(len(v) for v in TECHNICAL_QUESTION_BANK.values()) + len(HR_QUESTION_BANK)

    st.markdown(
        f"""
        <div class="cl-hero">
            <div class="cl-hero-pill">CAREERLENS • SMART RESUME INTELLIGENCE</div>
            <h1>Land more interviews with<br/>data-backed resume insights.</h1>
            <p>
                Upload your PDF resume, compare it against any job description using genuine
                <strong>TF-IDF &amp; cosine similarity</strong>, uncover missing skills, and practice
                role-specific technical and HR interview questions — all privately with zero API keys.
            </p>
            <div class="cl-hero-stats">
                <div class="cl-hero-stat">
                    <div class="cl-hero-stat-num">{total_skills}+</div>
                    <div class="cl-hero-stat-lbl">Tracked Tech &amp; Soft Skills</div>
                </div>
                <div class="cl-hero-stat">
                    <div class="cl-hero-stat-num">{total_questions}+</div>
                    <div class="cl-hero-stat-lbl">Structured Interview Questions</div>
                </div>
                <div class="cl-hero-stat">
                    <div class="cl-hero-stat-num">0–100</div>
                    <div class="cl-hero-stat-lbl">Real TF-IDF Match Scoring</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.2, 1.3, 1.5])
    with cta1:
        if st.button("📄 Analyze My Resume", type="primary", width="stretch"):
            navigate_to("Resume Analyzer")
    with cta2:
        if st.button("⚡ Try Sample Demo (ML Role)", width="stretch"):
            load_sample_workflow("Aarav Sharma — ML Engineer", go_to_page="Dashboard")
            st.rerun()
    with cta3:
        if st.button("🎯 Go to Job Matcher", width="stretch"):
            navigate_to("Job Matcher")

    st.markdown("### How CareerLens Works")
    s1, s2, s3 = st.columns(3)
    steps = [
        ("1", "Upload PDF Resume", "Drop in any text-selectable PDF resume. CareerLens validates the file, extracts clean text via PyPDF, and detects skills, education, experience, and contact details."),
        ("2", "Match a Job Description", "Paste a target role description to compute a real Scikit-learn TF-IDF cosine similarity score, keyword overlap, and skill gap analysis from 0 to 100."),
        ("3", "Close Gaps & Prep", "Review prioritized recommendations, interactive Plotly charts, and a personalized Technical + HR interview checklist tailored to your exact skills."),
    ]
    for col, (num, title, desc) in zip([s1, s2, s3], steps):
        with col:
            st.markdown(
                f"""
                <div class="cl-card">
                    <div class="cl-step-num">{num}</div>
                    <h4>{esc(title)}</h4>
                    <p>{esc(desc)}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### Core Platform Features")
    f_cols_top = st.columns(3)
    f_cols_bot = st.columns(3)
    features = [
        ("📄", "Smart PDF Parser", "Robust PyPDF extraction with error handling for corrupted, encrypted, empty, or scanned PDFs."),
        ("🧠", "Skill & Entity Extraction", "Detects programming languages, AI/ML frameworks, web stacks, databases, cloud tools, education, and experience."),
        ("🎯", "TF-IDF Job Matching", "Scikit-learn TF-IDF vectorization with cosine similarity and transparent 40/60 scoring math."),
        ("🧩", "Skill Gap Analysis", "Separates matched, missing, and bonus skills with prioritized, actionable tailoring advice."),
        ("🎤", "Interview Prep Coach", "Dynamic Technical, System Design, and STAR-method HR questions filtered by skill and difficulty."),
        ("📊", "Executive Dashboard", "Interactive Plotly gauges, donuts, stacked bars, TF-IDF charts, and downloadable reports."),
    ]
    for col, (icon, title, desc) in zip(f_cols_top + f_cols_bot, features):
        with col:
            st.markdown(
                f"""
                <div class="cl-card">
                    <div class="cl-feature-icon">{icon}</div>
                    <h4>{esc(title)}</h4>
                    <p>{esc(desc)}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### Try with a Real Sample Resume & Job Description")
    sample_cols = st.columns(3)
    for col, (sample_name, meta) in zip(sample_cols, SAMPLE_RESUMES.items()):
        with col:
            st.markdown(
                f"""
                <div class="cl-sample-card">
                    <h4>{esc(sample_name.split('—')[0].strip())}</h4>
                    <p style="margin-bottom:0.35rem;"><strong>{esc(meta['role'])}</strong></p>
                    <p>Matches against: {esc(meta['suggested_jd'])}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Load {sample_name.split()[0]}'s Profile", key=f"home_sample_{meta['file_name']}", width="stretch"):
                load_sample_workflow(sample_name, go_to_page="Dashboard")
                st.rerun()


# ---------------------------------------------------------------------------
# Page 2: Resume Upload & Analysis
# ---------------------------------------------------------------------------
def render_resume_analyzer_page() -> None:
    render_page_header(
        "Resume Upload & Analyzer",
        "Upload a PDF resume (or load a sample PDF) to extract skills, education, experience, keywords, and run a quality audit.",
    )

    col_upload, col_sample = st.columns([1.45, 1])

    with col_upload:
        st.markdown("#### Upload Your PDF Resume")
        uploaded = st.file_uploader(
            "Choose a PDF file (max 10 MB)",
            type=None,
            help="Upload a text-selectable .pdf resume exported from Word, Google Docs, or LaTeX.",
            key="resume_pdf_uploader",
        )
        if uploaded is not None:
            file_signature = f"{uploaded.name}_{uploaded.size}"
            if st.session_state.get("last_uploaded_sig") != file_signature:
                result = extract_text_from_pdf(uploaded, file_name=uploaded.name)
                st.session_state["last_uploaded_sig"] = file_signature
                if result.success:
                    analysis = analyze_resume(
                        text=result.text,
                        num_pages=result.num_pages,
                        file_name=result.file_name,
                    )
                    analysis["warnings"] = result.warnings
                    st.session_state["resume_analysis"] = analysis
                    st.session_state["resume_source_label"] = f"Uploaded: {result.file_name}"
                    st.session_state["upload_error"] = ""
                    # Refresh job match automatically if user already pasted a JD.
                    if st.session_state["jd_text"].strip():
                        st.session_state["match_result"] = match_resume_to_job(analysis, st.session_state["jd_text"])
                    else:
                        st.session_state["match_result"] = None
                    st.success(f"Successfully parsed **{result.file_name}** ({result.num_pages} page(s), {result.word_count} words).")
                else:
                    st.session_state["upload_error"] = result.error_message
        elif st.session_state.get("last_uploaded_sig") is not None:
            # Clear stale signature/error when the user removes the file from the uploader
            # so re-uploading a fixed PDF with the same filename/size triggers re-parsing.
            st.session_state["last_uploaded_sig"] = None
            st.session_state["upload_error"] = ""

        if st.session_state["upload_error"]:
            st.error(f"**Resume Upload Error:** {st.session_state['upload_error']}")

    with col_sample:
        st.markdown("#### Or Test with a Sample PDF")
        chosen_sample = st.selectbox("Select sample candidate", list(SAMPLE_RESUMES.keys()))
        sample_bytes, sample_fname = load_sample_pdf_bytes(chosen_sample)
        sc1, sc2 = st.columns(2)
        with sc1:
            if st.button("Load & Analyze", type="primary", width="stretch", key="btn_load_sample_pdf"):
                result = extract_text_from_pdf(sample_bytes, file_name=sample_fname)
                if result.success:
                    analysis = analyze_resume(result.text, result.num_pages, result.file_name)
                    analysis["warnings"] = result.warnings
                    st.session_state["resume_analysis"] = analysis
                    st.session_state["resume_source_label"] = f"Sample PDF: {chosen_sample}"
                    st.session_state["upload_error"] = ""
                    if st.session_state["jd_text"].strip():
                        st.session_state["match_result"] = match_resume_to_job(analysis, st.session_state["jd_text"])
                    else:
                        st.session_state["match_result"] = None
                    st.rerun()
                else:
                    st.error(result.error_message)
        with sc2:
            st.download_button(
                "Download PDF",
                data=sample_bytes,
                file_name=sample_fname,
                mime="application/pdf",
                width="stretch",
            )
        st.caption(f"Role: {SAMPLE_RESUMES[chosen_sample]['role']}")

    analysis = st.session_state["resume_analysis"]
    if not analysis:
        st.info("👆 Upload a PDF resume above or click **Load & Analyze** on a sample PDF to view your structured analysis.")
        return

    for warn in analysis.get("warnings", []):
        st.warning(warn)

    st.markdown(f"**Active Resume:** `{st.session_state['resume_source_label']}`")

    # KPI Summary Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Skills Detected", str(len(analysis["skills"])), f"Across {len(analysis['skills_by_category'])} categories", "blue")
    with k2:
        exp_yrs = analysis["experience"]["estimated_years"]
        render_kpi_card("Est. Experience", f"{exp_yrs} yrs" if exp_yrs else "Entry / New", f"{len(analysis['experience']['roles'])} role title(s) detected", "purple")
    with k3:
        q = analysis["quality"]
        render_kpi_card("Quality Audit", f"{q['score']}/100", f"{q['passed']}/{q['total']} checks passed", "green" if q["score"] >= 75 else "indigo")
    with k4:
        render_kpi_card("Resume Length", f"{analysis['word_count']} words", f"{analysis['num_pages']} page(s) · {analysis['char_count']:,} chars", "blue")

    # Contact Strip (3 + 2 layout keeps emails and profile URLs on one readable line)
    contact = analysis["contact"]
    row1_cols = st.columns([1.05, 1.45, 1.1])
    row1_fields = [
        ("Candidate", contact.get("name") or "Not detected"),
        ("Email", contact.get("email") or "Not found"),
        ("Phone", contact.get("phone") or "Not found"),
    ]
    for col, (lbl, val) in zip(row1_cols, row1_fields):
        with col:
            st.markdown(
                f"""
                <div class="cl-contact-card" style="min-height:72px;">
                    <div class="cl-kpi-label" style="margin-bottom:0.2rem;">{esc(lbl)}</div>
                    <div class="cl-contact-value">{esc(val)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    row2_cols = st.columns(2)
    row2_fields = [
        ("LinkedIn", contact.get("linkedin") or "Not found"),
        ("GitHub", contact.get("github") or "Not found"),
    ]
    for col, (lbl, val) in zip(row2_cols, row2_fields):
        with col:
            st.markdown(
                f"""
                <div class="cl-contact-card" style="min-height:72px;">
                    <div class="cl-kpi-label" style="margin-bottom:0.2rem;">{esc(lbl)}</div>
                    <div class="cl-contact-value">{esc(val)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    tab_skills, tab_exp, tab_kw, tab_audit, tab_raw = st.tabs([
        "🧩 Skills & Categories",
        "💼 Experience & Education",
        "🔑 Top Keywords",
        "✅ Quality Audit",
        "📃 Extracted Text",
    ])

    with tab_skills:
        sk_left, sk_right = st.columns([1.3, 1])
        with sk_left:
            if not analysis["skills_by_category"]:
                st.warning("No recognized skills were detected. Make sure your PDF lists technical and role-related skills clearly.")
            for category, items in analysis["skills_by_category"].items():
                tone = "purple" if "AI" in category or "Data" in category else "blue"
                st.markdown(f"**{category}** ({len(items)})")
                render_skill_chips(items, tone=tone)
                st.markdown("")
        with sk_right:
            if analysis["skills_by_category"]:
                cat_counts_df = pd.DataFrame(
                    [{"Category": k, "Skills": len(v)} for k, v in analysis["skills_by_category"].items()]
                ).sort_values("Skills", ascending=True)
                fig = px.bar(
                    cat_counts_df,
                    x="Skills",
                    y="Category",
                    orientation="h",
                    title="Detected Skills by Category",
                    color="Skills",
                    color_continuous_scale=["#60A5FA", "#2563EB", "#7C3AED"],
                )
                fig.update_layout(
                    height=330,
                    showlegend=False,
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(248,250,252,0.7)",
                    margin=dict(l=10, r=20, t=44, b=16),
                )
                st.plotly_chart(fig, width="stretch")

    with tab_exp:
        ex_col, ed_col = st.columns(2)
        with ex_col:
            st.markdown("#### Work Experience Signals")
            exp = analysis["experience"]
            st.write(f"**Estimated Experience:** `{exp['estimated_years']} years`")
            if exp["roles"]:
                st.markdown("**Detected Roles / Titles:**")
                render_skill_chips(exp["roles"], tone="purple")
            if exp["date_ranges"]:
                st.markdown("**Detected Date Ranges:**")
                for dr in exp["date_ranges"]:
                    st.markdown(f"- {dr}")
            if exp["highlights"]:
                st.markdown("**Top Impact Highlights:**")
                for hl in exp["highlights"]:
                    st.markdown(f"- {hl}")
            if not exp["roles"] and not exp["date_ranges"]:
                st.info("No explicit job dates or standard titles found. Include clear role titles and `Month YYYY – Month YYYY` date ranges.")

        with ed_col:
            st.markdown("#### Education")
            edu = analysis["education"]
            if edu:
                edu_df = pd.DataFrame([
                    {
                        "Degree": e["degree"],
                        "Institution": e["institution"],
                        "Year": e["year"],
                        "GPA / %": e["score"],
                    }
                    for e in edu
                ])
                st.dataframe(edu_df, width="stretch", hide_index=True)
            else:
                st.info("No standard degree pattern detected (e.g., B.Tech, B.S., M.S., MBA, Ph.D.).")

            st.markdown("#### Resume Sections Found")
            sec_chips = [name for name, found in analysis["quality"]["sections"].items() if found]
            miss_secs = [name for name, found in analysis["quality"]["sections"].items() if not found]
            if sec_chips:
                render_skill_chips(sec_chips, tone="green")
            if miss_secs:
                st.caption(f"Not clearly labeled: {', '.join(miss_secs)}")

    with tab_kw:
        kw_list = analysis["keywords"]
        if kw_list:
            kw_df = pd.DataFrame(kw_list, columns=["Keyword", "Frequency"])
            kc1, kc2 = st.columns([1.3, 1])
            with kc1:
                fig_kw = px.bar(
                    kw_df.head(15).iloc[::-1],
                    x="Frequency",
                    y="Keyword",
                    orientation="h",
                    title="Top 15 Resume Keywords (Frequency)",
                    color="Frequency",
                    color_continuous_scale=["#93C5FD", "#2563EB", "#6D28D9"],
                )
                fig_kw.update_layout(
                    height=380,
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(248,250,252,0.7)",
                    margin=dict(l=10, r=20, t=44, b=16),
                )
                st.plotly_chart(fig_kw, width="stretch")
            with kc2:
                st.dataframe(kw_df, width="stretch", hide_index=True, height=380)
        else:
            st.info("Not enough text to extract keywords.")

    with tab_audit:
        q = analysis["quality"]
        st.progress(q["score"] / 100, text=f"Overall Resume Quality Audit: {q['score']}/100 ({q['passed']} of {q['total']} checks passed)")
        for item in q["checks"]:
            icon = "✓" if item["passed"] else "✗"
            cls = "cl-audit-pass" if item["passed"] else "cl-audit-fail"
            st.markdown(
                f"""
                <div class="cl-audit-row">
                    <span class="{cls}">{icon}</span>
                    <div>
                        <strong style="color:#0F172A;">{esc(item['check'])}</strong><br/>
                        <span style="font-size:0.84rem; color:#475569;">{esc(item['detail'])}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_raw:
        st.text_area("Extracted Resume Text", value=analysis["raw_text"], height=320, disabled=True)
        st.download_button(
            "Download Extracted Text (.txt)",
            data=analysis["raw_text"],
            file_name=f"{analysis['file_name'].rsplit('.', 1)[0]}_extracted.txt",
            mime="text/plain",
        )

    st.markdown("---")
    nav_c1, nav_c2 = st.columns([1, 1])
    with nav_c1:
        if st.button("Next: Compare with a Job Description →", type="primary", width="stretch"):
            navigate_to("Job Matcher")
    with nav_c2:
        if st.button("Practice Interview Questions →", width="stretch"):
            navigate_to("Interview Prep")


# ---------------------------------------------------------------------------
# Page 3: Job Matching & Skill Gap Analysis
# ---------------------------------------------------------------------------
def render_job_matcher_page() -> None:
    render_page_header(
        "Job Matcher & Skill Gap Analysis",
        "Compare your resume against any job description using Scikit-learn TF-IDF vectorization and cosine similarity.",
    )

    analysis = st.session_state["resume_analysis"]
    if not analysis:
        st.warning("No resume loaded yet. Upload your PDF resume first or launch a sample profile.")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("📄 Go to Resume Analyzer", type="primary", width="stretch"):
                navigate_to("Resume Analyzer")
        with b2:
            if st.button("⚡ Load Sample ML Resume + JD", width="stretch"):
                load_sample_workflow("Aarav Sharma — ML Engineer", go_to_page="Job Matcher")
                st.rerun()
        return

    st.markdown(f"**Active Resume:** `{st.session_state['resume_source_label']}` ({len(analysis['skills'])} skills detected)")

    def _apply_preset_jd() -> None:
        chosen = st.session_state.get("preset_jd_selector", "")
        if chosen in SAMPLE_JOB_DESCRIPTIONS:
            jd_val = SAMPLE_JOB_DESCRIPTIONS[chosen]
            st.session_state["jd_text"] = jd_val
            st.session_state["jd_title"] = chosen
            st.session_state["jd_input_area"] = jd_val
            st.session_state["match_result"] = match_resume_to_job(analysis, jd_val)

    def _clear_jd() -> None:
        st.session_state["jd_text"] = ""
        st.session_state["jd_input_area"] = ""
        st.session_state["jd_title"] = ""
        st.session_state["match_result"] = None

    # Quick sample JD loader
    jd_col1, jd_col2 = st.columns([2, 1])
    with jd_col1:
        preset = st.selectbox(
            "Optional: Load a sample job description",
            options=["— Paste your own —"] + list(SAMPLE_JOB_DESCRIPTIONS.keys()),
            key="preset_jd_selector",
        )
    with jd_col2:
        st.markdown("<div style='height:1.72rem'></div>", unsafe_allow_html=True)
        st.button(
            "Load Selected Sample JD",
            width="stretch",
            disabled=(preset == "— Paste your own —"),
            on_click=_apply_preset_jd,
        )

    jd_text = st.text_area(
        "Paste the Job Description below",
        height=230,
        placeholder="Paste the full job description including responsibilities, required skills, and qualifications...",
        key="jd_input_area",
    )

    run_col, clear_col = st.columns([1.4, 0.6])
    with run_col:
        analyze_clicked = st.button("🎯 Run Job Match & Gap Analysis", type="primary", width="stretch")
    with clear_col:
        st.button("Clear Job Description", width="stretch", on_click=_clear_jd)

    if analyze_clicked:
        cleaned_jd = jd_text.strip()
        if not cleaned_jd:
            st.error("Please paste a job description (or load a sample job description) before running the match.")
        elif len(cleaned_jd) < 30 or len(cleaned_jd.split()) < 6:
            st.error("The job description is too short for meaningful TF-IDF analysis. Please paste at least a full role summary or requirements list (30+ characters).")
        else:
            st.session_state["jd_text"] = cleaned_jd
            st.session_state["match_result"] = match_resume_to_job(analysis, cleaned_jd)
            st.success("Job match and skill gap analysis complete!")

    match = st.session_state["match_result"]
    if not match:
        st.info("Paste a job description and click **Run Job Match & Gap Analysis** to calculate your 0–100 score.")
        return

    st.markdown("---")
    top_left, top_right = st.columns([1, 1.8])
    with top_left:
        st.plotly_chart(make_match_gauge(match["overall_score"]), width="stretch")
        st.markdown(
            f"<div style='text-align:center; margin-top:-0.5rem;'>"
            f"<strong style='color:{match['tier']['color']}; font-size:1.05rem;'>{esc(match['tier']['label'])}</strong><br/>"
            f"<span style='color:#475569; font-size:0.86rem;'>{esc(match['tier']['summary'])}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with top_right:
        m1, m2 = st.columns(2)
        with m1:
            render_kpi_card("TF-IDF Cosine Similarity", f"{match['tfidf_score']}/100", f"Raw cosine similarity: {match['cosine_similarity']:.4f}", "purple")
            render_kpi_card("Matched Skills", str(len(match["matched_skills"])), f"Out of {len(match['jd_skills'])} detected JD skills", "green")
        with m2:
            render_kpi_card("Skill Match Rate", f"{match['skill_match_rate']}%", "JD required skills found in resume", "blue")
            render_kpi_card("Missing Skills", str(len(match["missing_skills"])), "Skills mentioned in JD but missing", "red" if match["missing_skills"] else "green")
        st.caption(f"Scoring formula: {match['score_formula']}")

    # Skill Gap Panels
    st.markdown("### Skill Gap Breakdown")
    g1, g2, g3 = st.columns(3)
    with g1:
        st.markdown(f"#### ✅ Matched Skills ({len(match['matched_skills'])})")
        render_skill_chips(match["matched_skills"], tone="green", empty_text="No overlapping taxonomy skills found.")
    with g2:
        st.markdown(f"#### ❌ Missing Skills ({len(match['missing_skills'])})")
        render_skill_chips(match["missing_skills"], tone="red", empty_text="No missing skills detected — great coverage!")
    with g3:
        st.markdown(f"#### ⭐ Bonus Resume Skills ({len(match['bonus_skills'])})")
        render_skill_chips(match["bonus_skills"], tone="blue", empty_text="No extra skills beyond this JD.")

    # Actionable Recommendations
    st.markdown("### Actionable Recommendations")
    for rec in match["recommendations"]:
        prio = rec["priority"].lower()
        st.markdown(
            f"""
            <div class="cl-rec-card cl-rec-{prio}">
                <span class="cl-priority-tag cl-tag-{prio}">{esc(rec['priority'])} Priority</span>
                <div style="font-weight:700; color:#0F172A; margin-bottom:0.2rem;">{esc(rec['title'])}</div>
                <div style="font-size:0.9rem; color:#475569; line-height:1.5;">{esc(rec['detail'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # TF-IDF Keyword Chart + Table
    st.markdown("### TF-IDF Keyword & Term Alignment")
    c_chart, c_terms = st.columns([1.4, 1])
    with c_chart:
        if not match["term_comparison_df"].empty:
            st.plotly_chart(make_tfidf_comparison_chart(match["term_comparison_df"]), width="stretch")
        else:
            st.info("Not enough overlapping terms to plot.")
    with c_terms:
        st.markdown("**Top Shared Weighted Terms**")
        render_skill_chips(match["shared_terms"][:12], tone="green", empty_text="None yet")
        st.markdown("")
        st.markdown("**High-Weight JD Terms Missing in Resume**")
        render_skill_chips(match["missing_terms"][:12], tone="red", empty_text="None — great coverage!")

    # Downloads
    st.markdown("### Export Gap Analysis")
    dl1, dl2, dl3 = st.columns(3)
    skills_export_rows = (
        [{"Skill": s, "Category": get_skill_category(s), "Status": "Matched"} for s in match["matched_skills"]]
        + [{"Skill": s, "Category": get_skill_category(s), "Status": "Missing"} for s in match["missing_skills"]]
        + [{"Skill": s, "Category": get_skill_category(s), "Status": "Bonus (Resume Only)"} for s in match["bonus_skills"]]
    )
    csv_bytes = pd.DataFrame(skills_export_rows).to_csv(index=False).encode("utf-8")
    md_report = build_markdown_report(analysis, match)

    with dl1:
        st.download_button("📥 Download Skills CSV", data=csv_bytes, file_name="careerlens_skill_gap.csv", mime="text/csv", width="stretch")
    with dl2:
        st.download_button("📝 Download Report (.md)", data=md_report, file_name="careerlens_match_report.md", mime="text/markdown", width="stretch")
    with dl3:
        if st.button("🎤 Prepare for Interview →", type="primary", width="stretch"):
            navigate_to("Interview Prep")


# ---------------------------------------------------------------------------
# Page 4: Interview Preparation
# ---------------------------------------------------------------------------
def render_interview_prep_page() -> None:
    render_page_header(
        "Personalized Interview Preparation",
        "Practice structured Technical, System Design, and HR questions dynamically generated from your detected skills and skill gaps.",
    )

    analysis = st.session_state["resume_analysis"]
    match = st.session_state["match_result"]

    if not analysis:
        st.warning("Upload a resume first so CareerLens can tailor questions to your real skills.")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("📄 Go to Resume Analyzer", type="primary", width="stretch"):
                navigate_to("Resume Analyzer")
        with b2:
            if st.button("⚡ Load Sample Profile", width="stretch"):
                load_sample_workflow("Priya Nair — Full Stack Developer", go_to_page="Interview Prep")
                st.rerun()
        return

    missing_skills = match["missing_skills"] if match else []
    all_questions = generate_interview_questions(
        detected_skills=analysis["skills"],
        missing_skills=missing_skills,
        include_hr=True,
        max_per_skill=2,
    )

    if not all_questions:
        st.info("No questions matched. Add recognizable skills to your resume and try again.")
        return

    # Progress tracker
    practiced_set = st.session_state["practiced_ids"]
    valid_ids = {q["id"] for q in all_questions}
    done_count = len(practiced_set.intersection(valid_ids))
    pct_done = round((done_count / len(all_questions)) * 100)

    pk1, pk2, pk3, pk4 = st.columns(4)
    with pk1:
        render_kpi_card("Total Questions", str(len(all_questions)), "Tailored to your profile", "blue")
    with pk2:
        render_kpi_card("Skill Questions", str(sum(1 for q in all_questions if q["source"] == "Detected Skill")), "From resume skills", "purple")
    with pk3:
        render_kpi_card("Gap Focus", str(sum(1 for q in all_questions if q["source"] == "Missing Skill Gap")), "From missing JD skills", "red" if missing_skills else "indigo")
    with pk4:
        render_kpi_card("Practiced", f"{done_count}/{len(all_questions)}", f"{pct_done}% interview ready", "green")

    st.progress(done_count / len(all_questions), text=f"Interview Practice Progress: {pct_done}% ({done_count} of {len(all_questions)} completed)")

    # Filters
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        cat_filter = st.selectbox("Category", ["All", "Technical", "System Design", "Behavioral & HR"])
    with f2:
        diff_filter = st.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"])
    with f3:
        src_filter = st.selectbox("Source", ["All", "Detected Skill", "Missing Skill Gap", "Core HR"])
    with f4:
        search_q = st.text_input("Search skill or keyword", placeholder="e.g., SQL, React, STAR...")

    filtered = [
        q for q in all_questions
        if (cat_filter == "All" or q["category"] == cat_filter)
        and (diff_filter == "All" or q["difficulty"] == diff_filter)
        and (src_filter == "All" or q["source"] == src_filter)
        and (not search_q.strip() or search_q.lower() in q["question"].lower() or search_q.lower() in q["skill"].lower() or search_q.lower() in q["tip"].lower())
    ]

    act1, act2 = st.columns([2, 1])
    with act1:
        st.caption(f"Showing **{len(filtered)}** of {len(all_questions)} personalized questions.")
    with act2:
        csv_q = pd.DataFrame(filtered).to_csv(index=False).encode("utf-8")
        st.download_button("📥 Export Filtered Questions (.csv)", data=csv_q, file_name="careerlens_interview_prep.csv", mime="text/csv", width="stretch")

    if not filtered:
        st.info("No questions match your current filters. Clear the search box or switch filters to **All**.")
        return

    for q in filtered:
        is_done = q["id"] in practiced_set
        status_prefix = "✅ " if is_done else ""
        header = f"{status_prefix}[{q['difficulty']}] {q['skill']} — {q['question']}"
        with st.expander(header, expanded=False):
            diff_tone = "green" if q["difficulty"] == "Easy" else "purple" if q["difficulty"] == "Medium" else "red"
            src_tone = "red" if q["source"] == "Missing Skill Gap" else "blue" if q["source"] == "Detected Skill" else "slate"
            st.markdown(
                f"""
                <div class="cl-q-meta">
                    <span class="cl-chip cl-chip-{diff_tone}">{esc(q['difficulty'])}</span>
                    <span class="cl-chip cl-chip-purple">{esc(q['category'])}</span>
                    <span class="cl-chip cl-chip-{src_tone}">{esc(q['source'])}</span>
                    <span class="cl-chip cl-chip-slate">{esc(q['skill'])}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(f"**Question:** {q['question']}")
            st.info(f"**Coaching Tip & Key Talking Points:** {q['tip']}")
            checked = st.checkbox("Mark as practiced", value=is_done, key=f"prac_{q['id']}")
            if checked and not is_done:
                st.session_state["practiced_ids"].add(q["id"])
                st.rerun()
            elif not checked and is_done:
                st.session_state["practiced_ids"].discard(q["id"])
                st.rerun()


# ---------------------------------------------------------------------------
# Page 5: Executive Dashboard
# ---------------------------------------------------------------------------
def render_dashboard_page() -> None:
    render_page_header(
        "CareerLens Analytics Dashboard",
        "Unified visual overview of your resume health, TF-IDF job match score, skill gaps, and interview readiness.",
    )

    analysis = st.session_state["resume_analysis"]
    match = st.session_state["match_result"]

    if not analysis:
        st.info("Your dashboard lights up once you analyze a resume. Upload a PDF or test one of our instant demos below.")
        d1, d2, d3 = st.columns(3)
        with d1:
            if st.button("📄 Upload Resume", type="primary", width="stretch"):
                navigate_to("Resume Analyzer")
        with d2:
            if st.button("⚡ Demo: ML Engineer", width="stretch"):
                load_sample_workflow("Aarav Sharma — ML Engineer", go_to_page="Dashboard")
                st.rerun()
        with d3:
            if st.button("⚡ Demo: Full Stack Dev", width="stretch"):
                load_sample_workflow("Priya Nair — Full Stack Developer", go_to_page="Dashboard")
                st.rerun()
        return

    # Top KPI Strip
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        val = f"{match['overall_score']}/100" if match else "—"
        sub = match["tier"]["label"] if match else "Run Job Matcher"
        render_kpi_card("Match Score", val, sub, "blue")
    with k2:
        val = f"{match['tfidf_score']}/100" if match else "—"
        sub = f"Cosine: {match['cosine_similarity']:.3f}" if match else "TF-IDF pending"
        render_kpi_card("TF-IDF Score", val, sub, "purple")
    with k3:
        render_kpi_card("Skills Found", str(len(analysis["skills"])), f"{len(analysis['skills_by_category'])} categories", "green")
    with k4:
        miss = str(len(match["missing_skills"])) if match else "—"
        sub = "JD skill gaps" if match else "Compare a JD"
        render_kpi_card("Missing Skills", miss, sub, "red" if (match and match["missing_skills"]) else "indigo")
    with k5:
        q_score = analysis["quality"]["score"]
        render_kpi_card("Resume Quality", f"{q_score}/100", f"{analysis['quality']['passed']}/{analysis['quality']['total']} checks", "indigo")

    # Charts Row 1
    if match:
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            st.plotly_chart(make_match_gauge(match["overall_score"], "Overall Match Score (0–100)"), width="stretch")
        with r1c2:
            st.plotly_chart(
                make_skill_donut(
                    matched=len(match["matched_skills"]),
                    missing=len(match["missing_skills"]),
                    bonus=len(match["bonus_skills"]),
                ),
                width="stretch",
            )

        # Charts Row 2
        r2c1, r2c2 = st.columns(2)
        with r2c1:
            st.plotly_chart(make_category_bar(match["category_df"]), width="stretch")
        with r2c2:
            st.plotly_chart(make_tfidf_comparison_chart(match["term_comparison_df"]), width="stretch")

        # Bottom summary panels
        b1, b2 = st.columns([1.15, 1])
        with b1:
            st.markdown("#### Priority Missing Skills")
            render_skill_chips(match["missing_skills"], tone="red", empty_text="Zero missing skills detected!")
            st.markdown("")
            st.markdown("#### Top Matched Strengths")
            render_skill_chips(match["matched_skills"], tone="green", empty_text="No matches yet.")
        with b2:
            st.markdown("#### Recommended Next Steps")
            for rec in match["recommendations"][:3]:
                prio = rec["priority"].lower()
                st.markdown(
                    f"""
                    <div class="cl-rec-card cl-rec-{prio}" style="padding:0.75rem 0.95rem;">
                        <span class="cl-priority-tag cl-tag-{prio}">{esc(rec['priority'])}</span>
                        <div style="font-weight:700; font-size:0.9rem; color:#0F172A;">{esc(rec['title'])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.warning("Resume analyzed! Now paste a job description in **Job Matcher** to unlock match score gauges, gap charts, and TF-IDF comparisons.")
        if st.button("🎯 Go to Job Matcher", type="primary"):
            navigate_to("Job Matcher")
        if analysis["skills_by_category"]:
            cat_df = pd.DataFrame(
                [{"Category": k, "Detected Skills": len(v)} for k, v in analysis["skills_by_category"].items()]
            ).sort_values("Detected Skills", ascending=True)
            fig = px.bar(
                cat_df,
                x="Detected Skills",
                y="Category",
                orientation="h",
                title="Resume Skills by Category",
                color="Detected Skills",
                color_continuous_scale=["#93C5FD", "#2563EB", "#7C3AED"],
            )
            fig.update_layout(height=340, coloraxis_showscale=False, paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, width="stretch")

    st.markdown("---")
    ex1, ex2, ex3 = st.columns(3)
    with ex1:
        report_md = build_markdown_report(analysis, match)
        st.download_button("📝 Download Full Report (.md)", data=report_md, file_name="careerlens_executive_report.md", mime="text/markdown", width="stretch")
    with ex2:
        if st.button("🎤 Open Interview Prep", width="stretch"):
            navigate_to("Interview Prep")
    with ex3:
        if st.button("📄 Update Resume / JD", width="stretch"):
            navigate_to("Job Matcher")


# ---------------------------------------------------------------------------
# App Router
# ---------------------------------------------------------------------------
def main() -> None:
    init_session_state()
    page = render_sidebar()

    if page == "Home":
        render_home_page()
    elif page == "Resume Analyzer":
        render_resume_analyzer_page()
    elif page == "Job Matcher":
        render_job_matcher_page()
    elif page == "Interview Prep":
        render_interview_prep_page()
    elif page == "Dashboard":
        render_dashboard_page()

    st.markdown(
        '<div class="cl-footer">CareerLens – AI-Powered Resume Analyzer &amp; Job Match Assistant · '
        'Built with Python, Streamlit, Scikit-learn, Pandas, PyPDF &amp; Plotly · Zero API keys required.</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
