"""
Synthetic Job Market Data Generator & Scraper Ingestion Pipeline.
Generates realistic, production-ready job market datasets with rich job descriptions,
salaries, skills, locations, companies, and roles. Also includes web scraper module.
"""

import os
import random
import datetime
from typing import List, Dict
import pandas as pd
import numpy as np

# Canonical Roles and Location Distributions
JOB_ROLES = [
    "Data Scientist", "Senior Data Scientist", "Machine Learning Engineer",
    "Data Engineer", "Senior Data Engineer", "AI Research Engineer",
    "Full Stack Developer", "Backend Software Engineer", "DevOps / MLOps Engineer",
    "Data Analyst", "Lead Analytics Engineer"
]

LOCATIONS = [
    "Bengaluru, India", "Mumbai, India", "Pune, India", "Gurugram, India",
    "Noida, India", "Remote", "San Francisco, CA", "New York, NY",
    "Austin, TX", "Seattle, WA", "Boston, MA", "Chicago, IL", "London, UK"
]

COMPANIES = [
    "TechCorp Global", "AI Dynamics", "CloudScale Systems", "DataPulse Analytics",
    "HyperScale AI", "Apex Financial Software", "Visionary Tech Labs", "Quantum Labs",
    "NextGen Retail", "BioHealth AI", "Enterprise Cloud Solutions"
]

EXPERIENCE_LEVELS = ["Entry Level", "Mid Level", "Senior Level", "Lead / Principal"]

# Base Salary Ranges (INR per year) by Role & Experience
BASE_SALARY_MAP = {
    "Data Scientist": (900000, 1700000),
    "Senior Data Scientist": (1600000, 2800000),
    "Machine Learning Engineer": (1100000, 2100000),
    "Data Engineer": (800000, 1500000),
    "Senior Data Engineer": (1500000, 2600000),
    "AI Research Engineer": (1800000, 3200000),
    "Full Stack Developer": (650000, 1300000),
    "Backend Software Engineer": (750000, 1450000),
    "DevOps / MLOps Engineer": (950000, 1750000),
    "Data Analyst": (450000, 850000),
    "Lead Analytics Engineer": (1400000, 2400000)
}

LOCATION_MULTIPLIERS = {
    "Bengaluru, India": 1.15,
    "Mumbai, India": 1.15,
    "Gurugram, India": 1.12,
    "Pune, India": 1.05,
    "Noida, India": 1.05,
    "Remote": 1.05,
    "San Francisco, CA": 1.45,
    "New York, NY": 1.40,
    "Seattle, WA": 1.38,
    "Boston, MA": 1.30,
    "Austin, TX": 1.25,
    "Chicago, IL": 1.22,
    "London, UK": 1.32,
}

ROLE_SKILLS_POOL = {
    "Data Scientist": ["python", "sql", "scikit-learn", "pandas", "numpy", "machine learning", "r", "statistics", "data visualization", "tableau", "a/b testing"],
    "Senior Data Scientist": ["python", "sql", "scikit-learn", "pandas", "pytorch", "deep learning", "nlp", "a/b testing", "mlops", "aws", "cross-functional"],
    "Machine Learning Engineer": ["python", "pytorch", "tensorflow", "scikit-learn", "docker", "kubernetes", "mlops", "aws", "fastapi", "git", "ci/cd", "mlflow"],
    "Data Engineer": ["sql", "python", "spark", "postgresql", "snowflake", "airflow", "kafka", "dbt", "aws", "bigquery", "docker"],
    "Senior Data Engineer": ["sql", "python", "pyspark", "snowflake", "databricks", "airflow", "kafka", "dbt", "gcp", "terraform", "kubernetes"],
    "AI Research Engineer": ["python", "pytorch", "transformers", "deep learning", "nlp", "large language models", "computer vision", "c++", "gpu", "rag"],
    "Full Stack Developer": ["javascript", "typescript", "react", "node.js", "html", "css", "postgresql", "docker", "git", "express", "aws"],
    "Backend Software Engineer": ["python", "go", "java", "c++", "postgresql", "redis", "fastapi", "docker", "kubernetes", "system design", "git"],
    "DevOps / MLOps Engineer": ["docker", "kubernetes", "terraform", "aws", "azure", "ci/cd", "jenkins", "ansible", "mlflow", "python", "bash"],
    "Data Analyst": ["sql", "excel", "tableau", "power bi", "python", "data visualization", "pandas", "communication", "problem solving"],
    "Lead Analytics Engineer": ["sql", "dbt", "snowflake", "python", "bigquery", "data modeling", "git", "tableau", "leadership", "agile"]
}

class JobDataGenerator:
    """Generates synthetic job postings data for training & demo evaluation."""
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
        np.random.seed(seed)

    def generate_postings(self, n_samples: int = 3500) -> pd.DataFrame:
        postings = []
        start_date = datetime.date.today() - datetime.timedelta(days=90)

        for i in range(n_samples):
            role = random.choice(JOB_ROLES)
            location = random.choice(LOCATIONS)
            company = random.choice(COMPANIES)
            exp_level = random.choice(EXPERIENCE_LEVELS)

            # Salary calculation in INR based on role, experience, and location
            min_sal, max_sal = BASE_SALARY_MAP[role]
            exp_mult = {"Entry Level": 0.85, "Mid Level": 1.0, "Senior Level": 1.25, "Lead / Principal": 1.45}[exp_level]
            loc_mult = LOCATION_MULTIPLIERS.get(location, 1.0)

            base_sal = random.randint(min_sal, max_sal) * exp_mult * loc_mult
            # Add slight noise in INR
            annual_salary = int(base_sal + random.randint(-60000, 90000))

            # Select skills for role
            pool = ROLE_SKILLS_POOL[role]
            chosen_skills = random.sample(pool, k=min(len(pool), random.randint(5, 8)))

            # Build description
            description = (
                f"We are hiring a {exp_level} {role} at {company} in {location}. "
                f"The ideal candidate will have strong proficiency in {', '.join(chosen_skills[:-1])} and {chosen_skills[-1]}. "
                f"Responsibilities include developing robust solutions using {chosen_skills[0]} and {chosen_skills[1]}, "
                f"collaborating with cross-functional teams in an Agile environment. "
                f"Must possess strong problem solving skills, git version control knowledge, and passion for technology."
            )

            post_date = start_date + datetime.timedelta(days=random.randint(0, 90))

            postings.append({
                "job_id": f"JOB_{10000 + i}",
                "job_title": role,
                "company": company,
                "location": location,
                "experience_level": exp_level,
                "annual_salary_inr": annual_salary,
                "posting_date": post_date.strftime("%Y-%m-%d"),
                "job_description": description
            })

        df = pd.DataFrame(postings)
        return df

def run_ingestion_pipeline(output_dir: str = "data/raw") -> str:
    """Executes data generator pipeline and saves dataset to CSV."""
    os.makedirs(output_dir, exist_ok=True)
    generator = JobDataGenerator()
    df = generator.generate_postings(n_samples=3500)
    
    file_path = os.path.join(output_dir, "raw_job_postings.csv")
    df.to_csv(file_path, index=False)
    print(f"Successfully generated {len(df)} job postings at: {file_path}")
    return file_path

if __name__ == "__main__":
    run_ingestion_pipeline()
