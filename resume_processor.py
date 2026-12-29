"""
resume_processor.py
-------------------
Handles PDF upload validation, text extraction via PyPDF, text cleaning,
and structured resume analysis (contact info, education, experience,
keywords, and a real quality audit checklist).
"""

from __future__ import annotations

import io
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, BinaryIO, Dict, List, Optional, Tuple, Union

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from skill_extractor import extract_skills, flatten_skills

# Common English + resume boilerplate stopwords removed during keyword extraction.
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "been", "have", "has", "had", "not", "but", "you", "your", "our", "their",
    "they", "them", "will", "would", "could", "should", "can", "may", "might",
    "into", "onto", "over", "under", "about", "after", "before", "between",
    "through", "during", "using", "used", "use", "work", "worked", "working",
    "including", "across", "within", "based", "also", "more", "most", "such",
    "than", "then", "when", "where", "which", "who", "whom", "whose", "while",
    "other", "each", "both", "some", "many", "much", "well", "very", "just",
    "only", "like", "make", "made", "built", "build", "strong", "good", "great",
    "new", "able", "team", "role", "help", "helped", "high", "low", "all",
    "any", "per", "via", "etc", "year", "years", "month", "months", "present",
    "current", "responsible", "responsibilities", "experience", "experienced",
    "summary", "objective", "profile", "resume", "curriculum", "vitae", "page",
    "email", "phone", "mobile", "address", "india", "usa", "city", "state",
    "linkedin", "github", "portfolio", "website", "references", "available",
    "upon", "request", "skills", "technical", "education", "projects",
    "certifications", "achievements", "awards", "languages", "interests",
    "hobbies", "activities", "jan", "feb", "mar", "apr", "jun", "jul", "aug",
    "sep", "sept", "oct", "nov", "dec", "january", "february", "march", "april",
    "june", "july", "august", "september", "october", "november", "december",
    "university", "college", "institute", "school", "degree", "bachelor",
    "master", "company", "inc", "ltd", "pvt", "llc", "corp", "technologies",
}

# Strong action verbs used to evaluate resume bullet impact.
ACTION_VERBS = {
    "achieved", "architected", "automated", "built", "collaborated", "created",
    "decreased", "delivered", "deployed", "designed", "developed", "engineered",
    "enhanced", "established", "executed", "generated", "implemented", "improved",
    "increased", "integrated", "launched", "led", "managed", "migrated",
    "modeled", "optimized", "orchestrated", "pioneered", "reduced", "refactored",
    "scaled", "spearheaded", "streamlined", "trained", "transformed", "validated",
}

DEGREE_PATTERNS = [
    r"\b(?:Ph\.?\s*D\.?|Doctor(?:ate)?\s+of\s+Philosophy)\b",
    r"\b(?:M\.?\s*Tech\.?|M\.?\s*S\.?|M\.?\s*Sc\.?|M\.?\s*E\.?|MCA|MBA|Master(?:'s)?\s+(?:of|in)\s+[A-Za-z &/]+)\b",
    r"\b(?:B\.?\s*Tech\.?|B\.?\s*E\.?|B\.?\s*S\.?|B\.?\s*Sc\.?|BCA|BBA|B\.?\s*Com\.?|Bachelor(?:'s)?\s+(?:of|in)\s+[A-Za-z &/]+)\b",
    r"\b(?:Associate(?:'s)?\s+Degree|Diploma\s+in\s+[A-Za-z &/]+|Post\s*Graduate\s+Diploma)\b",
]

JOB_TITLE_KEYWORDS = (
    r"(?:Software|Full[\s-]?Stack|Front[\s-]?End|Back[\s-]?End|Data|Machine\s+Learning|ML|AI|"
    r"Cloud|DevOps|Platform|Site\s+Reliability|SRE|Security|Mobile|Android|iOS|QA|Test|"
    r"Web|Python|Java|React|Node|Product|Project|Business|Research|Systems?|Database|"
    r"Analytics|BI|NLP|Computer\s+Vision|Solutions?)\s+"
    r"(?:Engineer|Developer|Scientist|Analyst|Architect|Manager|Lead|Consultant|"
    r"Intern|Specialist|Administrator|Designer|Associate|Researcher|Fellow)"
    r"|\b(?:Tech\s+Lead|Team\s+Lead|Engineering\s+Manager|Product\s+Owner|Scrum\s+Master|"
    r"Software\s+Dev|SDE[\s-]?(?:I|II|III|1|2|3)?|Data\s+Engineer|MLOps\s+Engineer)\b"
)

MONTH_MAP = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6,
    "jul": 7, "july": 7, "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}


@dataclass
class ResumeExtractionResult:
    """Result container returned by PDF text extraction."""
    success: bool
    text: str = ""
    num_pages: int = 0
    word_count: int = 0
    char_count: int = 0
    file_name: str = ""
    error_message: str = ""
    warnings: List[str] = field(default_factory=list)


def extract_text_from_pdf(
    uploaded_file: Union[bytes, BinaryIO, io.BytesIO],
    file_name: str = "resume.pdf",
) -> ResumeExtractionResult:
    """
    Safely validate and extract readable text from a PDF file using PyPDF.

    Handles:
    - Empty uploads (0 bytes)
    - Wrong file extensions or non-PDF binary content
    - Password-protected / encrypted PDFs
    - Corrupted PDF structures
    - Image-only / scanned PDFs with no selectable text
    """
    if uploaded_file is None:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message="No file was uploaded. Please select a PDF resume to continue.",
        )

    # Check extension if filename is provided.
    if file_name and not file_name.lower().endswith(".pdf"):
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message=f"'{file_name}' is not a PDF file. Please upload a valid .pdf resume.",
        )

    # Read raw bytes safely.
    try:
        if isinstance(uploaded_file, (bytes, bytearray)):
            raw_bytes = bytes(uploaded_file)
        else:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)
            raw_bytes = uploaded_file.read()
    except Exception as exc:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message=f"Unable to read the uploaded file: {exc}",
        )

    if not raw_bytes or len(raw_bytes) == 0:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message="The uploaded PDF file is empty (0 bytes). Please upload a valid resume.",
        )

    # Verify PDF magic bytes header (%PDF-) to catch renamed non-PDF files early.
    if b"%PDF-" not in raw_bytes[:1024]:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message=(
                f"'{file_name}' does not appear to be a valid PDF file (invalid file header). "
                "Please re-export your resume as a PDF and try again."
            ),
        )

    # Parse PDF with pypdf.
    try:
        reader = PdfReader(io.BytesIO(raw_bytes))
    except PdfReadError:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message=(
                f"Could not parse '{file_name}'. The PDF may be corrupted or damaged. "
                "Try opening and re-saving it as a new PDF."
            ),
        )
    except Exception as exc:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message=f"Unexpected error while reading PDF '{file_name}': {exc}",
        )

    # Handle encrypted PDFs.
    if reader.is_encrypted:
        try:
            decrypt_status = reader.decrypt("")
            if decrypt_status == 0:
                return ResumeExtractionResult(
                    success=False,
                    file_name=file_name,
                    error_message=(
                        f"'{file_name}' is password-protected. Please remove password protection "
                        "and upload an unlocked PDF."
                    ),
                )
        except Exception:
            return ResumeExtractionResult(
                success=False,
                file_name=file_name,
                error_message=(
                    f"'{file_name}' is encrypted and cannot be read. "
                    "Please upload an unlocked PDF resume."
                ),
            )

    num_pages = len(reader.pages)
    if num_pages == 0:
        return ResumeExtractionResult(
            success=False,
            file_name=file_name,
            error_message=f"'{file_name}' contains 0 pages.",
        )

    # Extract text page by page.
    pages_text: List[str] = []
    warnings: List[str] = []
    empty_pages = 0
    for idx, page in enumerate(reader.pages, start=1):
        try:
            extracted = page.extract_text() or ""
            if not extracted.strip():
                empty_pages += 1
            else:
                pages_text.append(extracted)
        except Exception:
            warnings.append(f"Page {idx} could not be fully extracted.")

    full_text = clean_text("\n".join(pages_text))
    words = full_text.split()

    if len(full_text) < 20 or len(words) < 5:
        return ResumeExtractionResult(
            success=False,
            num_pages=num_pages,
            file_name=file_name,
            error_message=(
                f"No readable text could be extracted from '{file_name}'. "
                "This usually happens with scanned/image-only PDFs. "
                "Please upload a text-selectable PDF exported from Word, Google Docs, or LaTeX."
            ),
        )

    if empty_pages > 0:
        warnings.append(f"{empty_pages} of {num_pages} page(s) contained no selectable text.")
    if len(words) < 120:
        warnings.append("This resume appears quite short (under 120 words). Consider adding more detail on impact and skills.")
    if num_pages > 3:
        warnings.append(f"Resume is {num_pages} pages long. Most recruiters prefer 1–2 pages for concise scanning.")

    return ResumeExtractionResult(
        success=True,
        text=full_text,
        num_pages=num_pages,
        word_count=len(words),
        char_count=len(full_text),
        file_name=file_name,
        warnings=warnings,
    )


def clean_text(text: str) -> str:
    """Normalize whitespace and stray control characters while preserving line breaks."""
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ").replace("\ufeff", "")
    # Collapse repeated spaces/tabs on each line while keeping paragraph structure.
    cleaned_lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    # Remove excessive consecutive blank lines.
    normalized = "\n".join(cleaned_lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    return normalized.strip()


def extract_contact_info(text: str) -> Dict[str, Optional[str]]:
    """Extract email, phone number, LinkedIn URL, GitHub URL, and likely candidate name."""
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    phone_match = re.search(
        r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4,6}",
        text,
    )
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_-]+/?", text, re.I)
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_-]+/?", text, re.I)

    # Filter out year ranges mistakenly caught as phone numbers.
    phone = None
    if phone_match:
        candidate = phone_match.group(0).strip()
        digits_only = re.sub(r"\D", "", candidate)
        if 8 <= len(digits_only) <= 15:
            phone = candidate

    # Guess candidate name from the first short clean line that isn't a heading/contact.
    candidate_name = None
    for line in text.split("\n")[:6]:
        line = line.strip()
        if not line or len(line) > 45:
            continue
        if any(tok in line.lower() for tok in ("@", "http", "linkedin", "github", "resume", "curriculum", "summary", "phone", "email")):
            continue
        if re.match(r"^[A-Za-z][A-Za-z.\s'-]{1,40}$", line) and 2 <= len(line.split()) <= 4:
            candidate_name = line.title() if line.isupper() else line
            break

    return {
        "name": candidate_name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone,
        "linkedin": linkedin_match.group(0) if linkedin_match else None,
        "github": github_match.group(0) if github_match else None,
    }


def extract_education(text: str) -> List[Dict[str, str]]:
    """
    Detect education entries including degree name, graduation year,
    GPA/CGPA/percentage (if mentioned), and institution line context.
    """
    entries: List[Dict[str, str]] = []
    seen = set()
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    combined_degree_re = re.compile("|".join(DEGREE_PATTERNS), re.IGNORECASE)

    for idx, line in enumerate(lines):
        match = combined_degree_re.search(line)
        if not match:
            continue

        degree_str = re.sub(r"\s+", " ", match.group(0)).strip(" ,|-•")
        context = " | ".join(lines[idx: min(len(lines), idx + 3)])

        # Look for graduation year (1990–2032).
        year_matches = re.findall(r"\b(199\d|20[0-2]\d|203[0-2])\b", context)
        year_str = year_matches[-1] if year_matches else "Not specified"

        # Look for GPA / CGPA / percentage.
        score_match = re.search(
            r"\b(?:CGPA|GPA)[:\s]*(\d+(?:\.\d+)?(?:\s*/\s*(?:4(?:\.0)?|10(?:\.0)?))?)|\b(\d{2}(?:\.\d+)?\s*%)",
            context,
            re.IGNORECASE,
        )
        score_str = ""
        if score_match:
            score_str = (score_match.group(1) or score_match.group(2) or "").strip()

        # Look for institution name in current or adjacent line.
        institution = ""
        search_window = lines[max(0, idx - 1): min(len(lines), idx + 2)]
        for cand in search_window:
            if re.search(r"\b(university|college|institute|school|academy|iit|nit|bits|vit|iiit)\b", cand, re.IGNORECASE):
                institution = cand.strip(" ,|-•")
                break

        dedup_key = (degree_str.lower()[:25], year_str)
        if dedup_key in seen:
            continue
        seen.add(dedup_key)

        entries.append(
            {
                "degree": degree_str,
                "institution": institution or "Institution not clearly detected",
                "year": year_str,
                "score": score_str or "—",
                "raw": line[:140],
            }
        )

    return entries


def _estimate_total_years(date_ranges: List[Tuple[int, int]]) -> float:
    """
    Merge overlapping (start_month_index, end_month_index) intervals and return
    the total unique years of experience (rounded to 1 decimal).
    """
    if not date_ranges:
        return 0.0
    sorted_ranges = sorted(date_ranges, key=lambda pair: pair[0])
    merged: List[Tuple[int, int]] = [sorted_ranges[0]]
    for start, end in sorted_ranges[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    total_months = sum(max(0, end - start) for start, end in merged)
    return round(total_months / 12.0, 1)


def extract_experience(text: str) -> Dict[str, Any]:
    """
    Extract estimated years of experience, detected job roles/titles,
    date ranges, and experience highlight bullets.
    """
    now = datetime.now()
    current_month_idx = now.year * 12 + now.month

    # Isolate experience section if clearly headed so education dates aren't counted as work years.
    exp_section = _extract_section_text(
        text,
        start_headers=["experience", "work experience", "employment", "professional experience", "career history", "internships"],
        stop_headers=["education", "skills", "technical skills", "projects", "certifications", "awards", "publications"],
    )
    target_text = exp_section if exp_section else text

    # 1. Explicit mentions like "5+ years of experience"
    explicit_years = [
        float(m)
        for m in re.findall(r"\b(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:professional\s+|hands-on\s+|relevant\s+)?experience\b", text, re.IGNORECASE)
        if 0 < float(m) <= 45
    ]

    # 2. Month-Year to Month-Year/Present ranges inside experience section.
    month_names = "|".join(sorted(MONTH_MAP.keys(), key=len, reverse=True))
    range_re = re.compile(
        rf"\b({month_names})\.?\s+(20[0-2]\d|199\d)\s*(?:-|–|—|to)\s*(?:({month_names})\.?\s+(20[0-2]\d|199\d)|(present|current|now|till\s*date))",
        re.IGNORECASE,
    )
    date_intervals: List[Tuple[int, int]] = []
    date_labels: List[str] = []

    for match in range_re.finditer(target_text):
        s_mon = MONTH_MAP[match.group(1).lower().rstrip(".")]
        s_yr = int(match.group(2))
        start_idx = s_yr * 12 + s_mon
        if match.group(5):
            end_idx = current_month_idx
            end_label = "Present"
        else:
            e_mon = MONTH_MAP[match.group(3).lower().rstrip(".")]
            e_yr = int(match.group(4))
            end_idx = e_yr * 12 + e_mon
            end_label = f"{match.group(3).title()} {e_yr}"
        if start_idx <= end_idx <= current_month_idx + 12:
            date_intervals.append((start_idx, end_idx))
            date_labels.append(f"{match.group(1).title()} {s_yr} – {end_label}")

    # Fallback: Year–Year ranges if no month-year ranges found in experience section.
    if not date_intervals and exp_section:
        yr_range_re = re.compile(r"\b(20[0-2]\d|199\d)\s*(?:-|–|—|to)\s*(20[0-2]\d|present|current|now)\b", re.IGNORECASE)
        for match in yr_range_re.finditer(exp_section):
            s_yr = int(match.group(1))
            if match.group(2).lower() in {"present", "current", "now"}:
                e_idx = current_month_idx
                end_label = "Present"
            else:
                e_idx = int(match.group(2)) * 12 + 12
                end_label = match.group(2)
            s_idx = s_yr * 12 + 1
            if s_idx <= e_idx <= current_month_idx + 12:
                date_intervals.append((s_idx, e_idx))
                date_labels.append(f"{s_yr} – {end_label}")

    calculated_years = _estimate_total_years(date_intervals)
    estimated_years = max([calculated_years] + explicit_years) if (calculated_years or explicit_years) else 0.0

    # 3. Extract job roles / titles.
    title_re = re.compile(JOB_TITLE_KEYWORDS, re.IGNORECASE)
    roles: List[str] = []
    seen_roles = set()
    for line in target_text.split("\n"):
        clean_line = line.strip()
        if not clean_line or len(clean_line) > 110:
            continue
        for m in title_re.finditer(clean_line):
            role = re.sub(r"\s+", " ", m.group(0)).strip()
            if role.lower() not in seen_roles:
                seen_roles.add(role.lower())
                roles.append(role)

    # 4. Extract concise impact bullet points (prefer bullets with numbers/metrics).
    bullets: List[str] = []
    for line in target_text.split("\n"):
        stripped = line.strip()
        if re.match(r"^[•\-\*▪◦]\s+", stripped):
            bullet_text = re.sub(r"^[•\-\*▪◦]\s+", "", stripped).strip()
            if 30 <= len(bullet_text) <= 220:
                bullets.append(bullet_text)
    bullets_sorted = sorted(bullets, key=lambda b: bool(re.search(r"\d+%|\$\d+|\d+x|\d+\+|\d+\s*(?:ms|sec|users|requests|models|records|clients|k\b|m\b)", b, re.I)), reverse=True)

    return {
        "estimated_years": round(estimated_years, 1),
        "explicit_years": max(explicit_years) if explicit_years else None,
        "date_ranges": date_labels[:8],
        "roles": roles[:8],
        "highlights": bullets_sorted[:6],
    }


def _extract_section_text(text: str, start_headers: List[str], stop_headers: List[str]) -> str:
    """Slice out a resume section between known heading keywords."""
    lines = text.split("\n")
    start_idx = None
    for i, line in enumerate(lines):
        normalized = re.sub(r"[^a-z\s]", "", line.lower()).strip()
        if normalized in start_headers or any(normalized.startswith(h) and len(normalized) <= len(h) + 8 for h in start_headers):
            start_idx = i + 1
            break
    if start_idx is None:
        return ""

    end_idx = len(lines)
    for j in range(start_idx, len(lines)):
        normalized = re.sub(r"[^a-z\s]", "", lines[j].lower()).strip()
        if normalized in stop_headers or any(normalized.startswith(h) and len(normalized) <= len(h) + 8 for h in stop_headers):
            end_idx = j
            break
    return "\n".join(lines[start_idx:end_idx]).strip()


def extract_keywords(text: str, top_n: int = 20) -> List[Tuple[str, int]]:
    """
    Extract the most important unigram keywords from text with frequencies,
    filtering stopwords, numbers, and boilerplate resume terms.
    """
    if not text:
        return []
    tokens = re.findall(r"\b[a-zA-Z][a-zA-Z+#.-]{1,24}\b", text.lower())
    filtered = [
        tok.strip(".-")
        for tok in tokens
        if len(tok.strip(".-")) >= 3
        and tok.strip(".-") not in STOPWORDS
        and not tok.isdigit()
    ]
    counts = Counter(filtered)
    return counts.most_common(top_n)


def detect_sections(text: str) -> Dict[str, bool]:
    """Check which standard resume sections appear to be present."""
    lower = text.lower()
    return {
        "Summary / Objective": bool(re.search(r"\b(summary|objective|profile|about me)\b", lower)),
        "Skills": bool(re.search(r"\b(skills|technologies|technical stack|core competencies)\b", lower)),
        "Experience": bool(re.search(r"\b(experience|employment|work history|internships?)\b", lower)),
        "Projects": bool(re.search(r"\b(projects?|portfolio|open source)\b", lower)),
        "Education": bool(re.search(r"\b(education|academic|qualifications?|degree)\b", lower)),
        "Certifications": bool(re.search(r"\b(certifications?|certificates?|licenses?|courses?)\b", lower)),
    }


def evaluate_resume_quality(text: str, contact: Dict[str, Optional[str]], skills_flat: List[str], word_count: int) -> Dict[str, Any]:
    """
    Perform a real, rule-based quality audit of the resume covering
    contact details, sections, quantified impact, action verbs, and length.
    """
    quantified_matches = re.findall(r"\b\d+(?:\.\d+)?%|\$\d+[kKmMbB]?|\b\d+x\b|\b\d{2,}\+\b|\b\d+\s*(?:users|clients|engineers|models|apis|requests|ms|hours|days|projects)\b", text, re.IGNORECASE)
    lower_tokens = set(re.findall(r"\b[a-z]+\b", text.lower()))
    found_verbs = sorted(lower_tokens.intersection(ACTION_VERBS))
    sections = detect_sections(text)

    checks = [
        {
            "check": "Contact Email Included",
            "passed": bool(contact.get("email")),
            "detail": contact.get("email") or "Add a professional email address in your header.",
        },
        {
            "check": "Phone Number Included",
            "passed": bool(contact.get("phone")),
            "detail": contact.get("phone") or "Add a reachable phone number for recruiter callbacks.",
        },
        {
            "check": "LinkedIn or GitHub Link",
            "passed": bool(contact.get("linkedin") or contact.get("github")),
            "detail": "Profile link detected." if (contact.get("linkedin") or contact.get("github")) else "Include LinkedIn and/or GitHub URLs to showcase your work.",
        },
        {
            "check": "Optimal Resume Length (250–1,000 words)",
            "passed": 250 <= word_count <= 1000,
            "detail": f"{word_count} words detected." if 250 <= word_count <= 1000 else f"{word_count} words detected (ideal target: 250–1,000 words).",
        },
        {
            "check": "Quantified Impact & Metrics",
            "passed": len(quantified_matches) >= 3,
            "detail": f"{len(quantified_matches)} measurable metric(s) found (e.g., %, $, counts)." if len(quantified_matches) >= 3 else f"Only {len(quantified_matches)} metric(s) found. Add numbers showing impact (e.g., 'improved latency by 35%').",
        },
        {
            "check": "Strong Action Verbs (5+)",
            "passed": len(found_verbs) >= 5,
            "detail": f"{len(found_verbs)} strong verbs used (e.g., {', '.join(found_verbs[:5])})." if len(found_verbs) >= 5 else f"Only {len(found_verbs)} action verbs found. Start bullets with verbs like Built, Optimized, Led.",
        },
        {
            "check": "Rich Technical / Role Skill Coverage (8+)",
            "passed": len(skills_flat) >= 8,
            "detail": f"{len(skills_flat)} recognized skills detected." if len(skills_flat) >= 8 else f"Only {len(skills_flat)} skills detected. List relevant tools and frameworks clearly.",
        },
        {
            "check": "Core Sections Present (Skills, Experience, Education)",
            "passed": sections["Skills"] and sections["Experience"] and sections["Education"],
            "detail": "All 3 core sections clearly labeled." if (sections["Skills"] and sections["Experience"] and sections["Education"]) else "Ensure headings for Skills, Experience, and Education are clearly named.",
        },
    ]

    passed_count = sum(1 for item in checks if item["passed"])
    score = round((passed_count / len(checks)) * 100)
    return {
        "score": score,
        "passed": passed_count,
        "total": len(checks),
        "checks": checks,
        "action_verbs": found_verbs,
        "quantified_count": len(quantified_matches),
        "sections": sections,
    }


def analyze_resume(text: str, num_pages: int = 1, file_name: str = "resume.pdf") -> Dict[str, Any]:
    """Run the complete resume analysis pipeline and return a structured dictionary."""
    cleaned = clean_text(text)
    words = cleaned.split()
    contact = extract_contact_info(cleaned)
    skills_by_category = extract_skills(cleaned)
    skills_flat = flatten_skills(skills_by_category)
    education = extract_education(cleaned)
    experience = extract_experience(cleaned)
    keywords = extract_keywords(cleaned, top_n=25)
    quality = evaluate_resume_quality(cleaned, contact, skills_flat, len(words))

    return {
        "file_name": file_name,
        "num_pages": num_pages,
        "raw_text": cleaned,
        "word_count": len(words),
        "char_count": len(cleaned),
        "contact": contact,
        "skills_by_category": skills_by_category,
        "skills": skills_flat,
        "education": education,
        "experience": experience,
        "keywords": keywords,
        "quality": quality,
    }
