"""
interview_questions.py
----------------------
Structured Technical, System Design, and Behavioral/HR interview question bank
mapped to candidate skills detected from the resume (and optional job description
skill gaps). No external API keys required.
"""

from __future__ import annotations

from typing import Dict, List, Optional

# Skill-specific technical interview questions.
# Each entry: (difficulty, question, answer_tip)
TECHNICAL_QUESTION_BANK: Dict[str, List[Dict[str, str]]] = {
    "Python": [
        {
            "difficulty": "Easy",
            "question": "Explain the difference between a list, tuple, set, and dictionary in Python. When would you choose each?",
            "tip": "Cover mutability, ordering, uniqueness, lookup time complexity (O(1) hash lookup for sets/dicts), and memory footprint.",
        },
        {
            "difficulty": "Medium",
            "question": "How do Python decorators and generators work? Give a real-world example where you used them.",
            "tip": "Explain closures/wrappers for decorators (e.g., logging, caching, auth) and lazy evaluation with `yield` for memory-efficient streaming.",
        },
        {
            "difficulty": "Hard",
            "question": "What is Python's Global Interpreter Lock (GIL), and how do you handle CPU-bound vs I/O-bound concurrency?",
            "tip": "Contrast `threading`/`asyncio` for I/O-bound tasks with `multiprocessing` or C-extensions for CPU-bound workloads.",
        },
    ],
    "SQL": [
        {
            "difficulty": "Easy",
            "question": "What is the difference between `WHERE` and `HAVING`, and between `INNER JOIN` and `LEFT JOIN`?",
            "tip": "Clarify row-level filtering before aggregation (`WHERE`) vs group-level filtering after `GROUP BY` (`HAVING`).",
        },
        {
            "difficulty": "Medium",
            "question": "How do window functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`/`LEAD`) differ from `GROUP BY`?",
            "tip": "Emphasize that window functions preserve individual rows while calculating running totals, rankings, or period-over-period comparisons.",
        },
        {
            "difficulty": "Hard",
            "question": "How would you diagnose and optimize a slow SQL query running against a 50-million-row table?",
            "tip": "Discuss `EXPLAIN ANALYZE`, composite indexing, avoiding `SELECT *`, partitioning, and eliminating non-sargable predicates.",
        },
    ],
    "Pandas": [
        {
            "difficulty": "Easy",
            "question": "How do you handle missing values and duplicate rows in a Pandas DataFrame?",
            "tip": "Mention `isna()`, `dropna()`, `fillna()` strategies (mean/median/mode/forward-fill), and `drop_duplicates(subset=...)`.",
        },
        {
            "difficulty": "Medium",
            "question": "Explain the difference between `loc`, `iloc`, and chained indexing. Why should vectorized operations replace `iterrows()`?",
            "tip": "Highlight label-based vs positional indexing, avoiding `SettingWithCopyWarning`, and NumPy-backed C-speed vectorization.",
        },
    ],
    "NumPy": [
        {
            "difficulty": "Medium",
            "question": "What is broadcasting in NumPy, and what rules govern whether two arrays are broadcast-compatible?",
            "tip": "Explain trailing dimension alignment (equal or 1) and how broadcasting avoids copying data in memory.",
        },
    ],
    "Scikit-learn": [
        {
            "difficulty": "Medium",
            "question": "Why should you use `Pipeline` and `ColumnTransformer` in Scikit-learn instead of fitting scalers on the full dataset?",
            "tip": "Focus on preventing data leakage during cross-validation, reproducibility, and cleaner deployment.",
        },
        {
            "difficulty": "Medium",
            "question": "How do you perform hyperparameter tuning and handle imbalanced datasets in Scikit-learn?",
            "tip": "Discuss `StratifiedKFold`, `GridSearchCV`/`RandomizedSearchCV`, `class_weight='balanced'`, precision-recall curves, and threshold tuning.",
        },
    ],
    "Machine Learning": [
        {
            "difficulty": "Easy",
            "question": "Explain the bias–variance tradeoff. How do you detect and fix overfitting vs underfitting?",
            "tip": "Tie to learning curves, regularization (L1/L2), cross-validation, feature selection, and ensemble methods.",
        },
        {
            "difficulty": "Medium",
            "question": "Which evaluation metrics would you choose for a fraud detection model versus a house price regression model, and why?",
            "tip": "Discuss Precision, Recall, F1, PR-AUC for imbalanced classification vs RMSE, MAE, R² for regression.",
        },
        {
            "difficulty": "Hard",
            "question": "Walk through how you would design, validate, and monitor an end-to-end machine learning model in production.",
            "tip": "Cover data validation, baseline model, offline vs online metrics, A/B rollout, data drift/concept drift alerts, and retraining pipelines.",
        },
    ],
    "Deep Learning": [
        {
            "difficulty": "Medium",
            "question": "What causes vanishing and exploding gradients in deep neural networks, and how are they mitigated?",
            "tip": "Mention ReLU/GELU activations, batch/layer normalization, residual skip connections, careful initialization, and gradient clipping.",
        },
        {
            "difficulty": "Hard",
            "question": "Explain self-attention in Transformer architectures and why it replaced RNNs for most sequence tasks.",
            "tip": "Cover Query/Key/Value projections, parallelization over sequence positions, and long-range dependency handling.",
        },
    ],
    "Natural Language Processing": [
        {
            "difficulty": "Medium",
            "question": "Compare Bag-of-Words, TF-IDF, and dense embeddings (Word2Vec / BERT). When is TF-IDF still the right choice?",
            "tip": "Highlight speed, interpretability, exact keyword matching, zero-training simplicity, and small-dataset reliability of TF-IDF.",
        },
        {
            "difficulty": "Hard",
            "question": "How would you evaluate a text summarization or RAG question-answering system?",
            "tip": "Mention retrieval metrics (Recall@k, MRR), faithfulness/groundedness, hallucination checks, and human evaluation rubrics.",
        },
    ],
    "Generative AI": [
        {
            "difficulty": "Medium",
            "question": "How does Retrieval-Augmented Generation (RAG) reduce hallucinations compared to standalone LLMs?",
            "tip": "Explain chunking, embeddings, vector retrieval, grounding context in prompts, citation checks, and fallback behavior.",
        },
        {
            "difficulty": "Hard",
            "question": "How do you decide between prompt engineering, RAG, and fine-tuning for a business LLM application?",
            "tip": "Compare latency, cost, dynamic vs static knowledge, tone/format adherence, and evaluation complexity.",
        },
    ],
    "TensorFlow": [
        {
            "difficulty": "Medium",
            "question": "How do you prevent overfitting and optimize training speed when building models with TensorFlow/Keras?",
            "tip": "Mention Dropout, EarlyStopping, mixed precision (`float16`), `tf.data` prefetching, and learning rate schedules.",
        },
    ],
    "PyTorch": [
        {
            "difficulty": "Medium",
            "question": "Walk through a standard PyTorch training loop. Why is `optimizer.zero_grad()` necessary on every step?",
            "tip": "PyTorch accumulates gradients by default; cover `model.train()` vs `model.eval()`, `torch.no_grad()`, forward/loss/backward/step.",
        },
    ],
    "XGBoost": [
        {
            "difficulty": "Medium",
            "question": "How does gradient boosting (XGBoost/LightGBM) differ from Random Forest, and which hyperparameters matter most?",
            "tip": "Compare sequential residual fitting vs parallel bagging; mention `learning_rate`, `max_depth`, `n_estimators`, `subsample`, and `colsample_bytree`.",
        },
    ],
    "Statistics": [
        {
            "difficulty": "Easy",
            "question": "Explain p-value and statistical significance in plain language to a non-technical product manager.",
            "tip": "Avoid saying 'probability the hypothesis is true'; explain how surprising the observed result is under the null hypothesis.",
        },
        {
            "difficulty": "Medium",
            "question": "How do you properly design and interpret an A/B test (sample size, power, peeking, guardrail metrics)?",
            "tip": "Cover minimum detectable effect, statistical power (80%), significance level (5%), avoiding early stopping, and checking guardrail metrics.",
        },
    ],
    "Data Analysis": [
        {
            "difficulty": "Medium",
            "question": "Walk through how you approach a messy, unfamiliar dataset from raw extract to executive recommendation.",
            "tip": "Describe profiling, data quality checks, hypothesis-driven EDA, segmentation, outlier review, and clear storytelling.",
        },
    ],
    "Data Visualization": [
        {
            "difficulty": "Easy",
            "question": "How do you decide which chart type to use for comparison, composition, distribution, and trend data?",
            "tip": "Give concrete examples (bar for comparison, line for time trends, histogram/box for distribution, avoid cluttered pie charts).",
        },
    ],
    "Power BI": [
        {
            "difficulty": "Medium",
            "question": "What is the difference between calculated columns and DAX measures in Power BI?",
            "tip": "Row-context precomputed storage vs filter-context dynamic aggregation computed at query time.",
        },
    ],
    "Tableau": [
        {
            "difficulty": "Medium",
            "question": "Explain the difference between a live connection and an extract in Tableau, and how LOD expressions work.",
            "tip": "Contrast freshness vs dashboard speed, and describe `FIXED`, `INCLUDE`, and `EXCLUDE` Level of Detail calculations.",
        },
    ],
    "Excel": [
        {
            "difficulty": "Easy",
            "question": "When would you use `INDEX/MATCH` or `XLOOKUP` instead of `VLOOKUP`, and how do Pivot Tables speed up analysis?",
            "tip": "Discuss leftward lookups, column insertion resilience, exact-match defaults, and dynamic summarization.",
        },
    ],
    "Apache Spark": [
        {
            "difficulty": "Medium",
            "question": "What is the difference between narrow and wide transformations in Spark, and how do you avoid data skew?",
            "tip": "Mention shuffles in `groupBy`/`join`, salting keys, broadcast joins for small lookup tables, and repartitioning.",
        },
    ],
    "Apache Airflow": [
        {
            "difficulty": "Medium",
            "question": "How do you make Airflow DAGs idempotent and handle task retries or backfills reliably?",
            "tip": "Explain partition-scoped writes, using execution date (`logical_date`), atomic swaps, and avoiding heavy computation on the scheduler.",
        },
    ],
    "ETL": [
        {
            "difficulty": "Medium",
            "question": "Compare ETL vs ELT pipelines and explain how you ensure data quality across pipeline stages.",
            "tip": "Cover schema checks, null/duplicate assertions, row-count reconciliation, dead-letter queues, and freshness SLAs.",
        },
    ],
    "MLOps": [
        {
            "difficulty": "Hard",
            "question": "How do you track experiments, version models/data, and automate retraining in a production ML workflow?",
            "tip": "Reference model registries (e.g., MLflow), reproducibility, CI/CD for ML tests, shadow deployments, and drift monitoring.",
        },
    ],
    "JavaScript": [
        {
            "difficulty": "Easy",
            "question": "Explain the difference between `var`, `let`, and `const`, as well as `==` vs `===`.",
            "tip": "Cover function vs block scoping, hoisting, temporal dead zone, and strict equality without type coercion.",
        },
        {
            "difficulty": "Medium",
            "question": "How does the JavaScript Event Loop handle Promises (microtasks) versus `setTimeout` (macrotasks)?",
            "tip": "Walk through call stack, microtask queue draining completely before the next macrotask, and rendering frames.",
        },
    ],
    "TypeScript": [
        {
            "difficulty": "Medium",
            "question": "When would you choose `interface` vs `type`, and what are generics or utility types (`Partial`, `Pick`, `Omit`) useful for?",
            "tip": "Explain extensibility/declaration merging, unions/intersections, and keeping APIs strongly typed without duplicating shapes.",
        },
    ],
    "React": [
        {
            "difficulty": "Easy",
            "question": "Explain the difference between props and state, and why keys are important when rendering lists in React.",
            "tip": "Mention reconciliation stability, avoiding array index keys when items reorder, and unidirectional data flow.",
        },
        {
            "difficulty": "Medium",
            "question": "How do `useEffect`, `useMemo`, and `useCallback` work, and what are common pitfalls with dependency arrays?",
            "tip": "Cover cleanup functions, infinite re-render loops, stale closures, and avoiding premature memoization.",
        },
    ],
    "Next.js": [
        {
            "difficulty": "Medium",
            "question": "Compare Server-Side Rendering (SSR), Static Site Generation (SSG), and Client Components in Next.js.",
            "tip": "Discuss SEO, bundle size, data freshness, caching, and when interactivity requires `'use client'`.",
        },
    ],
    "HTML": [
        {
            "difficulty": "Easy",
            "question": "What is semantic HTML and why does it matter for SEO and web accessibility?",
            "tip": "Mention `<header>`, `<nav>`, `<main>`, `<article>`, `<button>` vs `<div>`, screen readers, and keyboard navigation.",
        },
    ],
    "CSS": [
        {
            "difficulty": "Easy",
            "question": "When should you use Flexbox versus CSS Grid for responsive layouts?",
            "tip": "Flexbox excels at 1D alignment (rows or columns); Grid shines for 2D page and dashboard layouts.",
        },
    ],
    "Node.js": [
        {
            "difficulty": "Medium",
            "question": "Why is Node.js effective for high-concurrency I/O workloads, and how should you structure Express error handling?",
            "tip": "Mention non-blocking event-driven architecture, centralized error middleware, async error propagation, and graceful shutdown.",
        },
    ],
    "FastAPI": [
        {
            "difficulty": "Medium",
            "question": "How do Pydantic validation and dependency injection work in FastAPI, and when should you use `async def` vs `def` endpoints?",
            "tip": "Highlight automatic OpenAPI docs, strict request/response schemas, and avoiding blocking calls inside `async def`.",
        },
    ],
    "Django": [
        {
            "difficulty": "Medium",
            "question": "Explain Django's MVT architecture and how you prevent the N+1 query problem in Django ORM.",
            "tip": "Cover `select_related` (ForeignKey joins) and `prefetch_related` (many-to-many / reverse lookups).",
        },
    ],
    "Flask": [
        {
            "difficulty": "Easy",
            "question": "How do Blueprints and application factories help organize a growing Flask application?",
            "tip": "Discuss modular routes, easier testing with separate configs, and avoiding circular imports.",
        },
    ],
    "Java": [
        {
            "difficulty": "Medium",
            "question": "Explain the difference between abstract classes and interfaces in Java, and how `HashMap` works internally.",
            "tip": "Cover hashing, bucket collisions, `equals()`/`hashCode()` contract, and treeification in Java 8+.",
        },
    ],
    "C++": [
        {
            "difficulty": "Medium",
            "question": "What is RAII in C++, and how do `unique_ptr`, `shared_ptr`, and `weak_ptr` prevent memory leaks?",
            "tip": "Cover deterministic cleanup in destructors, ownership semantics, and breaking reference cycles.",
        },
    ],
    "Go": [
        {
            "difficulty": "Medium",
            "question": "How do goroutines and channels differ from OS threads, and how do you prevent goroutine leaks?",
            "tip": "Mention lightweight M:N scheduling, buffered vs unbuffered channels, and using `context.Context` for cancellation.",
        },
    ],
    "REST APIs": [
        {
            "difficulty": "Easy",
            "question": "Explain idempotency in HTTP methods (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) and key status codes (200, 201, 400, 401, 403, 404, 429, 500).",
            "tip": "Connect idempotency to safe client retries and highlight authentication (401) vs authorization (403).",
        },
    ],
    "GraphQL": [
        {
            "difficulty": "Medium",
            "question": "What problems does GraphQL solve compared to REST, and what trade-offs does it introduce (caching, N+1)?",
            "tip": "Cover over-fetching/under-fetching, DataLoader batching, query complexity limits, and HTTP caching nuances.",
        },
    ],
    "PostgreSQL": [
        {
            "difficulty": "Medium",
            "question": "What are ACID properties, transaction isolation levels, and when would you use a JSONB column in PostgreSQL?",
            "tip": "Highlight GIN indexing on JSONB, Read Committed vs Serializable trade-offs, and MVCC concurrency.",
        },
    ],
    "MongoDB": [
        {
            "difficulty": "Medium",
            "question": "In MongoDB schema design, how do you decide between embedding documents versus referencing them?",
            "tip": "Base the decision on read/write access patterns, document size limits (16 MB), and cardinality.",
        },
    ],
    "Redis": [
        {
            "difficulty": "Medium",
            "question": "Describe common Redis caching patterns (cache-aside, write-through) and how to prevent cache stampedes.",
            "tip": "Mention TTL jitter, mutex/locking, LRU eviction policies, and Pub/Sub or rate limiting use cases.",
        },
    ],
    "Docker": [
        {
            "difficulty": "Easy",
            "question": "Explain the difference between a Docker image, container, volume, and multi-stage build.",
            "tip": "Show how multi-stage builds shrink production image sizes and keep build secrets out of final layers.",
        },
    ],
    "Kubernetes": [
        {
            "difficulty": "Hard",
            "question": "Explain how Pods, Deployments, Services, and Readiness/Liveness Probes work together in Kubernetes.",
            "tip": "Distinguish traffic routing (readiness) from container restarts (liveness) and mention rolling updates.",
        },
    ],
    "AWS": [
        {
            "difficulty": "Medium",
            "question": "How would you architect a secure, scalable web app or ML inference API on AWS?",
            "tip": "Reference VPC/subnets, IAM least privilege, S3, ECS/EKS or Lambda, RDS, CloudWatch, and Secrets Manager.",
        },
    ],
    "Google Cloud": [
        {
            "difficulty": "Medium",
            "question": "Compare Cloud Run, GKE, and Compute Engine on GCP. When would you choose each?",
            "tip": "Contrast serverless container scaling, managed Kubernetes control, and full VM customization.",
        },
    ],
    "Azure": [
        {
            "difficulty": "Medium",
            "question": "How do you manage secrets, identity, and automated deployments in Microsoft Azure?",
            "tip": "Reference Key Vault, Managed Identities/Entra ID, App Service/AKS, and Azure DevOps or GitHub Actions.",
        },
    ],
    "CI/CD": [
        {
            "difficulty": "Medium",
            "question": "Walk through the stages of a reliable CI/CD pipeline and how you handle safe rollbacks.",
            "tip": "Linting, unit/integration tests, security scan, artifact build, staging smoke tests, canary/blue-green deploy, rollback trigger.",
        },
    ],
    "Git": [
        {
            "difficulty": "Easy",
            "question": "What is the difference between `git merge` and `git rebase`? When should you avoid rebasing?",
            "tip": "Merge preserves branch topology; rebase rewrites history for linearity. Avoid rebasing shared public branches.",
        },
    ],
    "System Design": [
        {
            "difficulty": "Hard",
            "question": "Design a URL shortener or job-matching notification service that handles 10,000 requests per second.",
            "tip": "Clarify functional/non-functional requirements, estimate traffic/storage, API design, DB sharding, caching, queues, and bottlenecks.",
        },
    ],
    "Microservices": [
        {
            "difficulty": "Hard",
            "question": "When should a team stick with a modular monolith versus splitting into microservices?",
            "tip": "Weigh team autonomy and independent scaling against network latency, distributed tracing, and eventual consistency overhead.",
        },
    ],
    "Streamlit": [
        {
            "difficulty": "Easy",
            "question": "How do `st.session_state`, `@st.cache_data`, and `@st.cache_resource` improve Streamlit app behavior?",
            "tip": "Explain Streamlit's top-to-bottom rerun model, caching serializable DataFrames vs shared ML models/DB connections.",
        },
    ],
    "Plotly": [
        {
            "difficulty": "Easy",
            "question": "How does Plotly Express differ from Plotly Graph Objects, and when would you switch to Graph Objects?",
            "tip": "Plotly Express for fast declarative charts; Graph Objects for custom multi-trace overlays, gauges, and fine-grained layout control.",
        },
    ],
    "Pytest": [
        {
            "difficulty": "Medium",
            "question": "How do Pytest fixtures, `parametrize`, and mocking help you write maintainable test suites?",
            "tip": "Demonstrate DRY setup/teardown, testing edge cases cleanly, and isolating external API or file I/O dependencies.",
        },
    ],
    "Linux": [
        {
            "difficulty": "Easy",
            "question": "Which Linux commands would you use to debug high CPU usage, out-of-disk errors, or a failing service?",
            "tip": "Mention `top`/`htop`, `df -h`/`du -sh`, `ps aux`, `ss -tulnp`, `journalctl`, and `tail -f`.",
        },
    ],
}

# Core HR & Behavioral questions (answered using the STAR method).
HR_QUESTION_BANK: List[Dict[str, str]] = [
    {
        "skill": "General HR",
        "difficulty": "Easy",
        "question": "Tell me about yourself and why you are excited about this specific role.",
        "tip": "Use Present → Past → Future (60–90 seconds): current focus, 1–2 relevant achievements, and why this team matches your trajectory.",
    },
    {
        "skill": "Problem Solving",
        "difficulty": "Medium",
        "question": "Tell me about a difficult technical or analytical problem you faced where the initial solution failed. What did you do next?",
        "tip": "Use STAR (Situation, Task, Action, Result). Focus on how you debugged systematically, stayed calm, and measured the outcome.",
    },
    {
        "skill": "Collaboration",
        "difficulty": "Medium",
        "question": "Describe a time you disagreed with a teammate, manager, or stakeholder. How did you resolve it?",
        "tip": "Show empathy, data-backed reasoning, openness to feedback, and commitment to the shared outcome once decided.",
    },
    {
        "skill": "Leadership",
        "difficulty": "Medium",
        "question": "Give an example of a project where you took ownership beyond your job description or mentored someone.",
        "tip": "Highlight proactive initiative, clear communication, and quantifiable team or delivery impact.",
    },
    {
        "skill": "Time Management",
        "difficulty": "Easy",
        "question": "How do you prioritize tasks when multiple urgent deadlines collide?",
        "tip": "Mention impact vs effort prioritization, early stakeholder communication, risk flagging, and avoiding silent delays.",
    },
    {
        "skill": "Communication",
        "difficulty": "Medium",
        "question": "Tell me about a time you had to explain a complex technical concept to a non-technical audience.",
        "tip": "Explain how you replaced jargon with business impact, visuals, or analogies and verified understanding.",
    },
    {
        "skill": "Growth Mindset",
        "difficulty": "Easy",
        "question": "What is a recent skill or technology you taught yourself, and how did you apply it to a project?",
        "tip": "Connect directly to one of your missing job description skills if you are actively learning it!",
    },
    {
        "skill": "Career Goals",
        "difficulty": "Easy",
        "question": "Where do you see yourself growing in the next 2–3 years, and what kind of team brings out your best work?",
        "tip": "Balance ambition (deeper mastery, broader impact) with alignment to the role's real growth opportunities.",
    },
]


def generate_interview_questions(
    detected_skills: List[str],
    missing_skills: Optional[List[str]] = None,
    include_hr: bool = True,
    max_per_skill: int = 2,
) -> List[Dict[str, str]]:
    """
    Build a personalized list of interview questions from the structured bank
    based on detected resume skills, missing JD skill gaps, and HR prompts.
    """
    missing_skills = missing_skills or []
    questions: List[Dict[str, str]] = []
    seen_questions = set()
    q_counter = 1

    # 1. Technical questions for detected candidate skills.
    for skill in detected_skills:
        bank_items = TECHNICAL_QUESTION_BANK.get(skill, [])
        for item in bank_items[:max_per_skill]:
            if item["question"] in seen_questions:
                continue
            seen_questions.add(item["question"])
            cat = "System Design" if skill in {"System Design", "Microservices"} else "Technical"
            questions.append({
                "id": f"Q{q_counter:02d}",
                "skill": skill,
                "category": cat,
                "difficulty": item["difficulty"],
                "question": item["question"],
                "tip": item["tip"],
                "source": "Detected Skill",
            })
            q_counter += 1

    # 2. High-priority technical questions targeting missing JD skills (gap prep).
    for skill in missing_skills:
        bank_items = TECHNICAL_QUESTION_BANK.get(skill, [])
        for item in bank_items[:1]:
            if item["question"] in seen_questions:
                continue
            seen_questions.add(item["question"])
            cat = "System Design" if skill in {"System Design", "Microservices"} else "Technical"
            questions.append({
                "id": f"Q{q_counter:02d}",
                "skill": skill,
                "category": cat,
                "difficulty": item["difficulty"],
                "question": item["question"],
                "tip": f"Gap Focus — {item['tip']}",
                "source": "Missing Skill Gap",
            })
            q_counter += 1

    # 3. Behavioral & HR questions (always helpful, tailored subtly if candidate has soft skills).
    if include_hr:
        for item in HR_QUESTION_BANK:
            if item["question"] in seen_questions:
                continue
            seen_questions.add(item["question"])
            questions.append({
                "id": f"Q{q_counter:02d}",
                "skill": item["skill"],
                "category": "Behavioral & HR",
                "difficulty": item["difficulty"],
                "question": item["question"],
                "tip": item["tip"],
                "source": "Core HR",
            })
            q_counter += 1

    return questions
