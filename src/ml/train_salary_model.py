"""
Machine Learning Salary Prediction Training Pipeline.
Preprocesses feature matrix, trains Random Forest Regressor & Gradient Boosting,
evaluates performance metrics, and persists the optimal model to disk.
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
from typing import Tuple, Dict, List
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer

from src.nlp.skill_extractor import SkillExtractor
from src.ml.evaluator import evaluate_regression, get_feature_importances
from src.data_pipeline.generator import run_ingestion_pipeline

class SalaryModelTrainer:
    """End-to-End Salary Prediction Training & Feature Engineering Pipeline."""

    def __init__(self, top_skills_count: int = 30):
        self.top_skills_count = top_skills_count
        self.skill_extractor = SkillExtractor()
        self.column_transformer = None
        self.top_skills = []
        self.model = None

    def prepare_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Extract NLP skill multi-hot features and categorical encodings.
        """
        # 1. Extract NLP skills into DataFrame
        df["extracted_skills"] = df["job_description"].apply(self.skill_extractor.extract_skills)

        # 2. Identify Top N skills across dataset
        all_skills = [s for skills in df["extracted_skills"] for s in skills]
        skill_counts = pd.Series(all_skills).value_counts()
        self.top_skills = skill_counts.head(self.top_skills_count).index.tolist()

        # 3. Create Multi-Hot Binary Columns for Top Skills
        for skill in self.top_skills:
            df[f"skill_{skill}"] = df["extracted_skills"].apply(lambda s_list: 1 if skill in s_list else 0)

        # Features list
        categorical_cols = ["job_title", "location", "experience_level"]
        skill_cols = [f"skill_{s}" for s in self.top_skills]

        X = df[categorical_cols + skill_cols].copy()
        salary_col = "annual_salary_inr" if "annual_salary_inr" in df.columns else "annual_salary_usd"
        y = df[salary_col]

        return X, y, categorical_cols, skill_cols

    def train_and_evaluate(self, data_path: str, model_dir: str = "models"):
        """Run full training workflow and output metrics."""
        os.makedirs(model_dir, exist_ok=True)
        df = pd.read_csv(data_path)

        # Save processed dataset with extracted skills for app consumption
        df["extracted_skills"] = df["job_description"].apply(self.skill_extractor.extract_skills)
        df["extracted_skills_str"] = df["extracted_skills"].apply(lambda x: ", ".join(x))
        processed_path = "data/processed/processed_job_postings.csv"
        os.makedirs("data/processed", exist_ok=True)
        df.to_csv(processed_path, index=False)
        print(f"Saved processed dataset to: {processed_path}")

        X, y, categorical_cols, skill_cols = self.prepare_data(df)

        # Column Transformer for categorical features
        self.column_transformer = ColumnTransformer(
            transformers=[
                ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_cols)
            ],
            remainder="passthrough"
        )

        X_transformed = self.column_transformer.fit_transform(X)

        # Train Test Split
        X_train, X_test, y_train, y_test = train_test_split(X_transformed, y, test_size=0.2, random_state=42)

        # Train Random Forest Regressor
        print("Training Random Forest Regressor...")
        rf_model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
        rf_model.fit(X_train, y_train)

        # Evaluate
        y_pred = rf_model.predict(X_test)
        metrics = evaluate_regression(y_test, y_pred)
        print("Model Performance Metrics:", metrics)

        self.model = rf_model

        # Save Model Artifacts
        model_path = os.path.join(model_dir, "salary_predictor.joblib")
        transformer_path = os.path.join(model_dir, "feature_encoder.joblib")
        skills_path = os.path.join(model_dir, "top_skills.json")
        metrics_path = os.path.join(model_dir, "metrics.json")

        joblib.dump(self.model, model_path)
        joblib.dump(self.column_transformer, transformer_path)

        with open(skills_path, "w") as f:
            json.dump(self.top_skills, f, indent=2)

        with open(metrics_path, "w") as f:
            json.dump(metrics, f, indent=2)

        print(f"Successfully trained and saved salary predictor model to {model_path}!")
        return metrics

if __name__ == "__main__":
    # Ingest data first if not present
    raw_file = "data/raw/raw_job_postings.csv"
    if not os.path.exists(raw_file):
        raw_file = run_ingestion_pipeline()

    trainer = SalaryModelTrainer(top_skills_count=30)
    trainer.train_and_evaluate(raw_file)
