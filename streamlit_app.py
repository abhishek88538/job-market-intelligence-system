import os
import json
import joblib
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as _go

from src.nlp.skill_extractor import SkillExtractor
from src.nlp.taxonomy import SKILL_TAXONOMY
from src.utils.helpers import format_currency

# Page Config
st.set_page_config(
    page_title="Real-Time Job Market Intelligence",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.3rem;
        font-weight: 700;
        background: linear-gradient(90deg, #1E88E5 0%, #1565C0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #555555;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8F9FA;
        border-radius: 10px;
        padding: 1.2rem;
        border-left: 5px solid #1E88E5;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: bold;
        color: #0D47A1;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #666666;
        text-transform: uppercase;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_resource
def load_nlp_extractor():
    return SkillExtractor()

@st.cache_data
def load_data():
    path = os.path.join(BASE_DIR, "data", "processed", "processed_job_postings.csv")
    if not os.path.exists(path):
        # Fallback to raw if processed doesn't exist yet
        path = os.path.join(BASE_DIR, "data", "raw", "raw_job_postings.csv")
    df = pd.read_csv(path)
    if "extracted_skills" not in df.columns:
        extractor = load_nlp_extractor()
        df["extracted_skills"] = df["job_description"].apply(extractor.extract_skills)
    else:
        df["extracted_skills"] = df["extracted_skills"].apply(
            lambda x: eval(x) if isinstance(x, str) and x.startswith("[") else ([s.strip() for s in str(x).split(",")] if pd.notna(x) else [])
        )
    return df

@st.cache_resource
def load_ml_models():
    model_path = os.path.join(BASE_DIR, "models", "salary_predictor.joblib")
    encoder_path = os.path.join(BASE_DIR, "models", "feature_encoder.joblib")
    skills_path = os.path.join(BASE_DIR, "models", "top_skills.json")
    metrics_path = os.path.join(BASE_DIR, "models", "metrics.json")

    if os.path.exists(model_path) and os.path.exists(encoder_path):
        model = joblib.load(model_path)
        encoder = joblib.load(encoder_path)
        with open(skills_path, "r") as f:
            top_skills = json.load(f)
        metrics = {}
        if os.path.exists(metrics_path):
            with open(metrics_path, "r") as f:
                metrics = json.load(f)
        return model, encoder, top_skills, metrics
    return None, None, [], {}

def main():
    st.markdown('<div class="main-header">💼 Real-Time Job Market Intelligence System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Automated NLP Skill Mining, Machine Learning Salary Analytics & Resume Intelligence | Developed by <b>Abhishek Mishra</b></div>', unsafe_allow_html=True)

    df = load_data()
    extractor = load_nlp_extractor()
    model, encoder, top_skills, metrics = load_ml_models()

    # Sidebar Filters
    st.sidebar.header("🔍 Global Market Filters")
    selected_roles = st.sidebar.multiselect("Filter Job Roles", options=sorted(df["job_title"].unique().tolist()), default=[])
    selected_locations = st.sidebar.multiselect("Filter Locations", options=sorted(df["location"].unique().tolist()), default=[])
    selected_exp = st.sidebar.multiselect("Experience Level", options=sorted(df["experience_level"].unique().tolist()), default=[])

    filtered_df = df.copy()
    if selected_roles:
        filtered_df = filtered_df[filtered_df["job_title"].isin(selected_roles)]
    if selected_locations:
        filtered_df = filtered_df[filtered_df["location"].isin(selected_locations)]
    if selected_exp:
        filtered_df = filtered_df[filtered_df["experience_level"].isin(selected_exp)]

    # Navigation Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Executive Market Overview",
        "🧠 NLP Skill Intelligence",
        "🤖 ML Salary Predictor Tool",
        "🎯 Resume & Skill Gap Analyzer"
    ])

    # TAB 1: EXECUTIVE OVERVIEW
    with tab1:
        st.subheader("Market Summary KPIs")
        c1, c2, c3, c4 = st.columns(4)

        salary_col = "annual_salary_inr" if "annual_salary_inr" in filtered_df.columns else "annual_salary_usd"
        avg_sal = filtered_df[salary_col].mean()
        max_sal = filtered_df[salary_col].max()
        
        # Skill frequency calculations for KPI
        all_skills = [s for skills in filtered_df["extracted_skills"] for s in skills]
        top_skill = pd.Series(all_skills).value_counts().index[0] if len(all_skills) > 0 else "Python"

        with c1:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Total Job Postings</div><div class="metric-value">{len(filtered_df):,}</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Average Annual Salary</div><div class="metric-value">{format_currency(avg_sal)}</div></div>', unsafe_allow_html=True)
        top_skill_display = "AI / ML" if top_skill == "ai/ml" else top_skill.title()
        with c3:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Top Demanded Tech Skill</div><div class="metric-value">{top_skill_display}</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-card"><div class="metric-label">Max Compensation</div><div class="metric-value">{format_currency(max_sal)}</div></div>', unsafe_allow_html=True)

        st.markdown("---")
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("### 💰 Salary Distribution by Role")
            fig_box = px.box(
                filtered_df, x=salary_col, y="job_title", color="job_title",
                labels={salary_col: "Annual Salary (₹ INR)", "job_title": "Job Role"},
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            fig_box.update_layout(showlegend=False, height=420)
            st.plotly_chart(fig_box, use_container_width=True)

        with col_right:
            st.markdown("### 📍 Top Hiring Locations")
            loc_counts = filtered_df["location"].value_counts().reset_index()
            loc_counts.columns = ["location", "count"]
            fig_bar = px.bar(
                loc_counts, x="count", y="location", orientation="h", color="count",
                color_continuous_scale="Blues", labels={"count": "Postings Count", "location": "Location"}
            )
            fig_bar.update_layout(height=420, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig_bar, use_container_width=True)

    # TAB 2: NLP SKILL INTELLIGENCE
    with tab2:
        st.subheader("NLP Skill Demand Taxonomy Mining")

        skill_freq_df = extractor.get_skill_frequencies(filtered_df, text_column="job_description")

        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown("### 🔥 Top 20 Demanded Tech Skills")
            fig_skills = px.bar(
                skill_freq_df.head(20),
                x="frequency", y="skill", color="category",
                orientation="h",
                labels={"frequency": "Frequency in Descriptions", "skill": "Skill Name"},
                color_discrete_sequence=px.colors.qualitative.Dark24
            )
            fig_skills.update_layout(height=520, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig_skills, use_container_width=True)

        with col2:
            st.markdown("### 🏷️ Skill Category Breakdown")
            cat_counts = skill_freq_df.groupby("category")["frequency"].sum().reset_index()
            fig_pie = px.pie(
                cat_counts, values="frequency", names="category",
                hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_pie.update_layout(height=520)
            st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown("---")
        st.markdown("### 💵 Highest Paying Skills (Average Salary Premium)")

        # Calculate average salary per skill
        skill_salaries = []
        for skill in skill_freq_df["skill"].head(30):
            has_skill_mask = filtered_df["extracted_skills"].apply(lambda s_list: skill in s_list)
            avg_s = filtered_df[has_skill_mask][salary_col].mean()
            if not np.isnan(avg_s):
                skill_salaries.append({"skill": skill, "avg_salary": avg_s, "count": has_skill_mask.sum()})

        skill_sal_df = pd.DataFrame(skill_salaries).sort_values(by="avg_salary", ascending=False)
        fig_sal_skill = px.bar(
            skill_sal_df.head(15), x="skill", y="avg_salary", color="avg_salary",
            color_continuous_scale="Viridis", labels={"avg_salary": "Average Salary (₹)", "skill": "Skill"}
        )
        fig_sal_skill.update_layout(height=400)
        st.plotly_chart(fig_sal_skill, use_container_width=True)

    # TAB 3: ML SALARY PREDICTOR
    with tab3:
        st.subheader("🤖 Machine Learning Salary Estimation Model")

        if model is None or encoder is None:
            st.warning("⚠️ ML Model artifacts not found. Run `python -m src.ml.train_salary_model` to train the model.")
        else:
            if metrics:
                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Model Architecture", "Random Forest Regressor")
                col_m2.metric("R² Score", f"{metrics.get('r2_score', 0):.2f}")
                col_m3.metric("Mean Absolute Error (MAE)", format_currency(metrics.get("mae", 0)))

            st.markdown("---")
            st.markdown("### 🧮 Interactive Salary Calculator")

            col_p1, col_p2 = st.columns(2)
            with col_p1:
                p_role = st.selectbox("Select Target Job Role", options=sorted(df["job_title"].unique()))
                p_exp = st.selectbox("Select Experience Level", options=["Entry Level", "Mid Level", "Senior Level", "Lead / Principal"])
                p_loc = st.selectbox("Select Job Location", options=sorted(df["location"].unique()))

            with col_p2:
                st.write("Select Tech Skills Included in Candidate Profile:")
                default_selected = ["python", "sql"] if "python" in top_skills else top_skills[:2]
                p_skills = st.multiselect("Candidate Skillset", options=top_skills, default=default_selected)

            if st.button("🚀 Estimate Annual Salary", type="primary", use_container_width=True):
                # Prepare single sample row
                sample_dict = {
                    "job_title": [p_role],
                    "location": [p_loc],
                    "experience_level": [p_exp]
                }
                for s in top_skills:
                    sample_dict[f"skill_{s}"] = [1 if s in p_skills else 0]

                sample_df = pd.DataFrame(sample_dict)
                transformed_sample = encoder.transform(sample_df)
                predicted_sal = model.predict(transformed_sample)[0]

                st.balloons()
                st.success(f"### Estimated Base Annual Salary: **{format_currency(predicted_sal)} INR**")

    # TAB 4: RESUME MATCH & SKILL GAP ANALYZER
    with tab4:
        st.subheader("🎯 Resume Skill Gap Analyzer")
        st.write("Paste your target job description or resume text below to detect matched tech skills and discover critical missing skill gaps!")

        target_role = st.selectbox("Compare Against Role Baseline", options=sorted(df["job_title"].unique()), key="resume_target_role")
        user_text = st.text_area("Paste Candidate Resume or Profile Summary:", height=180, placeholder="e.g. Data Analyst experienced in Python, SQL, Tableau, PostgreSQL, and pandas...")

        if st.button("🔍 Analyze Skill Match", type="secondary", use_container_width=True):
            if not user_text.strip():
                st.warning("Please paste some resume text first.")
            else:
                user_skills = set(extractor.extract_skills(user_text))

                # Role benchmarks
                role_df = df[df["job_title"] == target_role]
                role_all_skills = [s for skills in role_df["extracted_skills"] for s in skills]
                role_top_skills = set(pd.Series(role_all_skills).value_counts().head(10).index)

                matched_skills = user_skills.intersection(role_top_skills)
                missing_skills = role_top_skills.difference(user_skills)

                match_score = (len(matched_skills) / len(role_top_skills) * 100) if role_top_skills else 0

                c_res1, c_res2 = st.columns(2)
                with c_res1:
                    st.metric("Skill Alignment Score", f"{match_score:.1f}%")
                    st.markdown("### ✅ Detected Skills in Profile")
                    if user_skills:
                        st.write(", ".join([f"`{s}`" for s in sorted(list(user_skills))]))
                    else:
                        st.write("No matching taxonomy skills detected.")

                with c_res2:
                    st.markdown("### ⚠️ Key Missing Skill Gaps for Target Role")
                    if missing_skills:
                        st.write(", ".join([f"`{s}`" for s in sorted(list(missing_skills))]))
                    else:
                        st.write("🎉 Outstanding match! No critical skill gaps detected.")

if __name__ == "__main__":
    main()
