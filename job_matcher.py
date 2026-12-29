"""
job_matcher.py
--------------
Compares a resume against a job description using Scikit-learn's
TF-IDF Vectorizer and Cosine Similarity, performs skill gap analysis,
and produces actionable improvement recommendations.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from resume_processor import STOPWORDS
from skill_extractor import (
    SKILL_TAXONOMY,
    extract_skills,
    flatten_skills,
    get_skill_category,
)


def _preprocess_for_tfidf(text: str) -> str:
    """
    Normalize text for TF-IDF comparison while preserving technical tokens
    like c++, c#, node.js, ci/cd, and scikit-learn.
    """
    cleaned = text.lower()
    cleaned = re.sub(r"\bc\+\+\b", "cplusplus", cleaned)
    cleaned = re.sub(r"\bc#\b", "csharp", cleaned)
    cleaned = re.sub(r"\bci/cd\b", "cicd", cleaned)
    cleaned = re.sub(r"\bnode\.js\b", "nodejs", cleaned)
    cleaned = re.sub(r"\breact\.js\b", "reactjs", cleaned)
    cleaned = re.sub(r"\bnext\.js\b", "nextjs", cleaned)
    cleaned = re.sub(r"\bvue\.js\b", "vuejs", cleaned)
    cleaned = re.sub(r"\bscikit-learn\b", "scikitlearn", cleaned)
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _restore_token(token: str) -> str:
    """Restore normalized technical tokens for human-readable display."""
    mapping = {
        "cplusplus": "c++",
        "csharp": "c#",
        "cicd": "ci/cd",
        "nodejs": "node.js",
        "reactjs": "react.js",
        "nextjs": "next.js",
        "vuejs": "vue.js",
        "scikitlearn": "scikit-learn",
    }
    for key, val in mapping.items():
        token = re.sub(rf"\b{key}\b", val, token)
    return token


def compute_tfidf_similarity(resume_text: str, jd_text: str) -> Dict[str, Any]:
    """
    Compute TF-IDF cosine similarity between resume text and job description.

    Uses unigrams with sublinear TF scaling and English stopword removal
    for cleaner, sharper resume-to-JD similarity comparison.
    Returns raw cosine similarity score (0–100) plus top aligned and
    missing weighted terms from the job description.
    """
    res_clean = _preprocess_for_tfidf(resume_text)
    jd_clean = _preprocess_for_tfidf(jd_text)

    if not res_clean or not jd_clean:
        return {
            "cosine_similarity": 0.0,
            "tfidf_score": 0.0,
            "shared_terms": [],
            "missing_terms": [],
            "term_comparison_df": pd.DataFrame(columns=["Term", "Resume TF-IDF", "Job Description TF-IDF"]),
        }

    # Unigram TF-IDF avoids inflating the denominator with rare boilerplate bigrams.
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 1),
        stop_words="english",
        sublinear_tf=True,
        min_df=1,
        max_features=2500,
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9]{1,}\b",
    )

    try:
        tfidf_matrix = vectorizer.fit_transform([res_clean, jd_clean])
    except ValueError:
        return {
            "cosine_similarity": 0.0,
            "tfidf_score": 0.0,
            "shared_terms": [],
            "missing_terms": [],
            "term_comparison_df": pd.DataFrame(columns=["Term", "Resume TF-IDF", "Job Description TF-IDF"]),
        }

    sim_value = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    sim_value = max(0.0, min(1.0, sim_value))

    feature_names = vectorizer.get_feature_names_out()
    res_vec = tfidf_matrix[0].toarray().flatten()
    jd_vec = tfidf_matrix[1].toarray().flatten()

    rows = []
    shared_terms = []
    missing_terms = []

    for term, r_weight, j_weight in zip(feature_names, res_vec, jd_vec):
        # Filter noisy generic words for cleaner charts and insights.
        if term in STOPWORDS:
            continue
        if j_weight > 0:
            readable = _restore_token(term)
            rows.append({
                "Term": readable,
                "Resume TF-IDF": round(float(r_weight), 4),
                "Job Description TF-IDF": round(float(j_weight), 4),
            })
            if r_weight > 0:
                shared_terms.append((readable, round(float(r_weight * j_weight), 4)))
            else:
                missing_terms.append((readable, round(float(j_weight), 4)))

    shared_terms.sort(key=lambda item: item[1], reverse=True)
    missing_terms.sort(key=lambda item: item[1], reverse=True)

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values("Job Description TF-IDF", ascending=False).head(15).reset_index(drop=True)

    return {
        "cosine_similarity": round(sim_value, 4),
        "tfidf_score": round(sim_value * 100.0, 1),
        "shared_terms": [t for t, _ in shared_terms[:18]],
        "missing_terms": [t for t, _ in missing_terms[:18]],
        "term_comparison_df": df,
    }


def _score_label(score: float) -> Dict[str, str]:
    """Map numeric match score to a human-readable fit tier and badge color."""
    if score >= 80:
        return {"label": "Excellent Match", "color": "#059669", "summary": "Your resume strongly aligns with this role."}
    if score >= 65:
        return {"label": "Strong Match", "color": "#2563EB", "summary": "Good fit with a few targeted improvements left."}
    if score >= 45:
        return {"label": "Moderate Match", "color": "#7C3AED", "summary": "Partial alignment — close the skill gaps to stand out."}
    return {"label": "Needs Tailoring", "color": "#DC2626", "summary": "Significant gaps detected between your resume and this role."}


def generate_recommendations(
    overall_score: float,
    tfidf_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    resume_analysis: Dict[str, Any],
    missing_terms: List[str],
) -> List[Dict[str, str]]:
    """
    Generate concrete, prioritized recommendations based strictly on the
    real analysis results (missing skills, TF-IDF gaps, and resume audit).
    """
    recs: List[Dict[str, str]] = []

    if missing_skills:
        top_missing = missing_skills[:6]
        cats = sorted({get_skill_category(s) for s in top_missing})
        recs.append({
            "priority": "High",
            "title": f"Bridge {len(missing_skills)} missing skill gap(s)",
            "detail": (
                f"The job description mentions {', '.join(top_missing)}"
                + (f" (and {len(missing_skills) - 6} more)" if len(missing_skills) > 6 else "")
                + f" across {', '.join(cats)}. If you have experience with these, add them explicitly to your Skills section and project bullets. "
                "Otherwise, build a focused mini-project or complete a quick tutorial before applying."
            ),
        })

    if tfidf_score < 35:
        sample_terms = [t for t in missing_terms[:6] if len(t) > 2]
        term_note = f" Terms worth mirroring include: {', '.join(sample_terms)}." if sample_terms else ""
        recs.append({
            "priority": "High",
            "title": "Mirror the job description's terminology",
            "detail": (
                f"Your raw TF-IDF text similarity is {tfidf_score:.1f}/100. "
                "Tailor your summary and bullet phrasing to naturally match the employer's exact domain terms and role responsibilities."
                + term_note
            ),
        })
    elif tfidf_score < 55:
        sample_terms = [t for t in missing_terms[:5] if len(t) > 2]
        term_note = f" Consider weaving in: {', '.join(sample_terms)}." if sample_terms else ""
        recs.append({
            "priority": "Medium",
            "title": "Strengthen keyword alignment",
            "detail": (
                f"Your TF-IDF similarity is solid ({tfidf_score:.1f}/100), and adding a few more role-specific phrases "
                "can improve ATS ranking." + term_note
            ),
        })

    quality = resume_analysis.get("quality", {})
    if quality.get("quantified_count", 0) < 3:
        recs.append({
            "priority": "High",
            "title": "Quantify achievements with numbers",
            "detail": (
                "Your resume contains fewer than 3 measurable metrics. Replace vague bullets with outcomes "
                "(e.g., 'Reduced API latency by 42%' or 'Trained model achieving 91% F1-score on 50K records')."
            ),
        })

    if len(quality.get("action_verbs", [])) < 5:
        recs.append({
            "priority": "Medium",
            "title": "Use stronger action verbs",
            "detail": (
                "Lead each experience bullet with a strong verb such as Engineered, Optimized, Automated, "
                "Deployed, Spearheaded, or Reduced instead of passive phrases like 'Responsible for'."
            ),
        })

    contact = resume_analysis.get("contact", {})
    if not contact.get("linkedin") and not contact.get("github"):
        recs.append({
            "priority": "Low",
            "title": "Add LinkedIn and GitHub links",
            "detail": (
                "Recruiters and hiring managers often review project repos and profiles right after scanning skills. "
                "Adding clean header links increases credibility."
            ),
        })

    if overall_score >= 75 and not missing_skills:
        recs.append({
            "priority": "Low",
            "title": "Focus on interview storytelling",
            "detail": (
                "You cover all detected skills in this job description! Head to the Interview Prep tab to rehearse "
                "STAR stories and technical deep-dives around your strongest matching projects."
            ),
        })
    elif matched_skills:
        recs.append({
            "priority": "Medium",
            "title": "Spotlight your top matching strengths",
            "detail": (
                f"Place {', '.join(matched_skills[:5])} prominently in your top summary and most recent role "
                "so recruiters confirm fit within the first 6 seconds."
            ),
        })

    return recs


def match_resume_to_job(resume_analysis: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
    """
    Run full job matching and skill gap analysis between a parsed resume
    and a pasted job description.
    """
    resume_text = resume_analysis.get("raw_text", "")
    resume_skills_by_cat = resume_analysis.get("skills_by_category", {})
    resume_skills = set(resume_analysis.get("skills", []))

    jd_skills_by_cat = extract_skills(jd_text)
    jd_skills = set(flatten_skills(jd_skills_by_cat))

    matched_skills = sorted(resume_skills.intersection(jd_skills))
    missing_skills = sorted(jd_skills.difference(resume_skills))
    bonus_skills = sorted(resume_skills.difference(jd_skills))

    # Skill coverage percentage.
    skill_match_rate = round((len(matched_skills) / len(jd_skills)) * 100.0, 1) if jd_skills else None

    # Genuine TF-IDF cosine similarity (0–100).
    tfidf_result = compute_tfidf_similarity(resume_text, jd_text)
    tfidf_score = tfidf_result["tfidf_score"]

    # Combined Match Score (0–100) using a transparent formula:
    # - When JD contains recognizable skills: 40% TF-IDF Cosine Similarity + 60% Skill Match Rate
    # - When no known skills are in JD: 100% TF-IDF Cosine Similarity
    if skill_match_rate is not None:
        overall_score = round((0.4 * tfidf_score) + (0.6 * skill_match_rate), 1)
        score_formula = "40% TF-IDF Cosine Similarity + 60% Skill Match Rate"
    else:
        overall_score = tfidf_score
        score_formula = "100% TF-IDF Cosine Similarity (no taxonomy skills detected in JD)"

    tier = _score_label(overall_score)

    # Build category coverage DataFrame for Plotly visualization.
    category_rows = []
    for category in SKILL_TAXONOMY:
        jd_cat = set(jd_skills_by_cat.get(category, []))
        res_cat = set(resume_skills_by_cat.get(category, []))
        if not jd_cat and not res_cat:
            continue
        matched_cat = len(jd_cat.intersection(res_cat))
        missing_cat = len(jd_cat.difference(res_cat))
        coverage_pct = round((matched_cat / len(jd_cat)) * 100.0, 1) if jd_cat else 100.0
        category_rows.append({
            "Category": category,
            "Matched": matched_cat,
            "Missing": missing_cat,
            "Resume Only": len(res_cat.difference(jd_cat)),
            "JD Required": len(jd_cat),
            "Coverage %": coverage_pct,
        })
    category_df = pd.DataFrame(category_rows)

    recommendations = generate_recommendations(
        overall_score=overall_score,
        tfidf_score=tfidf_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        resume_analysis=resume_analysis,
        missing_terms=tfidf_result["missing_terms"],
    )

    return {
        "overall_score": overall_score,
        "tfidf_score": tfidf_score,
        "cosine_similarity": tfidf_result["cosine_similarity"],
        "skill_match_rate": skill_match_rate if skill_match_rate is not None else 0.0,
        "has_jd_skills": skill_match_rate is not None,
        "score_formula": score_formula,
        "tier": tier,
        "jd_skills_by_category": jd_skills_by_cat,
        "jd_skills": sorted(jd_skills),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "bonus_skills": bonus_skills,
        "shared_terms": tfidf_result["shared_terms"],
        "missing_terms": tfidf_result["missing_terms"],
        "term_comparison_df": tfidf_result["term_comparison_df"],
        "category_df": category_df,
        "recommendations": recommendations,
    }
