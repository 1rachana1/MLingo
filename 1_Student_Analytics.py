
import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Student Analytics | MLingo",
    page_icon="📊",
    layout="wide"
)

# ---------------- STYLING ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10152B, #191D3A);
    color: #F4F4FF;
}

/* SIDEBAR BACKGROUND */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #30245C, #493477);
    border-right: 2px solid #9275D8;
}

/* SIDEBAR TEXT */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #FFFFFF;
}

/* NAVIGATION LINKS */
[data-testid="stSidebar"] [data-testid="stPageLink"] a {
    background-color: #40316B;
    border: 1px solid #59468A;
    border-radius: 10px;
    padding: 10px;
    margin-bottom: 7px;
    color: #FFFFFF !important;
    transition: 0.2s ease;
}

/* HOVER EFFECT */
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
    background-color: #7659B5;
    border-color: #B9A0F5;
    color: #FFFFFF !important;
}

.analytics-card {
    background: #202747;
    border: 1px solid #343D68;
    padding: 20px;
    border-radius: 15px;
}

.analytics-label {
    color: #B9C1E8;
    font-size: 14px;
}

.analytics-value {
    color: white;
    font-size: 29px;
    font-weight: 800;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_DIR, "dashboard_data.csv")

@st.cache_data
def load_data(path):
    return pd.read_csv(path)

try:
    df = load_data(DATA_PATH)
except Exception as e:
    st.error(f"Could not load dashboard data: {e}")
    st.stop()

# ---------------- PAGE HEADER ----------------

st.title("📊 Student Analytics")
st.markdown(
    "Explore student risk patterns, academic performance "
    "and module-level insights."
)

st.divider()

# ---------------- FILTERS ----------------

st.subheader("Filter Student Records")

col1, col2, col3 = st.columns(3)

with col1:
    modules = sorted(df["code_module"].dropna().unique().tolist())
    selected_modules = st.multiselect(
        "Select Modules",
        modules,
        default=modules
    )

with col2:
    risk_options = ["Low", "Medium", "High"]
    selected_risks = st.multiselect(
        "Select Risk Levels",
        risk_options,
        default=risk_options
    )

with col3:
    results = sorted(df["final_result"].dropna().unique().tolist())
    selected_results = st.multiselect(
        "Actual Final Results",
        results,
        default=results
    )

filtered_df = df[
    df["code_module"].isin(selected_modules)
    & df["risk_level"].isin(selected_risks)
    & df["final_result"].isin(selected_results)
].copy()

# ---------------- METRICS ----------------

st.divider()
st.subheader("Performance Overview")

total = len(filtered_df)

high = (filtered_df["risk_level"] == "High").sum()
medium = (filtered_df["risk_level"] == "Medium").sum()
low = (filtered_df["risk_level"] == "Low").sum()

failures = (filtered_df["final_result"] == "Fail").sum()
actual_fail_rate = failures / total * 100 if total else 0

c1, c2, c3, c4 = st.columns(4)

metrics = [
    (c1, "Students", total),
    (c2, "High Risk", high),
    (c3, "Medium Risk", medium),
    (c4, "Actual Failures", failures)
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="analytics-card">
            <div class="analytics-label">{label}</div>
            <div class="analytics-value">{value:,}</div>
        </div>
        """, unsafe_allow_html=True)

st.caption(
    f"Actual failure rate in the selected records: {actual_fail_rate:.1f}%"
)

# ---------------- RISK DISTRIBUTION ----------------

st.divider()
st.subheader("Risk Distribution")

chart1, chart2 = st.columns(2)

risk_data = (
    filtered_df["risk_level"]
    .value_counts()
    .reindex(["Low", "Medium", "High"], fill_value=0)
    .rename_axis("Risk Level")
    .reset_index(name="Students")
)

with chart1:
    fig = px.pie(
        risk_data,
        names="Risk Level",
        values="Students",
        hole=0.55,
        color="Risk Level",
        color_discrete_map={
            "Low": "#34D399",
            "Medium": "#FBBF24",
            "High": "#FB7185"
        },
        title="Student Risk Categories"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, width="stretch")

with chart2:
    fig = px.bar(
        risk_data,
        x="Risk Level",
        y="Students",
        color="Risk Level",
        text="Students",
        color_discrete_map={
            "Low": "#34D399",
            "Medium": "#FBBF24",
            "High": "#FB7185"
        },
        title="Number of Students by Risk"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False
    )

    st.plotly_chart(fig, width="stretch")

# ---------------- MODULE ANALYSIS ----------------

st.divider()
st.subheader("Module-wise Risk Analysis")

module_data = (
    filtered_df.groupby(["code_module", "risk_level"])
    .size()
    .reset_index(name="Students")
)

fig = px.bar(
    module_data,
    x="code_module",
    y="Students",
    color="risk_level",
    barmode="group",
    color_discrete_map={
        "Low": "#34D399",
        "Medium": "#FBBF24",
        "High": "#FB7185"
    },
    labels={
        "code_module": "Module",
        "risk_level": "Risk Level"
    },
    title="Risk Categories Across Modules"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(fig, width="stretch")

# ---------------- ACTUAL VS PREDICTED ----------------

st.divider()
st.subheader("Actual vs Predicted Outcomes")

comparison = (
    filtered_df.groupby(
        ["final_result", "predicted_result"]
    )
    .size()
    .reset_index(name="Students")
)

fig = px.density_heatmap(
    comparison,
    x="predicted_result",
    y="final_result",
    z="Students",
    histfunc="sum",
    color_continuous_scale="Purples",
    title="Actual and Predicted Student Outcomes"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(fig, width="stretch")

# ---------------- STUDENT TABLE ----------------

st.divider()
st.subheader("Student Records")

display_columns = [
    "id_student",
    "code_module",
    "early_mean_score",
    "fail_risk_score",
    "risk_level",
    "predicted_result",
    "final_result"
]

st.dataframe(
    filtered_df[display_columns].sort_values(
        "fail_risk_score", ascending=False
    ),
    width="stretch",
    hide_index=True
)

st.caption(
    "Risk scores are model estimates. Actual results are shown "
    "for retrospective evaluation, not as prediction inputs."
)
