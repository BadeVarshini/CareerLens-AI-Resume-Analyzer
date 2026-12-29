"""
generate_sample_pdfs.py
-----------------------
Generates valid, text-selectable sample PDF resumes inside `sample_files/`
using pure Python (no external PDF generation packages required).
Run directly: `python3 generate_sample_pdfs.py`
"""

from __future__ import annotations

import os
from typing import List, Tuple

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_files")


def _pdf_escape(text: str) -> str:
    """Escape characters that have special meaning inside PDF literal strings."""
    safe = text.encode("latin-1", "replace").decode("latin-1")
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _wrap_text(text: str, max_chars: int = 88) -> List[str]:
    """Word-wrap a single paragraph to fit cleanly across a US Letter page."""
    if not text.strip():
        return [""]
    words = text.split()
    lines: List[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def build_simple_pdf(lines: List[Tuple[str, str, int]]) -> bytes:
    """
    Create a valid single-page PDF 1.4 document from styled text lines.
    Each item in `lines` is (text, font_key, font_size), where font_key is
    'F1' (Helvetica regular) or 'F2' (Helvetica Bold).
    """
    page_height = 792
    y = 748
    stream_cmds: List[str] = ["BT"]

    for text, font_key, size in lines:
        if not text:
            y -= int(size * 0.7)
            continue
        wrap_limit = 78 if size >= 12 else 92
        wrapped = _wrap_text(text, max_chars=wrap_limit)
        for seg in wrapped:
            if y < 48:
                break
            stream_cmds.append(f"/{font_key} {size} Tf")
            stream_cmds.append(f"1 0 0 1 48 {y} Tm")
            stream_cmds.append(f"({_pdf_escape(seg)}) Tj")
            y -= int(size * 1.42)

    stream_cmds.append("ET")
    content_bytes = "\n".join(stream_cmds).encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n"
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> "
            b"/Contents 6 0 R >>\nendobj\n"
        ),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
        (
            f"6 0 obj\n<< /Length {len(content_bytes)} >>\nstream\n".encode("latin-1")
            + content_bytes
            + b"\nendstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        (
            f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("latin-1")
    )
    return bytes(pdf)


SAMPLE_PDF_SPECS = {
    "aarav_sharma_ml_engineer.pdf": [
        ("Aarav Sharma", "F2", 18),
        ("Bengaluru, India | aarav.sharma@example.com | +91 98765 43210", "F1", 10),
        ("linkedin.com/in/aarav-sharma-ml | github.com/aaravsharma-ml", "F1", 10),
        ("", "F1", 8),
        ("SUMMARY", "F2", 11),
        ("Machine Learning Engineer with 3+ years of experience building NLP, recommendation, and predictive analytics pipelines in Python, Scikit-learn, PyTorch, and AWS. Focused on deploying reliable, measurable ML systems.", "F1", 10),
        ("", "F1", 8),
        ("TECHNICAL SKILLS", "F2", 11),
        ("Languages: Python, SQL, Bash", "F1", 10),
        ("Data Science & AI: Machine Learning, Deep Learning, Natural Language Processing, Scikit-learn, Pandas, NumPy, PyTorch, XGBoost, Statistics, Feature Engineering, Generative AI", "F1", 10),
        ("Databases & Cloud: PostgreSQL, Redis, AWS, Docker, Git, CI/CD, Linux, FastAPI, REST APIs, Pytest, Plotly, Streamlit", "F1", 10),
        ("Soft Skills: Agile, Communication, Collaboration, Problem Solving", "F1", 10),
        ("", "F1", 8),
        ("EXPERIENCE", "F2", 11),
        ("Machine Learning Engineer - FinPulse Analytics (Jun 2023 - Present)", "F2", 10),
        ("- Developed a TF-IDF and XGBoost ticket triage classifier in Python and Scikit-learn, improving routing accuracy from 74% to 92% across 120,000+ monthly requests.", "F1", 10),
        ("- Deployed real-time fraud scoring FastAPI microservices on AWS EC2 with Docker, reducing inference latency by 41% (from 190ms to 112ms).", "F1", 10),
        ("- Built automated feature engineering ETL pipelines using Pandas and PostgreSQL, saving 14 hours of manual analyst prep every week.", "F1", 10),
        ("- Collaborated with cross-functional product teams to run A/B testing and monitor precision/recall drift metrics.", "F1", 10),
        ("", "F1", 6),
        ("Data Scientist Intern - NovaRetail Labs (Jan 2022 - May 2023)", "F2", 10),
        ("- Engineered customer churn models using Scikit-learn and XGBoost, helping reduce quarterly churn by 18%.", "F1", 10),
        ("- Created interactive Streamlit and Plotly executive dashboards for 45+ regional managers.", "F1", 10),
        ("", "F1", 8),
        ("PROJECTS", "F2", 11),
        ("Semantic Resume Screener: Built an NLP matching engine with Scikit-learn TF-IDF, cosine similarity, and Streamlit achieving 89% recruiter agreement.", "F1", 10),
        ("RAG Support Assistant: Prototyped a Generative AI knowledge assistant using PyTorch and REST APIs with citation evaluation.", "F1", 10),
        ("", "F1", 8),
        ("EDUCATION", "F2", 11),
        ("B.Tech in Computer Science and Engineering - National Institute of Technology Surathkal (2022) | CGPA: 8.8/10", "F1", 10),
        ("", "F1", 8),
        ("CERTIFICATIONS", "F2", 11),
        ("AWS Certified Machine Learning - Specialty | DeepLearning.AI NLP Specialization", "F1", 10),
    ],
    "priya_nair_fullstack_dev.pdf": [
        ("Priya Nair", "F2", 18),
        ("Hyderabad, India | priya.nair@example.com | +91 91234 56789", "F1", 10),
        ("linkedin.com/in/priya-nair-dev | github.com/priyanair-dev", "F1", 10),
        ("", "F1", 8),
        ("SUMMARY", "F2", 11),
        ("Full Stack Developer with 4 years of experience designing scalable web applications using React, TypeScript, Node.js, PostgreSQL, and Docker. Passionate about clean UI architecture, accessibility, and fast APIs.", "F1", 10),
        ("", "F1", 8),
        ("TECHNICAL SKILLS", "F2", 11),
        ("Frontend: JavaScript, TypeScript, React, Next.js, HTML, CSS, Tailwind CSS, Redux, Responsive Design", "F1", 10),
        ("Backend & Databases: Node.js, Express.js, REST APIs, GraphQL, PostgreSQL, MongoDB, Redis, Authentication", "F1", 10),
        ("Cloud & Tools: Docker, AWS, Git, CI/CD, Jest, Unit Testing, Postman, Jira, Agile, Leadership, Communication", "F1", 10),
        ("", "F1", 8),
        ("EXPERIENCE", "F2", 11),
        ("Senior Full Stack Developer - CloudCart Technologies (Apr 2023 - Present)", "F2", 10),
        ("- Architected a modular React and Next.js merchant dashboard serving 85,000+ active users with 99.95% uptime.", "F1", 10),
        ("- Optimized Node.js REST APIs and PostgreSQL indexing, cutting p95 page load latency by 52%.", "F1", 10),
        ("- Implemented Redis caching and JWT authentication workflows, reducing database load by 38%.", "F1", 10),
        ("- Mentored 3 junior engineers through code reviews, Jest automated testing, and GitHub Actions CI/CD pipelines.", "F1", 10),
        ("", "F1", 6),
        ("Software Engineer - BrightByte Systems (Jun 2021 - Mar 2023)", "F2", 10),
        ("- Built responsive customer onboarding portals in React, TypeScript, and Tailwind CSS, lifting conversion by 23%.", "F1", 10),
        ("- Integrated GraphQL APIs with MongoDB collections and automated end-to-end regression tests.", "F1", 10),
        ("", "F1", 8),
        ("PROJECTS", "F2", 11),
        ("TaskFlow SaaS: Designed a real-time Kanban workspace using Next.js, TypeScript, PostgreSQL, and Docker.", "F1", 10),
        ("", "F1", 8),
        ("EDUCATION", "F2", 11),
        ("B.E. in Information Technology - Osmania University (2021) | CGPA: 8.6/10", "F1", 10),
        ("", "F1", 8),
        ("CERTIFICATIONS", "F2", 11),
        ("Meta Front-End Developer Certificate | AWS Certified Cloud Practitioner", "F1", 10),
    ],
    "rohan_mehta_data_analyst.pdf": [
        ("Rohan Mehta", "F2", 18),
        ("Pune, India | rohan.mehta@example.com | +91 99887 65432", "F1", 10),
        ("linkedin.com/in/rohan-mehta-analytics | github.com/rohanmehta-data", "F1", 10),
        ("", "F1", 8),
        ("SUMMARY", "F2", 11),
        ("Detail-oriented Data Analyst with 2+ years of experience transforming raw business data into executive insights using SQL, Python, Pandas, Power BI, Tableau, and Excel.", "F1", 10),
        ("", "F1", 8),
        ("TECHNICAL SKILLS", "F2", 11),
        ("Analytics & BI: SQL, Python, Pandas, NumPy, Excel, Power BI, Tableau, Data Analysis, Data Visualization, Statistics, Plotly, Matplotlib", "F1", 10),
        ("Databases & Workflow: PostgreSQL, MySQL, ETL, Git, Jupyter, Jira, Communication, Problem Solving, Collaboration", "F1", 10),
        ("", "F1", 8),
        ("EXPERIENCE", "F2", 11),
        ("Data Analyst - MetroHealth Operations (Jul 2024 - Present)", "F2", 10),
        ("- Built automated SQL and Power BI KPI dashboards tracking patient wait times across 18 clinics, reducing reporting turnaround by 60%.", "F1", 10),
        ("- Analyzed operational bottlenecks using Python and Pandas on 2M+ records, identifying scheduling tweaks that saved 22 hours weekly.", "F1", 10),
        ("- Conducted A/B testing and hypothesis testing for outreach campaigns, raising appointment confirmations by 14%.", "F1", 10),
        ("", "F1", 6),
        ("Business Intelligence Intern - QuickShip Logistics (May 2023 - Jun 2024)", "F2", 10),
        ("- Automated weekly Excel pivot reports into Tableau executive views for 20+ operations stakeholders.", "F1", 10),
        ("- Cleaned and reconciled MySQL delivery logs via Python ETL scripts, cutting missing-record errors by 31%.", "F1", 10),
        ("", "F1", 8),
        ("EDUCATION", "F2", 11),
        ("B.Sc in Statistics and Data Science - Savitribai Phule Pune University (2023) | 84.5%", "F1", 10),
        ("", "F1", 8),
        ("CERTIFICATIONS", "F2", 11),
        ("Google Data Analytics Professional Certificate | Microsoft Power BI Data Analyst Associate", "F1", 10),
    ],
}


def generate_all_sample_pdfs(output_dir: str = SAMPLE_DIR) -> List[str]:
    """Generate all sample PDF resumes and return their file paths."""
    os.makedirs(output_dir, exist_ok=True)
    paths = []
    for filename, lines in SAMPLE_PDF_SPECS.items():
        path = os.path.join(output_dir, filename)
        with open(path, "wb") as handle:
            handle.write(build_simple_pdf(lines))
        paths.append(path)
    return paths


if __name__ == "__main__":
    created = generate_all_sample_pdfs()
    for p in created:
        print(f"Generated: {p} ({os.path.getsize(p)} bytes)")
