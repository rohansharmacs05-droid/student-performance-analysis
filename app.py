import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

import db_manager as db
import pdf_generator as pdf_gen

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student Portal | Performance Prediction & Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize persistent SQLite database
db.init_db()

# ==========================================
# LOAD MACHINE LEARNING MODEL
# ==========================================

try:
    saved_model = joblib.load("model/student_model.pkl")
    model = saved_model["model"]
    features = saved_model["features"]
    model_name = saved_model["model_name"]
except Exception as e:
    model = None
    features = []
    model_name = "Not Available"
    st.error(f"Model loading error: {e}")

# ==========================================
# SESSION STATE & DATABASE SYNCHRONIZATION
# ==========================================

if "prediction_history" not in st.session_state:
    # Hydrate from SQLite database if existing records exist
    db_preds = db.get_all_predictions()
    if not db_preds.empty:
        st.session_state.prediction_history = [
            {
                "Attempt": idx + 1,
                "Predicted Grade": round(row["predicted_grade"], 2),
                "G1": row["g1"],
                "G2": row["g2"],
                "Study Hours": row["study_hours"],
                "Student": row.get("student_name", "Student"),
                "USN": row.get("usn", "N/A"),
                "Timestamp": row["timestamp"]
            }
            for idx, row in db_preds.iterrows()
        ]
    else:
        st.session_state.prediction_history = []

if "student_name" not in st.session_state:
    st.session_state.student_name = "Rohan Sharma"

if "usn" not in st.session_state:
    st.session_state.usn = "4VV24CI142"

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "quiz_result" not in st.session_state:
    st.session_state.quiz_result = None

if "last_prediction_data" not in st.session_state:
    st.session_state.last_prediction_data = None

def go_to_page(page_name):
    st.session_state.page = page_name

# Helper for personalized recommendations combining ML & Quiz
def generate_study_suggestions(predicted_grade, study_hours, absences, failures, weak_topics):
    tips = []
    if predicted_grade < 15.0:
        gap = 15.0 - predicted_grade
        recommended_study = min(25.0, max(8.0, study_hours + 2.5))
        tips.append(
            f"Increase weekly self-study commitment from {study_hours:.1f} hrs to at least {recommended_study:.1f} hrs/week to close the {gap:.1f}-mark gap towards the 15/20 distinction target."
        )
    else:
        tips.append(
            f"Maintain your strong study cadence ({study_hours:.1f} hrs/week). Focus on advanced problem solving to solidify your distinction standing."
        )

    if weak_topics:
        topics_str = ", ".join(weak_topics)
        tips.append(
            f"Prioritize conceptual revision in identified weak topics: {topics_str}. Dedicate 45 minutes daily to solving past examination problems for these areas."
        )
    else:
        tips.append(
            "Topic quiz responses show strong conceptual comprehension across foundational Mathematics and Science."
        )

    if absences > 4:
        tips.append(
            f"High absence count recorded ({absences} sessions). Regular class attendance directly correlates with continuous internal evaluation scores."
        )

    if failures > 0:
        tips.append(
            f"Remedial focus required: You have {failures} past class backlog(s). Schedule weekly office-hour review sessions with your subject faculty."
        )

    tips.append(
        "Adopt an active recall and spaced repetition schedule: review formulas 24 hours, 3 days, and 7 days after first study."
    )
    return tips

# ==========================================
# CUSTOM CSS & MODERN STYLING
# ==========================================

st.markdown("""
<style>
/* Import Clean Modern Font */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

/* Main App Background */
.stApp {
    background-color: #E8E8E8 !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    color: #333333;
}

/* Large White Rounded Rectangular Website Container */
[data-testid="stMainBlockContainer"] {
    max-width: 1220px !important;
    background: #FFFFFF !important;
    padding: 36px 52px 48px 52px !important;
    border-radius: 26px !important;
    margin-top: 20px !important;
    margin-bottom: 35px !important;
    box-shadow: 0px 14px 40px rgba(0, 0, 0, 0.08), 0px 2px 6px rgba(0, 0, 0, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.8) !important;
}

/* Modern Sidebar Styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E2D4A 0%, #152238 60%, #101B2E 100%) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    padding-top: 15px !important;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    display: none !important;
}

/* Sidebar Custom Brand */
.sidebar-brand-box {
    padding: 16px 14px 20px 14px;
    background: rgba(255, 255, 255, 0.06);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    text-align: center;
    margin-bottom: 20px;
}

.sidebar-brand-title {
    font-size: 20px;
    font-weight: 800;
    color: #FFFFFF !important;
    letter-spacing: 0.5px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
}

.sidebar-brand-sub {
    font-size: 11px;
    font-weight: 600;
    color: #F5A623 !important;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-top: 4px;
}

/* Sidebar Info Card */
.sidebar-info-card {
    background: rgba(71, 120, 189, 0.16);
    border: 1px solid rgba(71, 120, 189, 0.35);
    border-radius: 14px;
    padding: 14px;
    margin-top: 24px;
    font-size: 12px;
}

.sidebar-info-card h4 {
    color: #F5A623 !important;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 6px;
}

/* Sidebar Project Credit Card */
.sidebar-project-card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 14px;
    padding: 12px 14px;
    margin-top: 18px;
    font-size: 11.5px;
}

/* Sidebar Button Styling */
[data-testid="stSidebar"] .stButton > button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 11px 16px !important;
    transition: all 0.2s ease !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #4778BD !important;
    color: #FFFFFF !important;
    border: 1px solid #5B8FD8 !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
[data-testid="stSidebar"] .stButton > button[kind="primary"] span {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: rgba(255, 255, 255, 0.10) !important;
    color: #FFFFFF !important;
    border: 1.5px solid rgba(255, 255, 255, 0.22) !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.20) !important;
    color: #FFFFFF !important;
    border-color: #F5A623 !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
[data-testid="stSidebar"] .stButton > button[kind="secondary"] span {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover p,
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover span {
    color: #F5A623 !important;
}

/* Header Bar & Top Nav */
header[data-testid="stHeader"] {
    background: transparent !important;
}

.top-nav-logo {
    font-size: 22px;
    font-weight: 800;
    color: #4778BD;
    letter-spacing: 0.2px;
    display: flex;
    align-items: center;
    gap: 8px;
    white-space: nowrap;
}

.top-nav-logo span.highlight {
    color: #F5A623;
}

/* Navigation Buttons Styling */
.stButton > button[kind="tertiary"] {
    background: transparent !important;
    border: none !important;
    color: #555555 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    padding: 9px 14px !important;
    border-radius: 20px !important;
    transition: all 0.2s ease !important;
    box-shadow: none !important;
}

.stButton > button[kind="tertiary"]:hover {
    color: #4778BD !important;
    background: #F0F4FC !important;
}

.stButton > button[kind="primary"] {
    background: #4778BD !important;
    color: #FFFFFF !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    padding: 10px 22px !important;
    border-radius: 12px !important;
    border: none !important;
    box-shadow: 0 4px 14px rgba(71, 120, 189, 0.28) !important;
    transition: all 0.25s ease !important;
}

.stButton > button[kind="primary"]:hover {
    background: #3B69AB !important;
    box-shadow: 0 6px 18px rgba(71, 120, 189, 0.38) !important;
    transform: translateY(-1px) !important;
}

.stButton > button[kind="secondary"] {
    background: #FFFFFF !important;
    color: #4778BD !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    padding: 9px 18px !important;
    border-radius: 12px !important;
    border: 1.5px solid #D6E2F5 !important;
    transition: all 0.2s ease !important;
}

.stButton > button[kind="secondary"]:hover {
    background: #F0F4FC !important;
    border-color: #4778BD !important;
}

/* Feature Cards */
.feature-card {
    background: #FFFFFF;
    border: 1.5px solid #E8EEF8;
    border-radius: 18px;
    padding: 28px 22px;
    text-align: center;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.04);
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    min-height: 230px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    align-items: center;
}

.feature-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 28px rgba(71, 120, 189, 0.12);
    border-color: #4778BD;
}

.feature-card-icon {
    width: 62px;
    height: 62px;
    border-radius: 16px;
    background: #F0F5FD;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
    margin-bottom: 16px;
    border: 1px solid #DFEAFC;
}

.feature-card h3 {
    color: #4778BD;
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 10px;
}

.feature-card p {
    color: #555555;
    font-size: 13.5px;
    line-height: 1.6;
    margin: 0;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background: #F8FAFD !important;
    padding: 18px 20px !important;
    border-radius: 16px !important;
    border: 1.5px solid #E2EAF8 !important;
    box-shadow: 0 4px 12px rgba(71, 120, 189, 0.05) !important;
}

div[data-testid="stMetric"] label {
    color: #666666 !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: #4778BD !important;
    font-weight: 800 !important;
    font-size: 26px !important;
}

/* Section Headings */
.page-title {
    color: #4778BD;
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 12px;
}

.page-subtitle {
    color: #666666;
    font-size: 15px;
    margin-bottom: 24px;
    line-height: 1.6;
}

/* Custom Card Containers */
.ui-card {
    background: #FFFFFF;
    border: 1.5px solid #E8EEF8;
    border-radius: 18px;
    padding: 24px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.03);
    margin-bottom: 20px;
}

.ui-card-header {
    font-size: 17px;
    font-weight: 700;
    color: #4778BD;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
    border-bottom: 1.5px solid #F0F4FC;
    padding-bottom: 10px;
}

/* Quiz Question Card */
.quiz-q-box {
    background: #FAFCFF;
    border: 1.5px solid #E4ECF9;
    border-radius: 16px;
    padding: 20px 22px;
    margin-bottom: 18px;
}

.quiz-badge {
    display: inline-block;
    background: #4778BD;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    padding: 4px 10px;
    border-radius: 20px;
    margin-bottom: 8px;
}

.quiz-badge-science {
    background: #F5A623;
}

/* Suggestions Container */
.suggestion-box {
    background: #F8FAFD;
    border-left: 4.5px solid #4778BD;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 12px;
    font-size: 14px;
    color: #2D3748;
}

/* Footer CTA */
.footer-cta {
    background: linear-gradient(135deg, #4778BD 0%, #355E9E 100%);
    padding: 32px 28px;
    border-radius: 20px;
    text-align: center;
    color: #FFFFFF;
    box-shadow: 0 10px 25px rgba(71, 120, 189, 0.25);
    margin-top: 30px;
}

.footer-cta h2 {
    color: #FFFFFF !important;
    font-size: 26px;
    font-weight: 800;
    margin-bottom: 8px;
}

.footer-cta p {
    color: #E6EEFA !important;
    font-size: 15px;
    max-width: 650px;
    margin: 0 auto;
    line-height: 1.6;
}

/* Responsive Overrides */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding: 22px 18px !important;
        margin-top: 10px !important;
        border-radius: 18px !important;
    }
    .page-title {
        font-size: 24px !important;
    }
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand-box">
        <div class="sidebar-brand-title">
            <span>🎓</span> STUDENT PORTAL
        </div>
        <div class="sidebar-brand-sub">Academic Intelligence</div>
    </div>
    """, unsafe_allow_html=True)

    nav_items = [
        ("Home", "🏠", "Home"),
        ("Performance Prediction", "📈", "Performance Prediction"),
        ("Topic Quiz", "📚", "Topic Quiz"),
        ("Performance Dashboard", "📊", "Performance Dashboard")
    ]

    for label, icon, target_page in nav_items:
        is_active = (st.session_state.page == target_page)
        btn_type = "primary" if is_active else "secondary"
        if st.button(f"{icon}  {label}", key=f"sb_nav_{target_page}", type=btn_type, use_container_width=True):
            go_to_page(target_page)
            st.rerun()

    st.markdown(f"""
    <div class="sidebar-info-card">
        <h4>⚡ System Status</h4>
        <p style="margin:0 0 5px 0; font-size:12px;"><strong>ML Engine:</strong> {model_name}</p>
        <p style="margin:0 0 5px 0; font-size:12px;"><strong>Target Benchmark:</strong> 15.0 / 20</p>
        <p style="margin:0 0 5px 0; font-size:12px;"><strong>Database:</strong> SQLite Persistent</p>
        <p style="margin:0; font-size:12px;"><strong>Logged Predictions:</strong> {len(st.session_state.prediction_history)} records</p>
    </div>

    <div class="sidebar-project-card">
        <div style="font-weight:700; color:#F5A623; margin-bottom:4px;">🏛️ VVCE Mini-Project</div>
        <div style="font-size:11px; color:#E2E8F0; line-height:1.4;">
            <strong>College:</strong> Vidyavardhaka College of Engineering<br/>
            <strong>Guide:</strong> Prof. Rashmi K<br/>
            <strong>Team:</strong> PrithviSingh, PruthviRaj, Rohan Sharma<br/>
            <strong>SDG 4:</strong> Quality Education
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# MINIMAL MODERN TOP NAVIGATION HEADER
# ==========================================

header_col1, header_col2 = st.columns([1.6, 3.4])

with header_col1:
    st.markdown("""
    <div class="top-nav-logo">
        <span style="font-size: 28px;">🎓</span>
        <span>STUDENT <span class="highlight">PORTAL</span></span>
    </div>
    """, unsafe_allow_html=True)

with header_col2:
    t1, t2, t3, t4 = st.columns([1, 1.8, 1.2, 1.8])

    with t1:
        if st.button("Home", key="top_home", type="primary" if st.session_state.page == "Home" else "tertiary", use_container_width=True):
            go_to_page("Home")
            st.rerun()

    with t2:
        if st.button("Performance Prediction", key="top_prediction", type="primary" if st.session_state.page == "Performance Prediction" else "tertiary", use_container_width=True):
            go_to_page("Performance Prediction")
            st.rerun()

    with t3:
        if st.button("Topic Quiz", key="top_quiz", type="primary" if st.session_state.page == "Topic Quiz" else "tertiary", use_container_width=True):
            go_to_page("Topic Quiz")
            st.rerun()

    with t4:
        if st.button("Performance Dashboard", key="top_dashboard", type="primary" if st.session_state.page == "Performance Dashboard" else "tertiary", use_container_width=True):
            go_to_page("Performance Dashboard")
            st.rerun()

st.divider()

page = st.session_state.page


# ==========================================
# 1. HOMEPAGE DESIGN
# ==========================================

if page == "Home":

    # HERO SECTION
    hero_left, hero_right = st.columns([1.18, 1.0], gap="large")

    with hero_left:
        st.markdown("""
        <div style="padding-top: 20px; padding-bottom: 15px;">
            <div style="display:inline-block; background:#EDF3FD; border:1px solid #D5E2F7; color:#4778BD; font-size:12px; font-weight:700; padding:5px 14px; border-radius:20px; letter-spacing:0.8px; margin-bottom:14px;">
                🚀 AI-POWERED STUDENT INTELLIGENCE &bull; SDG 4 QUALITY EDUCATION
            </div>
            <h1 style="font-size: 48px; font-weight: 800; line-height: 1.18; color: #4778BD; margin: 0 0 16px 0;">
                We Make Learning<br>
                <span style="color: #F5A623;">Smarter & Better</span>
            </h1>
            <p style="color: #4A4A4A; font-size: 15.5px; line-height: 1.85; max-width: 530px; margin-bottom: 24px;">
                Discover your academic potential with our Student Performance Prediction system.
                Explore your learning progress, estimate your grades using Machine Learning, and identify
                topics where you can improve.
            </p>
        </div>
        """, unsafe_allow_html=True)

        btn_c1, btn_c2 = st.columns([1.1, 1.1])
        with btn_c1:
            if st.button("Get Started →", key="hero_start", type="primary", use_container_width=True):
                go_to_page("Performance Prediction")
                st.rerun()
        with btn_c2:
            if st.button("Take Topic Quiz 📚", key="hero_quiz", type="secondary", use_container_width=True):
                go_to_page("Topic Quiz")
                st.rerun()

        st.markdown("""
        <div style="display:flex; gap:18px; margin-top:24px; padding-top:16px; border-top:1px solid #F0F4FC; font-size:13px; color:#666666;">
            <div>✨ <strong>Accurate ML</strong> Estimation</div>
            <div>📊 <strong>Interactive</strong> Progress Charts</div>
            <div>📄 <strong>Downloadable</strong> PDF Reports</div>
        </div>
        """, unsafe_allow_html=True)

    with hero_right:
        st.image("assets/hero_illustration.svg", use_container_width=True)

    # THREE FEATURE CARDS SECTION
    st.write("")
    st.markdown("""
    <div style="text-align: center; margin-top: 25px; margin-bottom: 24px;">
        <h2 style="color: #4778BD; font-size: 28px; font-weight: 800; margin-bottom: 6px;">
            Platform Capabilities
        </h2>
        <p style="color: #666666; font-size: 15px; margin: 0;">
            Explore our machine learning prediction, diagnostic quizzes, and academic analysis tools
        </p>
    </div>
    """, unsafe_allow_html=True)

    feat_col1, feat_col2, feat_col3 = st.columns(3)

    with feat_col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-card-icon">📈</div>
            <h3>Grade Prediction</h3>
            <p>Enter academic details and estimate final examination grades using Machine Learning.</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("Predict Grade →", key="btn_f_pred", type="secondary", use_container_width=True):
            go_to_page("Performance Prediction")
            st.rerun()

    with feat_col2:
        st.markdown("""
        <div class="feature-card" style="border-top: 3.5px solid #F5A623;">
            <div class="feature-card-icon" style="background:#FFF8EB; border-color:#FDE5B9;">📚</div>
            <h3 style="color:#D98A10;">Topic Quiz</h3>
            <p>Test knowledge in Mathematics and Science and identify topics that need more practice.</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("Start Quiz →", key="btn_f_quiz", type="secondary", use_container_width=True):
            go_to_page("Topic Quiz")
            st.rerun()

    with feat_col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-card-icon">📊</div>
            <h3>Performance Dashboard</h3>
            <p>View prediction history and compare previous grades with predicted grades.</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("View Dashboard →", key="btn_f_dash", type="secondary", use_container_width=True):
            go_to_page("Performance Dashboard")
            st.rerun()

    # BOTTOM WELCOME & GET STARTED SECTION
    st.write("")
    st.markdown("""
    <div class="footer-cta">
        <h2>Welcome to Student Portal!</h2>
        <p>
            Your intelligent gateway to academic excellence. Estimate your upcoming scores, identify key topics
            for improvement, track your growth over time with high-precision machine learning, and download official PDF evaluations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    c_bot1, c_bot2, c_bot3 = st.columns([1, 1.2, 1])
    with c_bot2:
        if st.button("🚀 Get Started with Prediction", key="btn_cta_start", type="primary", use_container_width=True):
            go_to_page("Performance Prediction")
            st.rerun()

    st.write("")
    st.markdown("""
    <div style="text-align: center; color: #888888; font-size: 13px; padding-top: 15px; border-top: 1px solid #EEEEEE;">
        Vidyavardhaka College of Engineering &bull; Department of Information Science & Engineering &bull; Guide: Prof. Rashmi K<br/>
        Team Members: PrithviSingh L Rathod (4VV24CI129) &bull; PruthviRaj G (4VV24CI131) &bull; Rohan Sharma C S (4VV24CI142)
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 2. PERFORMANCE PREDICTION PAGE
# ==========================================

elif page == "Performance Prediction":

    st.markdown("""
    <div class="page-title">
        <span>📈</span> Performance Prediction
    </div>
    <div class="page-subtitle">
        Enter your student details and academic information to predict your final examination grade using Machine Learning.
    </div>
    """, unsafe_allow_html=True)

    if model is None:
        st.error("Prediction is unavailable because the machine learning model could not be loaded from 'model/student_model.pkl'.")
    else:
        # Student Identification Row
        st.markdown("""
        <div style="background:#F8FAFD; border:1.5px solid #E2EAF8; border-radius:14px; padding:16px 20px; margin-bottom:18px;">
            <strong style="color:#4778BD; font-size:14px;">👤 Student Details (for Academic Records & PDF Report)</strong>
        </div>
        """, unsafe_allow_html=True)

        s_col1, s_col2 = st.columns(2)
        with s_col1:
            student_name_input = st.text_input("Student Name", value=st.session_state.student_name, placeholder="e.g. Rohan Sharma")
            st.session_state.student_name = student_name_input
        with s_col2:
            usn_input = st.text_input("USN / Roll Number", value=st.session_state.usn, placeholder="e.g. 4VV24CI142")
            st.session_state.usn = usn_input

        st.write("")

        pred_col1, pred_col2 = st.columns([1, 1], gap="large")

        with pred_col1:
            st.markdown("""
            <div class="ui-card">
                <div class="ui-card-header">
                    <span>📝</span> Academic Examination Marks
                </div>
            </div>
            """, unsafe_allow_html=True)

            g1 = st.number_input(
                "First Period Grade (G1)",
                min_value=0,
                max_value=20,
                value=10,
                help="Marks obtained in the first evaluation period (scale 0 - 20)"
            )

            g2 = st.number_input(
                "Second Period Grade (G2)",
                min_value=0,
                max_value=20,
                value=10,
                help="Marks obtained in the second evaluation period (scale 0 - 20)"
            )

            failures = st.number_input(
                "Past Class Failures",
                min_value=0,
                max_value=4,
                value=0,
                help="Number of past academic class failures (0 to 4)"
            )

        with pred_col2:
            st.markdown("""
            <div class="ui-card">
                <div class="ui-card-header">
                    <span>⏱️</span> Study Habits & Attendance
                </div>
            </div>
            """, unsafe_allow_html=True)

            study_hours = st.number_input(
                "Study Hours Per Week",
                min_value=0.0,
                max_value=60.0,
                value=5.0,
                step=0.5,
                help="Total dedicated individual study hours per week"
            )

            absences = st.number_input(
                "Number of Absences",
                min_value=0,
                max_value=100,
                value=0,
                help="Total school absence sessions logged"
            )

            # Study time category conversion
            if study_hours < 2:
                studytime = 1
                cat_desc = "Category 1 (< 2 hrs/week)"
            elif study_hours <= 5:
                studytime = 2
                cat_desc = "Category 2 (2 - 5 hrs/week)"
            elif study_hours <= 10:
                studytime = 3
                cat_desc = "Category 3 (5 - 10 hrs/week)"
            else:
                studytime = 4
                cat_desc = "Category 4 (> 10 hrs/week)"

            st.markdown(f"""
            <div style="background:#F0F5FD; padding:10px 14px; border-radius:12px; border:1px solid #D5E2F7; margin-top:14px; font-size:13px; color:#4778BD;">
                <strong>Estimated Study Scale:</strong> {cat_desc}
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        st.divider()

        # Prominent Predict Performance button
        btn_center_col1, btn_center_col2, btn_center_col3 = st.columns([1, 1.5, 1])
        with btn_center_col2:
            predict_clicked = st.button(
                "🔮 Predict Performance",
                key="btn_predict_perf",
                type="primary",
                use_container_width=True
            )

        if predict_clicked:
            input_values = {
                "G1": g1,
                "G2": g2,
                "studytime": studytime,
                "absences": absences,
                "failures": failures
            }

            try:
                input_data = pd.DataFrame(
                    [[input_values[col] for col in features]],
                    columns=features
                )

                prediction = float(model.predict(input_data)[0])

                # Persistent Database Storage (Feature 5)
                db.save_prediction(
                    student_name=student_name_input,
                    usn=usn_input,
                    g1=g1,
                    g2=g2,
                    study_hours=study_hours,
                    studytime=studytime,
                    absences=absences,
                    failures=failures,
                    predicted_grade=round(prediction, 2),
                    model_name=model_name
                )

                # Save in session state as well
                st.session_state.prediction_history.append({
                    "Attempt": len(st.session_state.prediction_history) + 1,
                    "Predicted Grade": round(prediction, 2),
                    "G1": g1,
                    "G2": g2,
                    "Study Hours": study_hours,
                    "Student": student_name_input,
                    "USN": usn_input,
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })

                # Cache data for PDF export
                st.session_state.last_prediction_data = {
                    "student_name": student_name_input,
                    "usn": usn_input,
                    "g1": g1,
                    "g2": g2,
                    "study_hours": study_hours,
                    "absences": absences,
                    "failures": failures,
                    "predicted_grade": prediction,
                    "model_name": model_name
                }

                st.success("✅ Prediction calculated and saved to persistent database successfully!")

            except Exception as e:
                st.error(f"Prediction calculation error: {e}")

        # Render result if prediction was performed or available
        if st.session_state.last_prediction_data is not None:
            pdata = st.session_state.last_prediction_data
            prediction = pdata["predicted_grade"]
            pct = max(0.0, min(100.0, (prediction / 20.0) * 100))

            if prediction >= 15:
                badge_color = "#10B981"
                badge_text = "🌟 Distinction Standing (≥ 15/20)"
                feedback_msg = "Excellent performance! Keep maintaining your outstanding learning habits."
                card_border = "#A7F3D0"
                bg_grad = "linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%)"
            elif prediction >= 10:
                badge_color = "#4778BD"
                badge_text = "👍 Good Academic Progress (10 - 14.9/20)"
                feedback_msg = "Good progress! Continue practising to improve your examination marks."
                card_border = "#BFDBFE"
                bg_grad = "linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%)"
            else:
                badge_color = "#F5A623"
                badge_text = "⚠️ Targeted Practice Needed (< 10/20)"
                feedback_msg = "More practice may help. Review your lessons and focus on difficult topics."
                card_border = "#FDE68A"
                bg_grad = "linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%)"

            st.write("")
            res_c1, res_c2, res_c3 = st.columns([1, 1.4, 1])

            with res_c2:
                st.markdown(f"""
                <div style="background:{bg_grad}; border:2px solid {card_border}; border-radius:22px; padding:28px 24px; text-align:center; box-shadow:0 10px 25px rgba(0,0,0,0.06);">
                    <div style="display:inline-block; background:{badge_color}; color:#FFFFFF; font-weight:700; font-size:12px; padding:5px 16px; border-radius:30px; letter-spacing:0.5px; margin-bottom:12px;">
                        {badge_text}
                    </div>
                    <div style="font-size:14px; font-weight:600; color:#4B5563; text-transform:uppercase; letter-spacing:1px;">
                        Estimated Final Examination Score
                    </div>
                    <div style="font-size:46px; font-weight:800; color:#1F2937; margin:8px 0;">
                        {prediction:.2f} <span style="font-size:22px; color:#6B7280; font-weight:500;">/ 20</span>
                    </div>
                    <div style="max-width:320px; margin:0 auto 16px auto;">
                        <div style="display:flex; justify-content:space-between; font-size:11.5px; font-weight:700; color:#6B7280; margin-bottom:5px;">
                            <span>0</span>
                            <span>Target: 15</span>
                            <span>20</span>
                        </div>
                        <div style="background:#E5E7EB; border-radius:10px; height:12px; overflow:hidden; position:relative;">
                            <div style="width:{pct}%; background:{badge_color}; height:100%; border-radius:10px; transition:width 1s ease;"></div>
                        </div>
                    </div>
                    <p style="font-size:14.5px; font-weight:600; color:#374151; margin:0 0 10px 0;">
                        {feedback_msg}
                    </p>
                    <div style="font-size:12px; color:#6B7280;">
                        Student: <strong>{pdata['student_name']}</strong> ({pdata['usn']}) &bull; Model: <strong>{pdata['model_name']}</strong>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # FEATURE 3: Personalized Study Suggestions
            st.write("")
            st.markdown("""
            <div style="margin-top:20px; margin-bottom:12px;">
                <h3 style="color:#4778BD; font-weight:800; font-size:22px; margin:0;">
                    💡 Personalized Study Plan & Actionable Suggestions
                </h3>
                <p style="color:#666666; font-size:13.5px; margin:2px 0 14px 0;">
                    Data-driven academic recommendations based on your predicted grade and study patterns.
                </p>
            </div>
            """, unsafe_allow_html=True)

            weak_topics_list = st.session_state.quiz_result["weak_topics"] if st.session_state.quiz_result else []
            suggestions = generate_study_suggestions(
                predicted_grade=prediction,
                study_hours=pdata["study_hours"],
                absences=pdata["absences"],
                failures=pdata["failures"],
                weak_topics=weak_topics_list
            )

            for idx, tip in enumerate(suggestions, 1):
                st.markdown(f"""
                <div class="suggestion-box">
                    <strong>Suggestion {idx}:</strong> {tip}
                </div>
                """, unsafe_allow_html=True)

            # FEATURE 6: Downloadable Student Report (PDF)
            st.write("")
            pdf_bytes = pdf_gen.generate_student_pdf_report(
                student_name=pdata["student_name"],
                usn=pdata["usn"],
                g1=pdata["g1"],
                g2=pdata["g2"],
                study_hours=pdata["study_hours"],
                absences=pdata["absences"],
                failures=pdata["failures"],
                predicted_grade=prediction,
                model_name=pdata["model_name"],
                topic_studied=st.session_state.quiz_result.get("topic_studied", "General Curriculum") if st.session_state.quiz_result else "General Academic",
                time_spent_hours=st.session_state.quiz_result.get("time_spent", 3.0) if st.session_state.quiz_result else 3.0,
                quiz_score=st.session_state.quiz_result.get("score", 0) if st.session_state.quiz_result else 0,
                total_quiz_questions=10,
                weak_topics=weak_topics_list,
                personalized_suggestions=suggestions
            )

            dl_c1, dl_c2, dl_c3 = st.columns([1, 1.4, 1])
            with dl_c2:
                safe_usn = pdata['usn'].replace(" ", "_") if pdata['usn'] else "Student"
                st.download_button(
                    label="📄 Download Official Student PDF Report",
                    data=pdf_bytes,
                    file_name=f"Student_Performance_Report_{safe_usn}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary"
                )

            st.write("")
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                if st.button("📊 View Performance Dashboard", key="res_goto_dash", type="secondary", use_container_width=True):
                    go_to_page("Performance Dashboard")
                    st.rerun()
            with col_act2:
                if st.button("📚 Test Knowledge in Topic Quiz", key="res_goto_quiz", type="secondary", use_container_width=True):
                    go_to_page("Topic Quiz")
                    st.rerun()


# ==========================================
# 3. TOPIC QUIZ PAGE
# ==========================================

elif page == "Topic Quiz":

    st.markdown("""
    <div class="page-title">
        <span>📚</span> Topic-Based Understanding Quiz
    </div>
    <div class="page-subtitle">
        Enter the topic you studied and the time invested to check whether your study hours have translated into genuine conceptual understanding.
    </div>
    """, unsafe_allow_html=True)

    # FEATURE 2: Topic Studied & Time Spent Input
    st.markdown("""
    <div class="ui-card">
        <div class="ui-card-header">
            <span>🎯</span> Study Session Context & Formative Assessment Details
        </div>
    </div>
    """, unsafe_allow_html=True)

    qc1, qc2, qc3 = st.columns([1.5, 1.2, 1.2])

    with qc1:
        topic_studied_input = st.selectbox(
            "Select Topic Studied",
            [
                "Basic Mathematics & Algebra",
                "Trigonometry & Geometry",
                "Applied Statistics & Probability",
                "Physics (Force & Mechanics)",
                "Chemistry & Biology Fundamentals",
                "Environmental Science & Climate",
                "Comprehensive Core Curriculum"
            ],
            index=6,
            help="Specify the primary subject area studied during this preparation cycle"
        )

    with qc2:
        time_spent_input = st.number_input(
            "Time Spent on Topic (Hours)",
            min_value=0.5,
            max_value=50.0,
            value=3.5,
            step=0.5,
            help="Total study hours dedicated to this topic"
        )

    with qc3:
        st.markdown(f"""
        <div style="background:#F0F5FD; padding:12px; border-radius:12px; border:1px solid #D5E2F7; margin-top:14px; font-size:12.5px; color:#4778BD;">
            <strong>Verification Target:</strong> Short 10-Question Formative Concept Check
        </div>
        """, unsafe_allow_html=True)

    questions = [
        {
            "subject": "Mathematics",
            "topic": "Basic Mathematics",
            "question": "What is 15 + 25?",
            "options": ["30", "35", "40", "45"],
            "answer": "40"
        },
        {
            "subject": "Mathematics",
            "topic": "Algebra",
            "question": "If x + 5 = 12, what is x?",
            "options": ["5", "6", "7", "8"],
            "answer": "7"
        },
        {
            "subject": "Mathematics",
            "topic": "Geometry",
            "question": "How many sides does a hexagon have?",
            "options": ["5", "6", "7", "8"],
            "answer": "6"
        },
        {
            "subject": "Mathematics",
            "topic": "Trigonometry",
            "question": "What is the value of sin 90°?",
            "options": ["0", "0.5", "1", "-1"],
            "answer": "1"
        },
        {
            "subject": "Mathematics",
            "topic": "Statistics",
            "question": "What is the mean of 2, 4 and 6?",
            "options": ["3", "4", "5", "6"],
            "answer": "4"
        },
        {
            "subject": "Science",
            "topic": "Physics",
            "question": "What is the SI unit of force?",
            "options": ["Joule", "Newton", "Watt", "Pascal"],
            "answer": "Newton"
        },
        {
            "subject": "Science",
            "topic": "Chemistry",
            "question": "What is the chemical formula of water?",
            "options": ["CO2", "O2", "H2O", "NaCl"],
            "answer": "H2O"
        },
        {
            "subject": "Science",
            "topic": "Biology",
            "question": "Which part of a plant prepares food?",
            "options": ["Root", "Stem", "Leaf", "Flower"],
            "answer": "Leaf"
        },
        {
            "subject": "Science",
            "topic": "Human Body",
            "question": "Which organ pumps blood throughout the body?",
            "options": ["Lungs", "Heart", "Brain", "Kidney"],
            "answer": "Heart"
        },
        {
            "subject": "Science",
            "topic": "Environment",
            "question": "Which gas is mainly responsible for global warming?",
            "options": ["Oxygen", "Carbon dioxide", "Helium", "Hydrogen"],
            "answer": "Carbon dioxide"
        }
    ]

    # QUIZ FORM
    with st.form("student_quiz_form"):

        answers = []

        for i, q in enumerate(questions):
            if i == 0:
                st.markdown("""
                <div style="display:flex; align-items:center; gap:10px; margin-top:10px; margin-bottom:14px;">
                    <span style="background:#4778BD; color:white; padding:6px 12px; border-radius:10px; font-weight:800; font-size:16px;">📝 Mathematics</span>
                    <span style="color:#666; font-size:13.5px;">Answer questions 1 to 5 to evaluate your quantitative foundation.</span>
                </div>
                """, unsafe_allow_html=True)

            if i == 5:
                st.write("")
                st.divider()
                st.markdown("""
                <div style="display:flex; align-items:center; gap:10px; margin-top:10px; margin-bottom:14px;">
                    <span style="background:#F5A623; color:white; padding:6px 12px; border-radius:10px; font-weight:800; font-size:16px;">🔬 Science</span>
                    <span style="color:#666; font-size:13.5px;">Answer questions 6 to 10 across physics, chemistry, biology and environment.</span>
                </div>
                """, unsafe_allow_html=True)

            badge_cls = "quiz-badge" if q["subject"] == "Mathematics" else "quiz-badge quiz-badge-science"

            st.markdown(f"""
            <div class="quiz-q-box">
                <span class="{badge_cls}">Question {i + 1} &bull; {q['topic']}</span>
                <div style="font-size:16px; font-weight:700; color:#2D3748; margin-top:4px; margin-bottom:8px;">
                    {q['question']}
                </div>
            </div>
            """, unsafe_allow_html=True)

            user_choice = st.radio(
                f"Choose answer for Question {i + 1}:",
                q["options"],
                index=None,
                key=f"quiz_opt_{i}",
                label_visibility="collapsed"
            )
            answers.append(user_choice)

        st.write("")
        submit_btn = st.form_submit_button(
            "📝 Submit Quiz & Verify Understanding",
            type="primary",
            use_container_width=True
        )

    if submit_btn:
        score = 0
        weak_topics = []

        for i, q in enumerate(questions):
            if answers[i] == q["answer"]:
                score += 1
            else:
                weak_topics.append(q["topic"])

        pct = (score / len(questions)) * 100
        lvl = "High Understanding" if score >= 8 else ("Moderate Understanding" if score >= 5 else "Needs Revision")

        # Save to SQLite Database (Feature 5)
        db.save_quiz_result(
            student_name=st.session_state.student_name,
            usn=st.session_state.usn,
            topic_studied=topic_studied_input,
            time_spent_hours=time_spent_input,
            score=score,
            total_questions=len(questions),
            percentage=pct,
            weak_topics_list=weak_topics,
            understanding_level=lvl
        )

        st.session_state.quiz_result = {
            "score": score,
            "total": len(questions),
            "answers": answers,
            "weak_topics": weak_topics,
            "topic_studied": topic_studied_input,
            "time_spent": time_spent_input,
            "understanding_level": lvl
        }
        st.success("✅ Quiz successfully submitted and recorded in performance database!")

    # DISPLAY QUIZ RESULTS
    if st.session_state.quiz_result is not None:
        q_res = st.session_state.quiz_result
        score = q_res["score"]
        total = q_res["total"]
        ans = q_res["answers"]
        weak_topics = q_res["weak_topics"]
        topic_st = q_res.get("topic_studied", "General")
        time_sp = q_res.get("time_spent", 3.0)
        percentage = (score / total) * 100

        st.write("")
        st.divider()

        st.markdown("""
        <div style="text-align:center; margin-bottom:16px;">
            <h3 style="color:#4778BD; font-weight:800; font-size:26px; margin:0;">
                📊 Topic Understanding Diagnostic
            </h3>
        </div>
        """, unsafe_allow_html=True)

        sc_col1, sc_col2, sc_col3 = st.columns([1, 1.4, 1])

        with sc_col2:
            if score >= 8:
                status_color = "#10B981"
                status_badge = "🌟 High Conceptual Understanding"
                feedback_text = f"Outstanding! Your study investment of {time_sp:.1f} hours has translated directly into high conceptual mastery."
                card_bg = "linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%)"
                card_border = "#A7F3D0"
            elif score >= 5:
                status_color = "#4778BD"
                status_badge = "👍 Moderate Understanding"
                feedback_text = f"Good attempt with {time_sp:.1f} hours studied. Revise the incorrect topics to convert this effort into top exam performance."
                card_bg = "linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%)"
                card_border = "#BFDBFE"
            else:
                status_color = "#F5A623"
                status_badge = "⚠️ Study Effectiveness Warning"
                feedback_text = f"You reported {time_sp:.1f} hours of study, but the quiz score suggests passive reading or conceptual confusion. Switch to active problem solving."
                card_bg = "linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%)"
                card_border = "#FDE68A"

            st.markdown(f"""
            <div style="background:{card_bg}; border:2px solid {card_border}; border-radius:20px; padding:24px; text-align:center; box-shadow:0 8px 24px rgba(0,0,0,0.06);">
                <div style="display:inline-block; background:{status_color}; color:#FFFFFF; font-weight:700; font-size:12px; padding:5px 16px; border-radius:30px; margin-bottom:10px;">
                    {status_badge}
                </div>
                <div style="font-size:13px; font-weight:600; color:#4B5563; text-transform:uppercase; letter-spacing:0.8px;">
                    Tested Topic: <strong>{topic_st}</strong> ({time_sp:.1f} hrs)
                </div>
                <div style="font-size:42px; font-weight:800; color:#1F2937; margin:6px 0;">
                    {score} <span style="font-size:22px; color:#6B7280; font-weight:500;">/ {total}</span>
                    <span style="font-size:20px; color:{status_color}; font-weight:700; margin-left:8px;">({percentage:.0f}%)</span>
                </div>
                <div style="background:#E5E7EB; border-radius:10px; height:10px; overflow:hidden; margin:12px auto; max-width:280px;">
                    <div style="width:{percentage}%; background:{status_color}; height:100%; border-radius:10px;"></div>
                </div>
                <p style="font-size:14px; font-weight:600; color:#374151; margin:8px 0 0 0;">
                    {feedback_text}
                </p>
            </div>
            """, unsafe_allow_html=True)

        # WEAK TOPIC IDENTIFICATION (FEATURE 3)
        st.write("")
        st.markdown("""
        <div style="margin-top:20px; margin-bottom:10px;">
            <h4 style="color:#4778BD; font-weight:800; font-size:20px; margin:0;">
                🎯 Identified Weak Topics & Focus Suggestions
            </h4>
        </div>
        """, unsafe_allow_html=True)

        if weak_topics:
            wt_chips = "".join([f"""<span style="display:inline-block; background:#FFF1F2; border:1.5px solid #FECDD3; color:#E11D48; font-weight:700; font-size:13px; padding:6px 14px; border-radius:20px; margin:4px 6px 4px 0;">📌 {t}</span>""" for t in weak_topics])
            st.markdown(f"""
            <div style="background:#FFF9F9; border:1.5px solid #FEE2E2; border-radius:16px; padding:18px 22px;">
                <p style="color:#991B1B; font-weight:600; font-size:14px; margin-bottom:10px;">
                    Based on your quiz responses, we recommend focused revision in:
                </p>
                <div style="display:flex; flex-wrap:wrap; gap:6px;">
                    {wt_chips}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:#ECFDF5; border:1.5px solid #A7F3D0; border-radius:16px; padding:18px 22px; color:#065F46; font-weight:600;">
                🎉 Exceptional work! You answered every question correctly with 100% accuracy.
            </div>
            """, unsafe_allow_html=True)

        # DETAILED ANSWER REVIEW
        st.write("")
        st.markdown("""
        <div style="margin-top:25px; margin-bottom:14px;">
            <h4 style="color:#4778BD; font-weight:800; font-size:20px; margin:0;">
                📖 Question-by-Question Review
            </h4>
        </div>
        """, unsafe_allow_html=True)

        rev_cols = st.columns(2)
        for i, q in enumerate(questions):
            col_target = rev_cols[i % 2]
            user_ans = ans[i] if i < len(ans) and ans[i] is not None else "Not answered"
            is_correct = (user_ans == q["answer"])

            card_border = "#BBF7D0" if is_correct else "#FECDD3"
            card_bg = "#F0FDF4" if is_correct else "#FFF1F2"
            tag_bg = "#10B981" if is_correct else "#EF4444"
            tag_text = "✅ Correct" if is_correct else "❌ Incorrect"

            with col_target:
                st.markdown(f"""
                <div style="background:{card_bg}; border:1.5px solid {card_border}; border-radius:16px; padding:16px 18px; margin-bottom:14px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                        <span style="font-weight:700; color:#333; font-size:14px;">Q{i+1}. {q['topic']} ({q['subject']})</span>
                        <span style="background:{tag_bg}; color:white; font-size:11px; font-weight:700; padding:3px 10px; border-radius:12px;">{tag_text}</span>
                    </div>
                    <div style="font-size:13.5px; color:#4B5563; font-weight:600; margin-bottom:8px;">
                        {q['question']}
                    </div>
                    <div style="font-size:12.5px; color:#374151;">
                        <strong>Your answer:</strong> <span style="color:{'#059669' if is_correct else '#DC2626'}; font-weight:700;">{user_ans}</span>
                    </div>
                    <div style="font-size:12.5px; color:#1F2937; margin-top:3px;">
                        <strong>Correct answer:</strong> <span style="color:#059669; font-weight:700;">{q['answer']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # PDF REPORT DOWNLOAD FOR QUIZ (FEATURE 6)
        pred_val = st.session_state.last_prediction_data["predicted_grade"] if st.session_state.last_prediction_data else 14.5
        g1_val = st.session_state.last_prediction_data["g1"] if st.session_state.last_prediction_data else 10
        g2_val = st.session_state.last_prediction_data["g2"] if st.session_state.last_prediction_data else 10
        st_val = st.session_state.last_prediction_data["study_hours"] if st.session_state.last_prediction_data else 5.0
        ab_val = st.session_state.last_prediction_data["absences"] if st.session_state.last_prediction_data else 0
        fa_val = st.session_state.last_prediction_data["failures"] if st.session_state.last_prediction_data else 0

        suggestions_quiz = generate_study_suggestions(
            predicted_grade=pred_val,
            study_hours=st_val,
            absences=ab_val,
            failures=fa_val,
            weak_topics=weak_topics
        )

        quiz_pdf_bytes = pdf_gen.generate_student_pdf_report(
            student_name=st.session_state.student_name,
            usn=st.session_state.usn,
            g1=g1_val,
            g2=g2_val,
            study_hours=st_val,
            absences=ab_val,
            failures=fa_val,
            predicted_grade=pred_val,
            model_name=model_name,
            topic_studied=topic_st,
            time_spent_hours=time_sp,
            quiz_score=score,
            total_quiz_questions=total,
            weak_topics=weak_topics,
            personalized_suggestions=suggestions_quiz
        )

        st.write("")
        rq1, rq2, rq3 = st.columns([1, 1.4, 1])
        with rq2:
            st.download_button(
                label="📄 Download Quiz & Understanding PDF Report",
                data=quiz_pdf_bytes,
                file_name=f"Quiz_Evaluation_{st.session_state.usn}.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )

        st.write("")
        retake_c1, retake_c2, retake_c3 = st.columns([1, 1.2, 1])
        with retake_c2:
            if st.button("🔄 Retake Quiz", key="btn_retake_quiz", type="secondary", use_container_width=True):
                st.session_state.quiz_result = None
                st.rerun()


# ==========================================
# 4. PERFORMANCE DASHBOARD
# ==========================================

elif page == "Performance Dashboard":

    st.markdown("""
    <div class="page-title">
        <span>📊</span> Performance Dashboard
    </div>
    <div class="page-subtitle">
        Comprehensive academic intelligence dashboard displaying prediction trends, 3-line marks trajectory, and topic understanding analytics.
    </div>
    """, unsafe_allow_html=True)

    # Fetch persistent records from SQLite Database
    preds_df = db.get_all_predictions()
    quiz_df = db.get_all_quiz_results()

    if not preds_df.empty:
        # Renumber attempts for display
        preds_df["Attempt"] = range(1, len(preds_df) + 1)

        # ATTRACTIVE METRIC CARDS (FEATURE 4)
        avg_pred = preds_df["predicted_grade"].mean()
        high_pred = preds_df["predicted_grade"].max()
        low_pred = preds_df["predicted_grade"].min()
        total_attempts = len(preds_df)

        m_col1, m_col2, m_col3, m_col4 = st.columns(4)

        with m_col1:
            st.metric(
                label="Average Predicted Grade",
                value=f"{avg_pred:.2f} / 20",
                delta=f"{avg_pred - 15.0:+.2f} vs Benchmark (15)"
            )

        with m_col2:
            st.metric(
                label="Highest Predicted Grade",
                value=f"{high_pred:.2f} / 20",
                delta="Peak Score"
            )

        with m_col3:
            st.metric(
                label="Lowest Predicted Grade",
                value=f"{low_pred:.2f} / 20",
                delta="Baseline"
            )

        with m_col4:
            st.metric(
                label="Total Prediction Attempts",
                value=str(total_attempts),
                delta="SQLite Persisted"
            )

        st.write("")
        st.divider()

        # THREE-LINE PLOTLY GRAPH (FEATURE 4)
        st.markdown("""
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
            <div>
                <h3 style="color:#4778BD; font-weight:800; font-size:22px; margin:0;">
                    📈 Grade Trajectory & Benchmark Comparison
                </h3>
                <p style="color:#666666; font-size:13.5px; margin:2px 0 0 0;">
                    Three-line comparison of Predicted Grade against Period 1 (G1) and Period 2 (G2) across all logged attempts.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Map DataFrame column names for Plotly
        plot_df = preds_df.rename(columns={
            "predicted_grade": "Predicted Grade",
            "g1": "G1",
            "g2": "G2"
        })

        fig = px.line(
            plot_df,
            x="Attempt",
            y=["Predicted Grade", "G1", "G2"],
            markers=True,
            title="",
            color_discrete_map={
                "Predicted Grade": "#4778BD",
                "G1": "#F5A623",
                "G2": "#10B981"
            }
        )

        # Preserved dashed horizontal target line at 15 marks
        fig.add_hline(
            y=15,
            line_dash="dash",
            line_color="#E11D48",
            line_width=2,
            annotation_text="Target Grade: 15",
            annotation_position="top left",
            annotation_font_color="#E11D48",
            annotation_font_size=12
        )

        fig.update_yaxes(
            range=[0, 20],
            dtick=2,
            title="Marks Out of 20",
            gridcolor="#F0F4FC",
            zerolinecolor="#E2E8F0"
        )

        fig.update_xaxes(
            title="Prediction Attempts",
            dtick=1,
            gridcolor="#F0F4FC"
        )

        fig.update_layout(
            template="plotly_white",
            height=460,
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(
                title=dict(text="Grade Metrics", font=dict(size=12, color="#333")),
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            hovermode="x unified",
            font=dict(family="Plus Jakarta Sans, sans-serif")
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "📌 The red dashed line represents the benchmark target grade of 15/20. "
            "Continuous tracking helps analyze performance trends and maintain high academic standards."
        )

        # QUIZ UNDERSTANDING ANALYTICS (FEATURE 4 & 5)
        if not quiz_df.empty:
            st.write("")
            st.divider()
            st.markdown("""
            <div style="margin-top:10px; margin-bottom:12px;">
                <h3 style="color:#4778BD; font-weight:800; font-size:22px; margin:0;">
                    🧠 Topic Understanding & Quiz Analytics
                </h3>
                <p style="color:#666666; font-size:13.5px; margin:2px 0 12px 0;">
                    Verification records analyzing study hours against quiz scores to gauge conceptual retention.
                </p>
            </div>
            """, unsafe_allow_html=True)

            q_metrics_col1, q_metrics_col2, q_metrics_col3 = st.columns(3)
            with q_metrics_col1:
                st.metric("Total Quizzes Attempted", str(len(quiz_df)))
            with q_metrics_col2:
                st.metric("Average Quiz Score", f"{quiz_df['score'].mean():.1f} / 10 ({quiz_df['percentage'].mean():.1f}%)")
            with q_metrics_col3:
                high_score = quiz_df['score'].max()
                st.metric("Highest Quiz Score", f"{high_score} / 10")

        # TABBED HISTORICAL RECORDS TABLE (FEATURE 5)
        st.write("")
        st.divider()
        st.markdown("""
        <div style="margin-top:10px; margin-bottom:12px;">
            <h3 style="color:#4778BD; font-weight:800; font-size:22px; margin:0;">
                📋 Student Performance History Records (SQLite Database)
            </h3>
        </div>
        """, unsafe_allow_html=True)

        tab_pred, tab_quiz = st.tabs(["📈 ML Grade Prediction History", "📚 Topic Quiz History"])

        with tab_pred:
            display_pred_df = preds_df[[
                "Attempt", "student_name", "usn", "predicted_grade", "g1", "g2",
                "study_hours", "absences", "failures", "timestamp"
            ]].rename(columns={
                "student_name": "Student Name",
                "usn": "USN",
                "predicted_grade": "Predicted Grade (/20)",
                "g1": "G1 Marks",
                "g2": "G2 Marks",
                "study_hours": "Study Hrs/Wk",
                "absences": "Absences",
                "failures": "Failures",
                "timestamp": "Date & Time"
            })
            st.dataframe(display_pred_df, use_container_width=True, hide_index=True)

        with tab_quiz:
            if not quiz_df.empty:
                display_quiz_df = quiz_df[[
                    "id", "student_name", "usn", "topic_studied", "time_spent_hours",
                    "score", "percentage", "weak_topics", "understanding_level", "timestamp"
                ]].rename(columns={
                    "id": "Quiz ID",
                    "student_name": "Student Name",
                    "usn": "USN",
                    "topic_studied": "Topic Studied",
                    "time_spent_hours": "Time Spent (Hrs)",
                    "score": "Score (/10)",
                    "percentage": "Percentage (%)",
                    "weak_topics": "Weak Topics",
                    "understanding_level": "Understanding Diagnostic",
                    "timestamp": "Date & Time"
                })
                st.dataframe(display_quiz_df, use_container_width=True, hide_index=True)
            else:
                st.info("No quiz records logged in database yet. Take the Topic Quiz to generate records.")

        # FEATURE 6: Download Comprehensive PDF Report from Dashboard
        st.write("")
        last_row = preds_df.iloc[-1]
        last_quiz = quiz_df.iloc[-1] if not quiz_df.empty else None

        last_weak = [t.strip() for t in last_quiz["weak_topics"].split(",") if t.strip() and t.strip() != "None"] if last_quiz is not None else []
        dash_suggestions = generate_study_suggestions(
            predicted_grade=last_row["predicted_grade"],
            study_hours=last_row["study_hours"],
            absences=last_row["absences"],
            failures=last_row["failures"],
            weak_topics=last_weak
        )

        dash_pdf = pdf_gen.generate_student_pdf_report(
            student_name=last_row.get("student_name", "Rohan Sharma"),
            usn=last_row.get("usn", "4VV24CI142"),
            g1=last_row["g1"],
            g2=last_row["g2"],
            study_hours=last_row["study_hours"],
            absences=last_row["absences"],
            failures=last_row["failures"],
            predicted_grade=last_row["predicted_grade"],
            model_name=last_row.get("model_name", "Random Forest"),
            topic_studied=last_quiz["topic_studied"] if last_quiz is not None else "General Academic",
            time_spent_hours=last_quiz["time_spent_hours"] if last_quiz is not None else 3.0,
            quiz_score=last_quiz["score"] if last_quiz is not None else 8,
            total_quiz_questions=10,
            weak_topics=last_weak,
            personalized_suggestions=dash_suggestions
        )

        dc1, dc2, dc3 = st.columns([1, 1.4, 1])
        with dc2:
            st.download_button(
                label="📄 Download Comprehensive Student PDF Report",
                data=dash_pdf,
                file_name=f"Full_Academic_Report_{last_row.get('usn', 'Student')}.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )

        st.write("")
        c_clear1, c_clear2, c_clear3 = st.columns([1, 1, 1])
        with c_clear3:
            if st.button("🗑️ Clear All Database History", key="btn_clear_db_hist", type="secondary", use_container_width=True):
                db.clear_all_history()
                st.session_state.prediction_history = []
                st.session_state.last_prediction_data = None
                st.session_state.quiz_result = None
                st.rerun()

    else:
        # CLEAN ANALYTICS EMPTY STATE
        st.markdown("""
        <div style="background:#F9FBFE; border:2px dashed #D6E4F8; border-radius:22px; padding:48px 30px; text-align:center; margin:30px 0;">
            <div style="font-size:52px; margin-bottom:12px;">📊</div>
            <h3 style="color:#4778BD; font-weight:800; font-size:22px; margin-bottom:8px;">
                No Performance History Logged in Database Yet
            </h3>
            <p style="color:#6B7280; font-size:15px; max-width:500px; margin:0 auto 24px auto; line-height:1.6;">
                Generate your first machine learning grade prediction to view your performance trajectory,
                comparative charts, quiz analytics, and download official PDF reports.
            </p>
        </div>
        """, unsafe_allow_html=True)

        empty_c1, empty_c2, empty_c3 = st.columns([1, 1.4, 1])
        with empty_c2:
            if st.button("Make Your First Prediction →", key="btn_empty_pred", type="primary", use_container_width=True):
                go_to_page("Performance Prediction")
                st.rerun()


# ==========================================
# END OF APPLICATION
# ==========================================
