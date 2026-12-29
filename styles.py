"""
styles.py
---------
Custom CSS styling for CareerLens's modern blue, purple, and white SaaS design.
Centralizing CSS keeps `app.py` readable and beginner-friendly.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --cl-blue: #2563EB;
    --cl-blue-dark: #1D4ED8;
    --cl-purple: #7C3AED;
    --cl-indigo: #4F46E5;
    --cl-bg: #F8FAFC;
    --cl-card: #FFFFFF;
    --cl-border: #E2E8F0;
    --cl-text: #0F172A;
    --cl-muted: #475569;
    --cl-subtle: #64748B;
    --cl-success: #059669;
    --cl-success-bg: #ECFDF5;
    --cl-danger: #DC2626;
    --cl-danger-bg: #FEF2F2;
    --cl-warn: #D97706;
    --cl-warn-bg: #FFFBEB;
}

/* Base typography and background */
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: var(--cl-text);
}

.stApp {
    background:
        radial-gradient(circle at 0% 0%, rgba(37, 99, 235, 0.055) 0%, transparent 42%),
        radial-gradient(circle at 100% 0%, rgba(124, 58, 237, 0.065) 0%, transparent 40%),
        #F8FAFC;
}

/* Tighter, cleaner page container padding */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1280px;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--cl-border);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    font-size: 0.9rem;
}

.cl-brand-box {
    background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 52%, #7C3AED 100%);
    color: #FFFFFF;
    padding: 1.1rem 1.15rem;
    border-radius: 16px;
    margin-bottom: 1.1rem;
    box-shadow: 0 10px 24px -10px rgba(37, 99, 235, 0.45);
}

.cl-brand-title {
    font-size: 1.25rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}

.cl-brand-sub {
    font-size: 0.78rem;
    color: rgba(255, 255, 255, 0.88);
    margin-top: 0.25rem;
    margin-bottom: 0;
    line-height: 1.35;
}

.cl-status-card {
    background: #F8FAFC;
    border: 1px solid var(--cl-border);
    border-radius: 12px;
    padding: 0.75rem 0.9rem;
    margin-top: 0.6rem;
    font-size: 0.82rem;
}

.cl-status-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 0.3rem 0;
    color: var(--cl-muted);
}

.cl-dot-on {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    margin-right: 6px;
}

.cl-dot-off {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #CBD5E1;
    margin-right: 6px;
}

/* Landing Hero */
.cl-hero {
    background: linear-gradient(125deg, #0F172A 0%, #1E3A8A 46%, #5B21B6 100%);
    color: #FFFFFF;
    border-radius: 22px;
    padding: 2.8rem 2.6rem;
    margin-bottom: 1.6rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 20px 40px -20px rgba(30, 58, 138, 0.45);
}

.cl-hero-pill {
    display: inline-block;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: #E0E7FF;
    padding: 0.3rem 0.8rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    margin-bottom: 1rem;
}

.cl-hero h1 {
    font-size: 2.55rem;
    font-weight: 800;
    line-height: 1.14;
    letter-spacing: -0.03em;
    margin: 0 0 0.85rem 0;
    color: #FFFFFF;
}

.cl-hero p {
    font-size: 1.05rem;
    line-height: 1.62;
    color: rgba(226, 232, 240, 0.94);
    max-width: 680px;
    margin: 0;
}

.cl-hero-stats {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.9rem;
    margin-top: 1.8rem;
    max-width: 640px;
}

.cl-hero-stat {
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 14px;
    padding: 0.8rem 1rem;
}

.cl-hero-stat-num {
    font-size: 1.35rem;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.2;
}

.cl-hero-stat-lbl {
    font-size: 0.76rem;
    color: #CBD5E1;
    margin-top: 0.15rem;
}

/* Page header banner */
.cl-page-header {
    background: #FFFFFF;
    border: 1px solid var(--cl-border);
    border-left: 5px solid var(--cl-blue);
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.3rem;
    box-shadow: 0 4px 14px -8px rgba(15, 23, 42, 0.08);
}

.cl-page-header h2 {
    margin: 0;
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--cl-text);
}

.cl-page-header p {
    margin: 0.3rem 0 0 0;
    color: var(--cl-muted);
    font-size: 0.93rem;
}

/* Cards */
.cl-card {
    background: var(--cl-card);
    border: 1px solid var(--cl-border);
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    box-shadow: 0 6px 20px -12px rgba(15, 23, 42, 0.1);
    height: 100%;
    margin-bottom: 0.9rem;
}

.cl-feature-icon {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.2rem;
    margin-bottom: 0.75rem;
    background: linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 100%);
    border: 1px solid #DBEAFE;
}

.cl-card h3, .cl-card h4 {
    margin: 0 0 0.4rem 0;
    color: var(--cl-text);
    font-weight: 700;
    letter-spacing: -0.01em;
}

.cl-card p {
    margin: 0;
    color: var(--cl-muted);
    font-size: 0.9rem;
    line-height: 1.55;
}

/* Step cards */
.cl-step-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border-radius: 999px;
    background: linear-gradient(135deg, var(--cl-blue) 0%, var(--cl-purple) 100%);
    color: #FFFFFF;
    font-size: 0.85rem;
    font-weight: 800;
    margin-bottom: 0.65rem;
}

/* Sample profile card uniform height */
.cl-sample-card {
    background: var(--cl-card);
    border: 1px solid var(--cl-border);
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    box-shadow: 0 6px 20px -12px rgba(15, 23, 42, 0.1);
    min-height: 136px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    margin-bottom: 0.7rem;
}

.cl-sample-card h4 {
    margin: 0 0 0.45rem 0;
    color: var(--cl-text);
    font-weight: 700;
}

.cl-sample-card p {
    margin: 0;
    color: var(--cl-muted);
    font-size: 0.88rem;
    line-height: 1.45;
}

/* Contact strip uniform cards */
.cl-contact-card {
    background: var(--cl-card);
    border: 1px solid var(--cl-border);
    border-radius: 14px;
    padding: 0.72rem 0.85rem;
    box-shadow: 0 4px 12px -10px rgba(15, 23, 42, 0.1);
    min-height: 82px;
    margin-bottom: 0.8rem;
}

.cl-contact-value {
    font-size: 0.78rem;
    font-weight: 600;
    line-height: 1.35;
    color: var(--cl-text);
    overflow-wrap: anywhere;
}

/* KPI Metric Cards */
.cl-kpi {
    background: #FFFFFF;
    border: 1px solid var(--cl-border);
    border-radius: 16px;
    padding: 1.05rem 1.1rem;
    box-shadow: 0 6px 18px -12px rgba(15, 23, 42, 0.12);
    border-top: 4px solid var(--cl-blue);
    margin-bottom: 0.6rem;
    min-height: 122px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.cl-kpi-purple { border-top-color: var(--cl-purple); }
.cl-kpi-green { border-top-color: var(--cl-success); }
.cl-kpi-red { border-top-color: var(--cl-danger); }
.cl-kpi-indigo { border-top-color: var(--cl-indigo); }

.cl-kpi-label {
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--cl-subtle);
    margin-bottom: 0.3rem;
    white-space: nowrap;
}

.cl-kpi-value {
    font-size: clamp(1.3rem, 1.75vw, 1.75rem);
    font-weight: 800;
    line-height: 1.18;
    letter-spacing: -0.025em;
    color: var(--cl-text);
    white-space: nowrap;
}

.cl-kpi-sub {
    font-size: 0.76rem;
    color: var(--cl-muted);
    margin-top: 0.28rem;
    line-height: 1.3;
}

/* Skill Badges */
.cl-chip-wrap {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.45rem;
}

.cl-chip {
    display: inline-flex;
    align-items: center;
    padding: 0.28rem 0.72rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    line-height: 1.3;
}

.cl-chip-blue {
    background: #EFF6FF;
    color: #1D4ED8;
    border: 1px solid #BFDBFE;
}

.cl-chip-purple {
    background: #F5F3FF;
    color: #6D28D9;
    border: 1px solid #DDD6FE;
}

.cl-chip-green {
    background: #ECFDF5;
    color: #047857;
    border: 1px solid #A7F3D0;
}

.cl-chip-red {
    background: #FEF2F2;
    color: #B91C1C;
    border: 1px solid #FECACA;
}

.cl-chip-slate {
    background: #F1F5F9;
    color: #334155;
    border: 1px solid #CBD5E1;
}

/* Recommendation Cards */
.cl-rec-card {
    background: #FFFFFF;
    border: 1px solid var(--cl-border);
    border-left: 4px solid var(--cl-blue);
    border-radius: 12px;
    padding: 0.95rem 1.1rem;
    margin-bottom: 0.7rem;
}

.cl-rec-high { border-left-color: #DC2626; }
.cl-rec-medium { border-left-color: #7C3AED; }
.cl-rec-low { border-left-color: #059669; }

.cl-priority-tag {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 0.16rem 0.55rem;
    border-radius: 999px;
    margin-bottom: 0.35rem;
}

.cl-tag-high { background: #FEE2E2; color: #B91C1C; }
.cl-tag-medium { background: #EDE9FE; color: #6D28D9; }
.cl-tag-low { background: #D1FAE5; color: #047857; }

/* Audit Checklist Items */
.cl-audit-row {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    padding: 0.55rem 0.7rem;
    border-radius: 10px;
    margin-bottom: 0.45rem;
    background: #F8FAFC;
    border: 1px solid var(--cl-border);
}

.cl-audit-pass { color: #059669; font-weight: 800; }
.cl-audit-fail { color: #DC2626; font-weight: 800; }

/* Interview question card */
.cl-q-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-bottom: 0.45rem;
}

/* Primary button polish */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563EB 0%, #6D28D9 100%);
    border: none;
    color: #FFFFFF;
    font-weight: 600;
    border-radius: 10px;
    padding: 0.5rem 1.15rem;
    box-shadow: 0 6px 16px -6px rgba(37, 99, 235, 0.5);
    transition: transform 0.12s ease, box-shadow 0.12s ease;
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 20px -6px rgba(109, 40, 217, 0.55);
}

.stButton > button[kind="secondary"] {
    border-radius: 10px;
    border: 1px solid #CBD5E1;
    font-weight: 600;
}

/* Footer */
.cl-footer {
    text-align: center;
    color: var(--cl-subtle);
    font-size: 0.8rem;
    margin-top: 2.5rem;
    padding-top: 1.1rem;
    border-top: 1px solid var(--cl-border);
}

/* Responsive tweaks for smaller screens */
@media (max-width: 768px) {
    .cl-hero { padding: 1.8rem 1.35rem; }
    .cl-hero h1 { font-size: 1.85rem; }
    .cl-hero-stats { grid-template-columns: 1fr; }
}
</style>
"""
