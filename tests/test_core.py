"""
test_core.py
------------
Automated unit and integration tests for CareerLens modules.
Run: pytest -v
"""

import os
import sys

# Ensure project root is importable regardless of working directory.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generate_sample_pdfs import build_simple_pdf
from interview_questions import generate_interview_questions
from job_matcher import compute_tfidf_similarity, match_resume_to_job
from resume_processor import analyze_resume, extract_text_from_pdf
from sample_data import SAMPLE_JOB_DESCRIPTIONS, SAMPLE_RESUMES, load_sample_pdf_bytes
from skill_extractor import extract_skills, flatten_skills


def test_empty_upload_error():
    res = extract_text_from_pdf(None, "empty.pdf")
    assert not res.success
    assert "no file" in res.error_message.lower()


def test_zero_byte_pdf_error():
    res = extract_text_from_pdf(b"", "blank.pdf")
    assert not res.success
    assert "empty" in res.error_message.lower()


def test_wrong_extension_error():
    res = extract_text_from_pdf(b"hello world", "resume.docx")
    assert not res.success
    assert "not a pdf" in res.error_message.lower()


def test_fake_pdf_header_error():
    res = extract_text_from_pdf(b"This is plain text pretending to be a PDF", "fake.pdf")
    assert not res.success
    assert "header" in res.error_message.lower() or "valid pdf" in res.error_message.lower()


def test_corrupted_pdf_error():
    res = extract_text_from_pdf(b"%PDF-1.4\ncorrupted garbage bytes!!!", "broken.pdf")
    assert not res.success


def test_image_only_empty_text_pdf_error():
    # Valid PDF structure containing no readable text stream
    blank_pdf = build_simple_pdf([])
    res = extract_text_from_pdf(blank_pdf, "scanned.pdf")
    assert not res.success
    assert "no readable text" in res.error_message.lower()


def test_sample_pdfs_parse_and_analyze():
    for sample_name, meta in SAMPLE_RESUMES.items():
        raw_bytes, fname = load_sample_pdf_bytes(sample_name)
        extracted = extract_text_from_pdf(raw_bytes, file_name=fname)
        assert extracted.success, f"Failed on {sample_name}: {extracted.error_message}"
        assert extracted.word_count > 100

        analysis = analyze_resume(extracted.text, extracted.num_pages, fname)
        assert analysis["contact"]["email"] is not None
        assert len(analysis["skills"]) >= 10
        assert len(analysis["education"]) >= 1
        assert analysis["experience"]["estimated_years"] >= 1.0
        assert analysis["quality"]["score"] >= 70
        assert len(analysis["keywords"]) >= 10


def test_skill_extractor_avoids_false_positives():
    # Words like "digital", "go to market", "company", "John R. Smith" should not trigger false skills.
    text = "John R. Smith led digital campaigns to go to market quickly for our company."
    found = flatten_skills(extract_skills(text))
    assert "Git" not in found
    assert "Go" not in found
    assert "R" not in found
    assert "C" not in found


def test_skill_extractor_handles_special_symbols():
    text = "Experienced in C++, C#, Node.js, React.js, CI/CD, Scikit-learn, SQL, PostgreSQL, and AWS."
    found = set(flatten_skills(extract_skills(text)))
    for expected in ["C++", "C#", "Node.js", "React", "CI/CD", "Scikit-learn", "SQL", "PostgreSQL", "AWS"]:
        assert expected in found, f"Missing expected skill: {expected}"


def test_tfidf_similarity_bounds_and_ranking():
    resume_text = "Python machine learning engineer using Scikit-learn Pandas PyTorch FastAPI Docker AWS"
    matching_jd = "Seeking a Python machine learning engineer skilled in Scikit-learn PyTorch FastAPI Docker"
    unrelated_jd = "Experienced pastry chef baking sourdough bread cakes desserts in a commercial kitchen"

    sim_good = compute_tfidf_similarity(resume_text, matching_jd)
    sim_bad = compute_tfidf_similarity(resume_text, unrelated_jd)

    assert 0.0 <= sim_good["tfidf_score"] <= 100.0
    assert 0.0 <= sim_bad["tfidf_score"] <= 100.0
    assert sim_good["tfidf_score"] > sim_bad["tfidf_score"] + 25


def test_full_job_match_and_gap_analysis():
    raw_bytes, fname = load_sample_pdf_bytes("Aarav Sharma — ML Engineer")
    extracted = extract_text_from_pdf(raw_bytes, file_name=fname)
    analysis = analyze_resume(extracted.text, extracted.num_pages, fname)
    jd = SAMPLE_JOB_DESCRIPTIONS["Machine Learning & AI Engineer"]

    match = match_resume_to_job(analysis, jd)
    assert 0 <= match["overall_score"] <= 100
    assert "Python" in match["matched_skills"]
    assert "Scikit-learn" in match["matched_skills"]
    assert len(match["missing_skills"]) >= 1
    assert len(match["recommendations"]) >= 1
    assert not match["term_comparison_df"].empty
    assert not match["category_df"].empty


def test_cross_role_scores_lower_than_matching_role():
    ml_bytes, ml_fname = load_sample_pdf_bytes("Aarav Sharma — ML Engineer")
    ml_extracted = extract_text_from_pdf(ml_bytes, file_name=ml_fname)
    ml_analysis = analyze_resume(ml_extracted.text, ml_extracted.num_pages, ml_fname)

    ml_match = match_resume_to_job(ml_analysis, SAMPLE_JOB_DESCRIPTIONS["Machine Learning & AI Engineer"])
    fs_match = match_resume_to_job(ml_analysis, SAMPLE_JOB_DESCRIPTIONS["Senior Full Stack Engineer"])

    assert ml_match["overall_score"] > fs_match["overall_score"]


def test_interview_questions_generation():
    questions = generate_interview_questions(
        detected_skills=["Python", "SQL", "React"],
        missing_skills=["Kubernetes", "Docker"],
        include_hr=True,
    )
    sources = {q["source"] for q in questions}
    categories = {q["category"] for q in questions}
    assert "Detected Skill" in sources
    assert "Missing Skill Gap" in sources
    assert "Core HR" in sources
    assert "Technical" in categories
    assert "Behavioral & HR" in categories
    # Ensure unique IDs and questions
    ids = [q["id"] for q in questions]
    assert len(ids) == len(set(ids))
