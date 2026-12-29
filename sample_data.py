"""
sample_data.py
--------------
Provides built-in sample resumes (backed by real PDFs in `sample_files/`)
and realistic job descriptions so users can test every CareerLens feature
immediately with one click.
"""

from __future__ import annotations

import os
from typing import Dict

from generate_sample_pdfs import SAMPLE_DIR, generate_all_sample_pdfs

SAMPLE_RESUMES: Dict[str, Dict[str, str]] = {
    "Aarav Sharma — ML Engineer": {
        "file_name": "aarav_sharma_ml_engineer.pdf",
        "role": "Machine Learning Engineer (3+ yrs)",
        "suggested_jd": "Machine Learning & AI Engineer",
    },
    "Priya Nair — Full Stack Developer": {
        "file_name": "priya_nair_fullstack_dev.pdf",
        "role": "Senior Full Stack Developer (4 yrs)",
        "suggested_jd": "Senior Full Stack Engineer",
    },
    "Rohan Mehta — Data Analyst": {
        "file_name": "rohan_mehta_data_analyst.pdf",
        "role": "Data Analyst (2+ yrs)",
        "suggested_jd": "Product Data Analyst",
    },
}

SAMPLE_JOB_DESCRIPTIONS: Dict[str, str] = {
    "Machine Learning & AI Engineer": """Job Title: Machine Learning & AI Engineer
Location: Bengaluru / Hybrid

About the Role:
We are looking for a Machine Learning Engineer to design, train, and deploy production NLP and Generative AI systems that power intelligent search and automation for enterprise teams.

Key Responsibilities:
- Build end-to-end machine learning and deep learning pipelines using Python, Scikit-learn, PyTorch, and TensorFlow.
- Develop Retrieval-Augmented Generation (RAG) and LLM applications using Generative AI, Natural Language Processing, LangChain, and Vector Databases.
- Engineer reliable ETL data pipelines and orchestrate scheduled model retraining with Apache Airflow and MLOps tooling (MLflow).
- Deploy low-latency FastAPI microservices packaged with Docker and Kubernetes on AWS or Google Cloud.
- Collaborate with product managers and software engineers using Agile practices, Git, and automated CI/CD workflows.

Required Skills & Qualifications:
- 2+ years of hands-on experience with Python, SQL, Pandas, NumPy, and Scikit-learn.
- Strong foundation in Machine Learning, Statistics, Feature Engineering, and A/B testing.
- Production experience with FastAPI, REST APIs, PostgreSQL, Docker, AWS, and Pytest.
- Bonus: Experience with Kubernetes, Terraform, Apache Airflow, Hugging Face, LangChain, and Vector Databases.
- Clear communication and strong problem solving skills.""",

    "Senior Full Stack Engineer": """Job Title: Senior Full Stack Engineer
Location: Hyderabad / Remote

About the Role:
Join our product engineering team to build fast, accessible SaaS dashboards and scalable backend services used by tens of thousands of customers every day.

Key Responsibilities:
- Build polished, responsive UI components in React, Next.js, TypeScript, and Tailwind CSS with high accessibility standards.
- Design and maintain reliable backend microservices and REST APIs / GraphQL endpoints using Node.js, PostgreSQL, and Redis.
- Containerize services with Docker, deploy to AWS with CI/CD automation, and implement observability using Prometheus/Grafana monitoring.
- Lead system design reviews, enforce unit testing with Jest and Playwright, and mentor junior developers.

Required Skills & Qualifications:
- 3+ years working with JavaScript, TypeScript, React, Next.js, HTML, and CSS.
- Strong backend experience with Node.js, Express.js, REST APIs, PostgreSQL, Redis, and Authentication (OAuth2 / JWT).
- Familiarity with Docker, Kubernetes, AWS, CI/CD, Git, and System Design principles.
- Experience with Testing (Jest, Selenium/Playwright), Agile workflows, Leadership, and cross-functional collaboration.""",

    "Product Data Analyst": """Job Title: Product Data Analyst
Location: Pune / Hybrid

About the Role:
We are seeking an analytical storyteller to partner with Product and Growth teams, uncover user behavior insights, and drive data-informed product roadmaps.

Key Responsibilities:
- Write complex SQL queries (window functions, CTEs) against PostgreSQL, Snowflake, or BigQuery data warehouses.
- Perform exploratory data analysis, cohort retention modeling, and A/B testing using Python, Pandas, NumPy, and Statistics.
- Build interactive self-serve dashboards in Power BI, Tableau, and Streamlit/Plotly for executive leadership.
- Partner with Data Engineers to define ETL requirements, ensure metric quality, and automate reporting pipelines.

Required Skills & Qualifications:
- 1–3 years of experience in Data Analysis, Business Intelligence, or Product Analytics.
- Strong proficiency in SQL, Python, Pandas, Excel, Statistics, and Data Visualization (Power BI or Tableau).
- Bonus: Experience with BigQuery, Snowflake, Apache Airflow, Machine Learning fundamentals, and Git.
- Strong communication, stakeholder collaboration, and problem solving skills.""",
}


def load_sample_pdf_bytes(sample_key: str) -> tuple[bytes, str]:
    """
    Return the raw bytes and filename for one of the sample PDF resumes.
    Regenerates the files automatically if `sample_files/` is missing.
    """
    spec = SAMPLE_RESUMES[sample_key]
    file_name = spec["file_name"]
    pdf_path = os.path.join(SAMPLE_DIR, file_name)
    if not os.path.exists(pdf_path):
        generate_all_sample_pdfs(SAMPLE_DIR)
    with open(pdf_path, "rb") as handle:
        return handle.read(), file_name
