"""
skill_extractor.py
------------------
Extracts, normalizes, and categorizes technical and soft skills from
resume text and job descriptions using a curated dictionary and
careful word-boundary regex matching.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

# Curated skill dictionary organized by category.
# Each canonical skill name maps to a list of regex-safe aliases/synonyms.
# Keeping canonical names consistent ensures accurate resume-vs-JD matching.
SKILL_TAXONOMY: Dict[str, Dict[str, List[str]]] = {
    "Programming Languages": {
        "Python": ["python", "python3"],
        "JavaScript": ["javascript", "js", "ecmascript", "es6"],
        "TypeScript": ["typescript", "ts"],
        "Java": ["java"],
        "C++": ["c++", "cpp"],
        "C#": ["c#", "csharp"],
        "C": ["c language", "c programming"],
        "Go": ["golang", "go language", "go programming"],
        "Rust": ["rust", "rustlang"],
        "SQL": ["sql", "t-sql", "pl/sql"],
        "R": ["r programming", "r language", "rstudio"],
        "Scala": ["scala"],
        "Kotlin": ["kotlin"],
        "Swift": ["swift"],
        "PHP": ["php"],
        "Ruby": ["ruby"],
        "Bash": ["bash", "shell scripting", "shell script"],
        "MATLAB": ["matlab"],
    },
    "Data Science & AI": {
        "Machine Learning": ["machine learning", "ml algorithms", "supervised learning", "unsupervised learning"],
        "Deep Learning": ["deep learning", "neural networks", "cnn", "rnn", "lstm"],
        "Natural Language Processing": ["natural language processing", "nlp", "text mining", "topic modeling"],
        "Computer Vision": ["computer vision", "opencv", "image processing", "object detection"],
        "Generative AI": ["generative ai", "genai", "llm", "llms", "large language models", "rag", "prompt engineering"],
        "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "TensorFlow": ["tensorflow", "keras"],
        "PyTorch": ["pytorch"],
        "XGBoost": ["xgboost", "lightgbm", "catboost"],
        "Statistics": ["statistics", "statistical analysis", "statistical modeling", "hypothesis testing", "a/b testing", "ab testing"],
        "Data Analysis": ["data analysis", "data analytics", "exploratory data analysis", "eda"],
        "Data Visualization": ["data visualization", "data viz", "storytelling with data"],
        "Plotly": ["plotly"],
        "Matplotlib": ["matplotlib", "seaborn"],
        "Power BI": ["power bi", "powerbi"],
        "Tableau": ["tableau"],
        "Excel": ["microsoft excel", "excel", "vlookup", "pivot tables"],
        "Feature Engineering": ["feature engineering", "feature selection"],
        "MLOps": ["mlops", "mlflow", "kubeflow", "model deployment", "model monitoring"],
        "LangChain": ["langchain", "llamaindex"],
        "Hugging Face": ["hugging face", "huggingface", "transformers"],
        "Apache Spark": ["apache spark", "pyspark", "spark"],
        "Apache Airflow": ["apache airflow", "airflow"],
        "ETL": ["etl", "elt", "data pipelines", "data pipeline"],
    },
    "Web & Frontend": {
        "React": ["react", "react.js", "reactjs"],
        "Next.js": ["next.js", "nextjs"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Angular": ["angular", "angularjs"],
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
        "Tailwind CSS": ["tailwind", "tailwind css", "tailwindcss"],
        "Bootstrap": ["bootstrap"],
        "Redux": ["redux", "zustand"],
        "Streamlit": ["streamlit"],
        "Responsive Design": ["responsive design", "mobile-first"],
        "UI/UX Design": ["ui/ux", "ux design", "ui design", "figma", "wireframing"],
        "Accessibility": ["accessibility", "wcag", "a11y"],
    },
    "Backend & APIs": {
        "Node.js": ["node.js", "nodejs", "node js"],
        "Express.js": ["express.js", "expressjs"],
        "Django": ["django", "django rest framework", "drf"],
        "Flask": ["flask"],
        "FastAPI": ["fastapi"],
        "Spring Boot": ["spring boot", "springboot"],
        "REST APIs": ["rest api", "rest apis", "restful api", "restful apis", "restful"],
        "GraphQL": ["graphql"],
        "Microservices": ["microservices", "microservice architecture"],
        "WebSockets": ["websocket", "websockets"],
        "Authentication": ["oauth", "oauth2", "jwt", "sso", "authentication"],
        "Apache Kafka": ["kafka", "apache kafka"],
        "RabbitMQ": ["rabbitmq", "celery"],
        "System Design": ["system design", "distributed systems", "scalability", "high availability"],
    },
    "Databases": {
        "PostgreSQL": ["postgresql", "postgres"],
        "MySQL": ["mysql"],
        "MongoDB": ["mongodb", "mongo"],
        "Redis": ["redis"],
        "SQLite": ["sqlite"],
        "Oracle": ["oracle db", "oracle database"],
        "SQL Server": ["sql server", "mssql"],
        "Elasticsearch": ["elasticsearch", "opensearch"],
        "Snowflake": ["snowflake"],
        "BigQuery": ["bigquery", "google bigquery"],
        "Firebase": ["firebase", "firestore"],
        "Supabase": ["supabase"],
        "Vector Databases": ["vector database", "vector databases", "pinecone", "chromadb", "faiss", "weaviate", "pgvector"],
    },
    "Cloud & DevOps": {
        "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda", "sagemaker", "rds"],
        "Google Cloud": ["google cloud", "gcp", "google cloud platform", "cloud run", "vertex ai"],
        "Azure": ["azure", "microsoft azure", "azure ml"],
        "Docker": ["docker", "containerization", "containers"],
        "Kubernetes": ["kubernetes", "k8s", "helm"],
        "CI/CD": ["ci/cd", "cicd", "github actions", "gitlab ci", "jenkins", "circleci"],
        "Terraform": ["terraform", "infrastructure as code", "iac"],
        "Linux": ["linux", "unix", "ubuntu"],
        "Git": ["git", "github", "gitlab", "bitbucket", "version control"],
        "Nginx": ["nginx", "apache http"],
        "Monitoring": ["prometheus", "grafana", "datadog", "observability"],
    },
    "Testing & Tools": {
        "Pytest": ["pytest", "unittest"],
        "Jest": ["jest", "vitest", "mocha"],
        "Selenium": ["selenium", "playwright", "cypress"],
        "Unit Testing": ["unit testing", "unit tests", "integration testing", "tdd"],
        "Postman": ["postman", "swagger", "openapi"],
        "Jira": ["jira", "confluence", "linear", "notion"],
        "Jupyter": ["jupyter", "jupyter notebook", "google colab"],
    },
    "Soft Skills & Practices": {
        "Agile": ["agile", "scrum", "kanban", "sprint planning"],
        "Communication": ["communication", "written communication", "verbal communication", "presentation skills"],
        "Leadership": ["leadership", "team lead", "mentoring", "mentored", "leading teams"],
        "Collaboration": ["collaboration", "cross-functional", "teamwork", "stakeholder management"],
        "Problem Solving": ["problem solving", "problem-solving", "critical thinking", "analytical thinking"],
        "Project Management": ["project management", "roadmap", "product management"],
        "Time Management": ["time management", "prioritization", "multitasking"],
    },
}

# Build fast lookup maps once at import time.
SKILL_TO_CATEGORY: Dict[str, str] = {}
_COMPILED_PATTERNS: List[Tuple[str, str, re.Pattern]] = []


def _compile_alias_pattern(alias: str) -> re.Pattern:
    """
    Build a regex that matches a skill alias safely without matching
    inside unrelated words (e.g., prevents 'git' matching 'digital').
    Handles special punctuation like C++, C#, .NET, CI/CD, Node.js.
    """
    escaped = re.escape(alias.lower())
    # Use non-alphanumeric boundaries instead of \b so symbols like + and # work.
    pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
    return re.compile(pattern, re.IGNORECASE)


for _category, _skills in SKILL_TAXONOMY.items():
    for _canonical, _aliases in _skills.items():
        SKILL_TO_CATEGORY[_canonical] = _category
        # Sort longest aliases first for cleaner matching priority.
        for _alias in sorted(_aliases, key=len, reverse=True):
            _COMPILED_PATTERNS.append((_canonical, _category, _compile_alias_pattern(_alias)))

# Ambiguous single-letter or ultra-short aliases checked with case-sensitive patterns
# so uppercase "R" or "C" or "Go" in technical lists are detected safely.
_CASE_SENSITIVE_EXTRA: List[Tuple[str, str, re.Pattern]] = [
    ("R", "Programming Languages", re.compile(r"(?:^|[\s,|/(\[])R(?:[\s,|/)\].:;]|$)")),
    ("Go", "Programming Languages", re.compile(r"(?:^|[\s,|/(\[])Go(?=[,\s|/)\]]|$)")),
    ("C", "Programming Languages", re.compile(r"(?:^|[\s,|/(\[])C(?=[,\s|/)\]]+(?:C\+\+|Python|Java|SQL|Linux|Assembly|Rust|Go|\|))")),
]


def extract_skills(text: str) -> Dict[str, List[str]]:
    """
    Extract skills grouped by category from the given text.

    Returns:
        Dict mapping category name -> sorted list of detected canonical skill names.
    """
    if not text or not text.strip():
        return {}

    found_by_category: Dict[str, set] = {}
    # Collapse line breaks so multi-word skills wrapped across PDF lines
    # (e.g., "Data\nVisualization", "Problem\nSolving") match reliably.
    normalized_text = re.sub(r"\s+", " ", text)
    lower_text = normalized_text.lower()

    for canonical, category, pattern in _COMPILED_PATTERNS:
        if canonical in found_by_category.get(category, set()):
            continue
        if pattern.search(lower_text):
            found_by_category.setdefault(category, set()).add(canonical)

    # Run careful case-sensitive checks for R, Go, C.
    # For "Go", require at least one programming-related context word nearby
    # or explicit listing separators to avoid false matches like "Go to market".
    for canonical, category, pattern in _CASE_SENSITIVE_EXTRA:
        if canonical in found_by_category.get(category, set()):
            continue
        if canonical == "Go":
            match = pattern.search(normalized_text)
            if match:
                snippet = normalized_text[max(0, match.start() - 25): min(len(normalized_text), match.end() + 25)].lower()
                if not re.search(r"\bgo\s+(to|live|above|beyond|through|with|forward|ahead|getter|market)\b", snippet):
                    found_by_category.setdefault(category, set()).add(canonical)
        elif canonical == "R":
            # Avoid matching middle initials like "John R. Smith" or "A. R."
            match = pattern.search(normalized_text)
            if match:
                before = normalized_text[max(0, match.start() - 12): match.start()]
                after = normalized_text[match.end(): min(len(normalized_text), match.end() + 12)]
                is_initial = bool(re.search(r"[A-Z][a-z]+\s+$", before)) and bool(re.match(r"^\s*[A-Z][a-z]+", after))
                is_skills_context = bool(re.search(r"python|sql|pandas|tableau|power\s*bi|stats|statistics|matlab|sas|spark|excel|skills", normalized_text[max(0, match.start() - 60): min(len(normalized_text), match.end() + 60)], re.I))
                if not is_initial and is_skills_context:
                    found_by_category.setdefault(category, set()).add(canonical)
        else:
            if pattern.search(normalized_text):
                found_by_category.setdefault(category, set()).add(canonical)

    # Preserve taxonomy category ordering for clean display.
    ordered: Dict[str, List[str]] = {}
    for cat in SKILL_TAXONOMY:
        if cat in found_by_category:
            ordered[cat] = sorted(found_by_category[cat])
    return ordered


def flatten_skills(skills_by_category: Dict[str, List[str]]) -> List[str]:
    """Return a sorted, deduplicated flat list of skills from categorized dict."""
    flat = set()
    for items in skills_by_category.values():
        flat.update(items)
    return sorted(flat)


def get_skill_category(skill: str) -> str:
    """Return the category name for a canonical skill."""
    return SKILL_TO_CATEGORY.get(skill, "Other")


def count_skill_mentions(text: str, skills: List[str]) -> Dict[str, int]:
    """Count how many times each canonical skill (or any of its aliases) appears in text."""
    counts: Dict[str, int] = {}
    if not text:
        return counts
    lower_text = text.lower()
    skill_set = set(skills)

    for category, mapping in SKILL_TAXONOMY.items():
        for canonical, aliases in mapping.items():
            if canonical not in skill_set:
                continue
            total = 0
            for alias in aliases:
                total += len(_compile_alias_pattern(alias).findall(lower_text))
            # Count safe uppercase occurrences for R/Go when needed
            if total == 0 and canonical in {"R", "Go", "C"}:
                total = 1
            counts[canonical] = max(total, 1) if canonical in skill_set else 0
    return counts


def get_all_supported_skills() -> List[str]:
    """Return a sorted list of all canonical skills supported by CareerLens."""
    return sorted(SKILL_TO_CATEGORY.keys())
