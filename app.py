import ast
import json
import os
from typing import Any, Dict, List

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request

from src.nlp.skill_extractor import SkillExtractor
from src.utils.helpers import format_currency

app = Flask(__name__, static_folder="static", template_folder="templates")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "salary_predictor.joblib")
ENCODER_PATH = os.path.join(BASE_DIR, "models", "feature_encoder.joblib")
TOP_SKILLS_PATH = os.path.join(BASE_DIR, "models", "top_skills.json")
METRICS_PATH = os.path.join(BASE_DIR, "models", "metrics.json")
PROCESSED_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "processed_job_postings.csv")
RAW_DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "raw_job_postings.csv")

EXPERIENCE_LEVELS = ["Entry Level", "Mid Level", "Senior Level", "Lead / Principal"]

SKILL_EXTRACTOR = SkillExtractor()


def _parse_skills_cell(value: Any) -> List[str]:
    """Safely parse extracted skills from a CSV cell."""
    if isinstance(value, list):
        return value
    if pd.isna(value):
        return []
    text = str(value).strip()
    if text.startswith("["):
        try:
            parsed = ast.literal_eval(text)
            if isinstance(parsed, list):
                return [str(s).strip() for s in parsed if str(s).strip()]
        except (ValueError, SyntaxError):
            pass
    return [s.strip() for s in text.split(",") if s.strip()]


def _load_artifacts():
    """Load ML model, feature encoder, top skills, and metrics."""
    try:
        model = joblib.load(MODEL_PATH)
        encoder = joblib.load(ENCODER_PATH)
        with open(TOP_SKILLS_PATH, "r", encoding="utf-8") as f:
            top_skills = json.load(f)
        metrics = {}
        if os.path.exists(METRICS_PATH):
            with open(METRICS_PATH, "r", encoding="utf-8") as f:
                metrics = json.load(f)
        print("Successfully loaded salary prediction model and feature encoder.")
        return model, encoder, top_skills, metrics
    except Exception as exc:
        print(f"Error loading model artifacts: {exc}")
        return None, None, [], {}


def _load_dataset() -> pd.DataFrame:
    """Load processed job postings dataset (or fall back to raw dataset)."""
    path = PROCESSED_DATA_PATH if os.path.exists(PROCESSED_DATA_PATH) else RAW_DATA_PATH
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path)
    if "extracted_skills" in df.columns:
        df["extracted_skills"] = df["extracted_skills"].apply(_parse_skills_cell)
    elif "job_description" in df.columns:
        df["extracted_skills"] = df["job_description"].apply(SKILL_EXTRACTOR.extract_skills)
    else:
        df["extracted_skills"] = [[] for _ in range(len(df))]
    return df


def _build_market_stats(df: pd.DataFrame, top_skills: List[str], metrics: Dict[str, Any]) -> Dict[str, Any]:
    """Precompute dataset and NLP market intelligence statistics."""
    if df.empty:
        return {
            "model_name": "Random Forest Regressor",
            "metrics": metrics,
            "total_postings": 0,
            "avg_salary": 0,
            "max_salary": 0,
            "min_salary": 0,
            "top_skill": "python",
            "roles": [],
            "locations": [],
            "experience_levels": EXPERIENCE_LEVELS,
            "top_skills": top_skills,
            "role_avg_salaries": [],
            "location_counts": [],
            "top_skill_frequencies": [],
        }

    salary_col = "annual_salary_inr" if "annual_salary_inr" in df.columns else "annual_salary_usd"

    all_skills = [s for skills in df["extracted_skills"] for s in skills]
    skill_counts = pd.Series(all_skills).value_counts() if all_skills else pd.Series(dtype=int)
    top_skill = str(skill_counts.index[0]) if not skill_counts.empty else "python"

    role_stats = (
        df.groupby("job_title")[salary_col]
        .agg(["mean", "count"])
        .reset_index()
        .sort_values(by="mean", ascending=False)
    )
    role_avg_salaries = [
        {
            "role": row["job_title"],
            "avg_salary": round(float(row["mean"]), 0),
            "formatted_salary": format_currency(float(row["mean"])),
            "count": int(row["count"]),
        }
        for _, row in role_stats.iterrows()
    ]

    loc_stats = (
        df.groupby("location")[salary_col]
        .agg(["count", "mean"])
        .reset_index()
        .sort_values(by="count", ascending=False)
    )
    location_counts = [
        {
            "location": row["location"],
            "count": int(row["count"]),
            "avg_salary": round(float(row["mean"]), 0),
            "formatted_salary": format_currency(float(row["mean"])),
        }
        for _, row in loc_stats.iterrows()
    ]

    top_skill_frequencies = []
    for skill, freq in skill_counts.head(15).items():
        has_skill = df["extracted_skills"].apply(lambda s_list: skill in s_list)
        avg_sal = float(df.loc[has_skill, salary_col].mean())
        category = SKILL_EXTRACTOR.skill_to_category.get(skill, "Other")
        top_skill_frequencies.append(
            {
                "skill": skill,
                "frequency": int(freq),
                "percentage": round(float(freq) / len(df) * 100, 1),
                "category": category,
                "avg_salary": round(avg_sal, 0),
                "formatted_salary": format_currency(avg_sal),
            }
        )

    return {
        "model_name": "Random Forest Regressor",
        "currency": "INR",
        "metrics": metrics,
        "total_postings": int(len(df)),
        "avg_salary": round(float(df[salary_col].mean()), 0),
        "avg_salary_formatted": format_currency(float(df[salary_col].mean())),
        "max_salary": round(float(df[salary_col].max()), 0),
        "max_salary_formatted": format_currency(float(df[salary_col].max())),
        "min_salary": round(float(df[salary_col].min()), 0),
        "top_skill": top_skill,
        "roles": sorted(df["job_title"].dropna().unique().tolist()),
        "locations": sorted(df["location"].dropna().unique().tolist()),
        "experience_levels": EXPERIENCE_LEVELS,
        "top_skills": top_skills,
        "role_avg_salaries": role_avg_salaries,
        "location_counts": location_counts,
        "top_skill_frequencies": top_skill_frequencies,
    }


MODEL, ENCODER, TOP_SKILLS, METRICS = _load_artifacts()
DATASET = _load_dataset()
MARKET_STATS = _build_market_stats(DATASET, TOP_SKILLS, METRICS)


def _predict_salary_for_profile(job_title: str, location: str, experience_level: str, skills: List[str]) -> float:
    """Build feature vector and run salary prediction model."""
    sample_dict: Dict[str, List[Any]] = {
        "job_title": [job_title],
        "location": [location],
        "experience_level": [experience_level],
    }
    selected_set = {s.lower().strip() for s in skills}
    for skill in TOP_SKILLS:
        sample_dict[f"skill_{skill}"] = [1 if skill in selected_set else 0]

    sample_df = pd.DataFrame(sample_dict)
    transformed = ENCODER.transform(sample_df)
    return float(MODEL.predict(transformed)[0])


def _get_salary_tier_meta(predicted_salary: float, market_avg: float) -> Dict[str, str]:
    """Return UI metadata badge based on predicted compensation vs market average."""
    ratio = (predicted_salary / market_avg) if market_avg > 0 else 1.0
    if ratio >= 1.3:
        return {
            "emoji": "🚀",
            "label": "Executive / Top Percentile",
            "color": "#10b981",
            "description": "Compensation sits significantly above market median.",
        }
    if ratio >= 1.05:
        return {
            "emoji": "💎",
            "label": "Above Market",
            "color": "#06b6d4",
            "description": "Strong compensation package outperforming market baseline.",
        }
    if ratio >= 0.85:
        return {
            "emoji": "💼",
            "label": "Market Competitive",
            "color": "#8b5cf6",
            "description": "Aligned with prevailing compensation benchmarks for this role.",
        }
    return {
        "emoji": "🌱",
        "label": "Early Career / Foundation",
        "color": "#f59e0b",
        "description": "Entry-band compensation with strong growth upside as skills expand.",
    }


def _get_match_tier_meta(score: float) -> Dict[str, str]:
    """Return UI metadata badge for resume-to-role skill alignment score."""
    if score >= 75:
        return {
            "emoji": "🏆",
            "label": "Strong Role Fit",
            "color": "#10b981",
            "description": "Your profile covers most core skills demanded for this role.",
        }
    if score >= 45:
        return {
            "emoji": "⚡",
            "label": "Moderate Fit",
            "color": "#06b6d4",
            "description": "Solid foundation; targeting a few missing skills will boost readiness.",
        }
    return {
        "emoji": "🎯",
        "label": "Upskilling Recommended",
        "color": "#f59e0b",
        "description": "Significant skill gaps identified relative to role benchmarks.",
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/stats", methods=["GET"])
def get_stats():
    return jsonify(MARKET_STATS)


@app.route("/predict", methods=["POST"])
def predict_salary():
    if MODEL is None or ENCODER is None:
        return jsonify({"error": "ML salary model artifacts are not loaded."}), 500

    data = request.get_json(silent=True) or {}
    job_title = str(data.get("job_title", "")).strip()
    location = str(data.get("location", "")).strip()
    experience_level = str(data.get("experience_level", "")).strip()

    if not job_title or not location or not experience_level:
        return jsonify({"error": "Please select job_title, location, and experience_level."}), 400

    skills = data.get("skills", [])
    if isinstance(skills, str):
        skills = SKILL_EXTRACTOR.extract_skills(skills)
    elif not isinstance(skills, list):
        skills = []

    custom_text = str(data.get("custom_skills_text", "")).strip()
    if custom_text:
        extracted_from_text = SKILL_EXTRACTOR.extract_skills(custom_text)
        skills = sorted(list(set([str(s).lower().strip() for s in skills] + extracted_from_text)))

    predicted_salary = _predict_salary_for_profile(job_title, location, experience_level, skills)

    # Role benchmark from dataset
    salary_col = "annual_salary_inr" if "annual_salary_inr" in DATASET.columns else "annual_salary_usd"
    role_df = DATASET[DATASET["job_title"] == job_title] if not DATASET.empty else pd.DataFrame()
    role_avg = float(role_df[salary_col].mean()) if not role_df.empty else float(MARKET_STATS["avg_salary"])
    market_avg = float(MARKET_STATS["avg_salary"]) or predicted_salary
    delta_vs_role_pct = round(((predicted_salary - role_avg) / role_avg) * 100, 1) if role_avg > 0 else 0.0

    # Experience progression breakdown for the selected role & location
    max_exp_sal = 0.0
    exp_breakdown = []
    for exp in EXPERIENCE_LEVELS:
        est = _predict_salary_for_profile(job_title, location, exp, skills)
        max_exp_sal = max(max_exp_sal, est)
        exp_breakdown.append(
            {
                "experience_level": exp,
                "predicted_salary": round(est, 0),
                "formatted_salary": format_currency(est),
                "is_selected": exp == experience_level,
            }
        )

    for item in exp_breakdown:
        item["bar_percentage"] = round((item["predicted_salary"] / max_exp_sal) * 100, 1) if max_exp_sal > 0 else 0.0

    tier_meta = _get_salary_tier_meta(predicted_salary, market_avg)
    r2_pct = round(float(METRICS.get("r2_score", 0.78)) * 100, 1)

    return jsonify(
        {
            "status": "success",
            "job_title": job_title,
            "location": location,
            "experience_level": experience_level,
            "skills": skills,
            "predicted_salary": round(predicted_salary, 0),
            "currency": "INR",
            "formatted_salary": format_currency(predicted_salary),
            "salary_range_low": format_currency(max(0.0, predicted_salary - float(METRICS.get("mae", 250000)))),
            "salary_range_high": format_currency(predicted_salary + float(METRICS.get("mae", 250000))),
            "role_avg_salary": format_currency(role_avg),
            "delta_vs_role_pct": delta_vs_role_pct,
            "model_r2_pct": r2_pct,
            "meta": tier_meta,
            "experience_breakdown": exp_breakdown,
        }
    )


@app.route("/api/analyze-resume", methods=["POST"])
def analyze_resume():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    target_role = str(data.get("target_role", "")).strip()

    if not text:
        return jsonify({"error": "Please paste your resume or skill summary text."}), 400
    if not target_role:
        return jsonify({"error": "Please select a target job role."}), 400

    detected_skills = SKILL_EXTRACTOR.extract_skills(text)
    categorized = {
        cat: skills for cat, skills in SKILL_EXTRACTOR.extract_skills_categorized(text).items() if skills
    }

    role_df = DATASET[DATASET["job_title"] == target_role] if not DATASET.empty else pd.DataFrame()
    role_all_skills = [s for skills in role_df["extracted_skills"] for s in skills] if not role_df.empty else []
    role_skill_counts = pd.Series(role_all_skills).value_counts().head(10) if role_all_skills else pd.Series(dtype=int)
    role_top_skills = role_skill_counts.index.tolist()

    user_set = set(detected_skills)
    matched_skills = [s for s in role_top_skills if s in user_set]
    missing_skills = [s for s in role_top_skills if s not in user_set]

    alignment_score = round((len(matched_skills) / len(role_top_skills)) * 100, 1) if role_top_skills else 0.0
    tier_meta = _get_match_tier_meta(alignment_score)

    benchmark_breakdown = [
        {
            "skill": skill,
            "matched": skill in user_set,
            "demand_pct": round(float(count) / len(role_df) * 100, 1) if len(role_df) > 0 else 0.0,
            "category": SKILL_EXTRACTOR.skill_to_category.get(skill, "Other"),
        }
        for skill, count in role_skill_counts.items()
    ]

    return jsonify(
        {
            "status": "success",
            "target_role": target_role,
            "alignment_score": alignment_score,
            "meta": tier_meta,
            "detected_skills": detected_skills,
            "categorized_skills": categorized,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "role_top_skills": role_top_skills,
            "benchmark_breakdown": benchmark_breakdown,
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    is_cloud = "PORT" in os.environ
    host = "0.0.0.0" if is_cloud else "127.0.0.1"
    print(f"Starting Job Market Intelligence Web Server on http://{host}:{port}")
    app.run(host=host, port=port, debug=not is_cloud)
