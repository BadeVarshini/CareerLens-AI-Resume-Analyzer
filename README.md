# 🔍 CareerLens – AI-Powered Resume Analyzer & Job Match Assistant

**CareerLens** is a modern, full-featured Streamlit SaaS application that helps job seekers analyze PDF resumes, compare them against job descriptions using **TF-IDF & cosine similarity**, uncover missing skills, and prepare for technical and HR interviews — completely free with **no API keys required**.

---

## ✨ Features

- **Modern SaaS Landing Page & Dashboard** — Clean blue, purple, and white theme with responsive cards, sidebar navigation, and interactive Plotly charts.
- **PDF Resume Upload & Validation** — Extracts readable text using `pypdf` and gracefully handles empty files, wrong extensions, corrupted PDFs, password-protected PDFs, and scanned/image-only PDFs.
- **Structured Resume Analysis** — Detects contact details (name, email, phone, LinkedIn, GitHub), categorized technical & soft skills (`109` canonical skills with aliases), education, estimated years of experience, job roles, top keywords, and an 8-point quality audit checklist.
- **TF-IDF Job Matching (0–100)** — Compares resume text and pasted job descriptions using Scikit-learn's `TfidfVectorizer` (unigrams, sublinear TF) and `cosine_similarity`, reporting both the raw TF-IDF similarity score and a transparent blended match score (`40% TF-IDF + 60% Skill Match Rate`).
- **Skill Gap Analysis & Recommendations** — Clearly separates matched, missing, and bonus skills, plots category-level coverage and TF-IDF keyword weights, and delivers prioritized tailoring recommendations.
- **Personalized Interview Preparation** — Generates relevant Technical, System Design, and STAR-method HR practice questions mapped to your detected skills and missing job description gaps, with difficulty/category filters, search, practice progress tracking, and CSV export.
- **Built-in Sample PDFs & Job Descriptions** — Three realistic sample PDF resumes and matching job descriptions included so every feature can be tested with one click.
- **Exportable Reports** — Download extracted resume text (`.txt`), skill gap breakdown (`.csv`), interview prep sheet (`.csv`), and full executive report (`.md`).

---

## 🛠️ Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend & App Framework | Python + [Streamlit](https://streamlit.io/) |
| Text Extraction | [PyPDF](https://pypdf.readthedocs.io/) |
| Matching & NLP | [Scikit-learn](https://scikit-learn.org/) (`TfidfVectorizer`, `cosine_similarity`) |
| Data Processing | [Pandas](https://pandas.pydata.org/) |
| Visualizations | [Plotly](https://plotly.com/python/) |

---

## 📁 Project Structure

```text
careerlens/
├── .streamlit/
│   └── config.toml             # Blue/purple/white SaaS theme & upload limits
├── sample_files/               # Auto-generated real PDF sample resumes
│   ├── aarav_sharma_ml_engineer.pdf
│   ├── priya_nair_fullstack_dev.pdf
│   └── rohan_mehta_data_analyst.pdf
├── tests/
│   └── test_core.py            # Automated unit tests for core modules
├── app.py                      # Main Streamlit application & dashboard UI
├── styles.py                   # Custom CSS styling
├── resume_processor.py         # PDF validation, extraction, entities & quality audit
├── skill_extractor.py          # Curated multi-category skill dictionary & matching
├── job_matcher.py              # TF-IDF cosine similarity, skill gaps & recommendations
├── interview_questions.py      # Structured Technical, System Design & HR question bank
├── sample_data.py              # Sample PDF loaders & realistic job descriptions
├── generate_sample_pdfs.py     # Pure-Python generator for sample PDF resumes
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

---

## 🚀 Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/BadeVarshini/CareerLens-AI-Resume-Analyzer.git
   cd CareerLens-AI-Resume-Analyzer
   ```

2. **Create & activate a virtual environment (recommended)**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # macOS / Linux
   # .venv\Scripts\activate         # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate sample PDF resumes (already included, optional to regenerate)**
   ```bash
   python3 generate_sample_pdfs.py
   ```

5. **Launch the app**
   ```bash
   streamlit run app.py
   ```

   Open the local URL displayed in your terminal (typically `http://localhost:8501`).

---

## 🧪 Run Automated Tests

```bash
pip install pytest
pytest -v
```

Tests verify PDF validation (empty, non-PDF, corrupted, image-only), skill extraction precision (avoiding false positives), education/experience extraction, TF-IDF cosine similarity calculations, skill gap recommendations, and interview question personalization.

---

## ☁️ Deploy on Streamlit Community Cloud

1. Push the `careerlens/` folder to a public (or private) **GitHub repository**.
   - Ensure `app.py`, `requirements.txt`, all `.py` modules, `.streamlit/config.toml`, and `sample_files/` are committed.
2. Sign in to [share.streamlit.io](https://share.streamlit.io/) with your GitHub account.
3. Click **New app** → **Use existing repo**.
4. Select:
   - **Repository:** `BadeVarshini/CareerLens-AI-Resume-Analyzer`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **Deploy!**
   - No API keys or `secrets.toml` configuration are required.
   - Streamlit Community Cloud automatically installs packages from `requirements.txt` and applies `.streamlit/config.toml`.

---

## 📄 License

MIT License — feel free to learn from, customize, and deploy CareerLens for your portfolio or job search.
