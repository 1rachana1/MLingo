
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import joblib

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="MLingo | Learn Smarter",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- AUTHENTICATION ----------------

import auth

user = auth.require_login()
auth.sidebar_account(user)

# ---------------- CUSTOM STYLING ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* MAIN PAGE */
.stApp {
    background-color: #E8E7DF;
    color: #294641;
}

/* MAIN CONTENT */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* GENERAL TEXT */
.stApp p,
.stApp li,
.stApp label,
.stApp [data-testid="stMarkdownContainer"] {
    color: #31534F;
}

/* MAIN HEADINGS */
h1, h2, h3, h4 {
    color: #294641 !important;
    font-weight: 700 !important;
}

/* SECONDARY HEADINGS */
h5, h6 {
    color: #315F59 !important;
}

/* CAPTIONS */
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #526B64 !important;
}

/* INPUT LABELS */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p {
    color: #294641 !important;
    font-weight: 600 !important;
}

/* QUICK ACCESS CARDS */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #D5DFD8;
    border-radius: 16px;
    transition: all 0.25s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #83AAA0;
    background-color: #FCFDFB;
    box-shadow: 0 5px 16px rgba(49, 83, 79, 0.09);
}

/* QUICK ACCESS LINKS */
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stPageLink"] a {
    background-color: #D3E5E0;
    color: #294641 !important;
    border: 1px solid #BFD6CF;
    border-radius: 9px;
    padding: 8px 12px;
    font-weight: 600;
    text-decoration: none;
}

div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stPageLink"] a:hover {
    background-color: #BFDAD2;
    color: #294641 !important;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #C9DCD8;
    border-right: 1px solid #B6CDC6;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #294641 !important;
}

/* SIDEBAR NAVIGATION */
[data-testid="stSidebar"] [data-testid="stPageLink"] a {
    background-color: #E8E7DF;
    border: 1px solid #D1DED8;
    border-radius: 10px;
    padding: 10px;
    margin-bottom: 7px;
    color: #294641 !important;
    transition: 0.2s ease;
}

[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
    background-color: #D3E5E0;
    border-color: #83AAA0;
    color: #294641 !important;
}

/* HERO SECTION */
.hero {
    background: linear-gradient(120deg, #D3E5E0, #E5E4D9);
    padding: 38px;
    border-radius: 22px;
    border: 1px solid #C5DAD2;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 42px;
    color: #294641 !important;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    font-size: 16px;
    color: #31534F !important;
}

/* OWL INTRO CARD */
.owl-intro {
    background: linear-gradient(145deg, #D3E5E0, #E8E7DF);
    border: 1px solid #C5DAD2;
    border-radius: 22px;
    padding: 30px 20px;
    text-align: center;
    min-height: 250px;
}

.owl-intro h2 {
    color: #294641 !important;
}

.owl-intro p {
    color: #31534F !important;
}

/* METRIC CARDS */
.metric-card {
    background: #FFFFFF;
    padding: 22px;
    border-radius: 17px;
    border: 1px solid #D5DFD8;
    box-shadow: 0 3px 12px rgba(49, 83, 79, 0.05);
}

.metric-label {
    color: #526B64 !important;
    font-size: 14px;
    font-weight: 600;
}

.metric-value {
    color: #315F59 !important;
    font-size: 30px;
    font-weight: 800;
}

/* SECTION TITLES */
.section-title {
    color: #294641 !important;
    font-size: 23px;
    font-weight: 700;
    margin-top: 22px;
}

/* OWL TUTOR CARD */
.owl-card {
    background: linear-gradient(120deg, #D3E5E0, #E8E7DF);
    border-left: 5px solid #39766F;
    padding: 22px;
    border-radius: 14px;
    margin-top: 15px;
}

.owl-card h2 {
    color: #294641 !important;
}

.owl-card p {
    color: #31534F !important;
}

/* BUTTONS */
.stButton button {
    background: #39766F;
    color: #FFFFFF !important;
    border-radius: 10px;
    border: none;
    font-weight: 600;
}

.stButton button:hover {
    background: #315F59;
    color: #FFFFFF !important;
}

/* INPUT BOXES */
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background-color: #FFFFFF;
    color: #294641 !important;
    border-color: #C5DAD2;
}

/* DATAFRAME */
[data-testid="stDataFrame"] {
    color: #294641 !important;
}

/* DIVIDERS */
hr {
    border-color: #CDDAD3 !important;
}

/* LINKS */
.stApp a {
    color: #315F59 !important;
}

/* METRIC LABELS */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #526B64 !important;
}

/* METRIC VALUES */
[data-testid="stMetricValue"] {
    color: #315F59 !important;
}

/* FOOTER */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOAD PROJECT DATA ----------------

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_PATH = os.path.join(PROJECT_DIR, "dashboard_data.csv")
MODEL_PATH = os.path.join(
    PROJECT_DIR, "models", "mlingo_student_risk_model.joblib"
)

@st.cache_data
def load_dashboard_data(path):
    return pd.read_csv(path)

@st.cache_resource
def load_model(path):
    return joblib.load(path)

try:
    dashboard_data = load_dashboard_data(DATA_PATH)
    model_bundle = load_model(MODEL_PATH)
except Exception as e:
    st.error(f"Unable to load project files: {e}")
    st.stop()


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("# 🦉 MLingo")
    st.caption("Learn smarter. Grow stronger.")
    st.divider()

    st.markdown("### Navigation")

    st.page_link(
        "app.py",
        label="Home",
        icon="🏠"
    )

    st.page_link(
        "pages/5_Learning_Zone.py",
        label="Learning Zone",
        icon="📚"
    )

    st.page_link(
        "pages/1_Student_Analytics.py",
        label="Student Analytics",
        icon="📊"
    )

    st.page_link(
        "pages/2_Student_Profiles.py",
        label="Student Profiles",
        icon="👤"
    )

    st.page_link(
        "pages/3_Owl_Tutor.py",
        label="Owl Tutor",
        icon="🦉"
    )

    st.page_link(
        "pages/4_Model_Insights.py",
        label="Model Insights",
        icon="🧠"
    )

    st.divider()
    st.caption("Powered by Machine Learning")


# ---------------- HOMEPAGE HERO ----------------

hero_col1, hero_col2 = st.columns([1.7, 1])

with hero_col1:
    st.markdown("""
    <div class="hero">
        <p style="font-size:14px; letter-spacing:2px;">
            YOUR PERSONAL LEARNING COMPANION
        </p>
        <h1>Learn smarter.<br>Grow stronger. 🦉</h1>
        <p>
            Welcome to MLingo — an intelligent learning platform
            that transforms student data into meaningful insights
            and personalized academic support.
        </p>
        <p style="font-size:14px;">
            Discover your progress. Understand your learning.
            Take your next step.
        </p>
    </div>
    """, unsafe_allow_html=True)

with hero_col2:
    st.markdown("""
    <div class="owl-intro">
        <div style="font-size:85px;">🦉</div>
        <h2>Hello, Learner!</h2>
        <p>
            Your journey towards better learning
            starts here.
        </p>
        <p style="color:#315F59;font-weight:600;">
            Explore • Learn • Improve
        </p>
    </div>
    """, unsafe_allow_html=True)


# ---------------- QUICK ACCESS CARDS ----------------

st.markdown(
    '<div class="section-title">🚀 Explore MLingo</div>',
    unsafe_allow_html=True
)

quick1, quick2, quick3, quick4 = st.columns(4)

with quick1:
    with st.container(border=True):
        st.markdown("### 📊 Student Analytics")
        st.caption("Explore student performance and risk patterns.")
        st.page_link(
            "pages/1_Student_Analytics.py",
            label="Explore Analytics →"
        )

with quick2:
    with st.container(border=True):
        st.markdown("### 👤 Student Profiles")
        st.caption("View individual student predictions and insights.")
        st.page_link(
            "pages/2_Student_Profiles.py",
            label="View Profiles →"
        )

with quick3:
    with st.container(border=True):
        st.markdown("### 🦉 Owl Tutor")
        st.caption("Discover personalized learning recommendations.")
        st.page_link(
            "pages/3_Owl_Tutor.py",
            label="Meet Owl Tutor →"
        )

with quick4:
    with st.container(border=True):
        st.markdown("### 🧠 Model Insights")
        st.caption("Understand model performance and predictions.")
        st.page_link(
            "pages/4_Model_Insights.py",
            label="Explore Model →"
        )

st.divider()


# ---------------- DASHBOARD METRICS ----------------

total_students = len(dashboard_data)

high_risk = (
    dashboard_data["risk_level"] == "High"
).sum()

medium_risk = (
    dashboard_data["risk_level"] == "Medium"
).sum()

low_risk = (
    dashboard_data["risk_level"] == "Low"
).sum()

col1, col2, col3, col4 = st.columns(4)

metrics = [
    (col1, "Total Students", total_students),
    (col2, "High Risk", high_risk),
    (col3, "Medium Risk", medium_risk),
    (col4, "Low Risk", low_risk)
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value:,}</div>
        </div>
        """, unsafe_allow_html=True)


# ---------------- RISK DISTRIBUTION ----------------

st.markdown(
    '<div class="section-title">Student Risk Overview</div>',
    unsafe_allow_html=True
)

chart_col1, chart_col2 = st.columns(2)

risk_order = ["Low", "Medium", "High"]

risk_counts = (
    dashboard_data["risk_level"]
    .value_counts()
    .reindex(risk_order, fill_value=0)
    .reset_index()
)

risk_counts.columns = ["Risk Level", "Students"]

# Teal & Sand risk colours
risk_colors = {
    "Low": "#39766F",
    "Medium": "#D8B985",
    "High": "#B87570"
}

with chart_col1:
    fig = px.pie(
        risk_counts,
        names="Risk Level",
        values="Students",
        hole=0.62,
        color="Risk Level",
        color_discrete_map=risk_colors
    )

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=30, b=20, l=20, r=20),
        legend_title_text="Risk Category",
        font=dict(
            color="#294641",
            size=13,
            family="Inter"
        )
    )

    fig.update_traces(
        textfont_color="#294641"
    )

    st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    fig2 = px.bar(
        risk_counts,
        x="Risk Level",
        y="Students",
        color="Risk Level",
        color_discrete_map=risk_colors,
        text="Students",
        category_orders={"Risk Level": risk_order}
    )

    fig2.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(t=30, b=20, l=20, r=20),
        font=dict(
            color="#294641",
            size=13,
            family="Inter"
        ),
        xaxis=dict(
            title="Risk Level",
            color="#315F59",
            showgrid=False
        ),
        yaxis=dict(
            title="Number of Students",
            color="#315F59",
            gridcolor="#E1E5DC"
        )
    )

    fig2.update_traces(
        textfont_color="#294641"
    )

    st.plotly_chart(fig2, use_container_width=True)


# ---------------- OWL TUTOR MESSAGE ----------------

st.markdown(
    '<div class="section-title">Meet Your Learning Companion</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="owl-card">
    <h2>🦉 Hello, Learner!</h2>
    <p>
        I'm your MLingo Owl Tutor. I help identify students
        who may need additional academic support.
        Let's turn learning data into meaningful action!
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Note: Risk scores are model estimates, not confirmed outcomes. "
    "They should support human review rather than determine student decisions."
)

st.divider()

st.caption("MLingo | Intelligent Learning Analytics Platform")
