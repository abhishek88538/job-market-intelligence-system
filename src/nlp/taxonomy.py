"""
Skill taxonomy dictionary defining canonical tech and soft skill categories.
Used by NLP Skill Extractor to detect and normalize skills from job descriptions.
"""

SKILL_TAXONOMY = {
    "Programming Languages": [
        "python", "sql", "r", "java", "c++", "c#", "javascript", "typescript",
        "go", "golang", "scala", "rust", "bash", "shell", "html", "css", "php", "ruby"
    ],
    "Frameworks & Libraries": [
        "scikit-learn", "sklearn", "pandas", "numpy", "pytorch", "tensorflow",
        "keras", "spacy", "nltk", "opencv", "scipy", "fastapi", "flask", "django",
        "react", "vue", "angular", "node.js", "express", "spark", "pyspark"
    ],
    "Cloud & DevOps": [
        "aws", "amazon web services", "azure", "gcp", "google cloud", "docker",
        "kubernetes", "k8s", "terraform", "jenkins", "git", "github", "gitlab",
        "ci/cd", "ansible", "mlflow", "kubeflow", "airflow"
    ],
    "Data Engineering & Databases": [
        "postgresql", "postgres", "mysql", "mongodb", "redis", "elasticsearch",
        "snowflake", "bigquery", "redshift", "databricks", "kafka", "dbt",
        "hadoop", "hive", "cassandra", "dynamodb"
    ],
    "ML & Analytics Concepts": [
        "ai/ml", "ai ml", "ai & ml", "artificial intelligence",
        "machine learning", "deep learning", "nlp", "natural language processing",
        "computer vision", "time series", "a/b testing", "data mining",
        "predictive modeling", "statistical analysis", "neural networks",
        "transformers", "large language models", "llm", "rag", "feature engineering",
        "data visualization", "tableau", "power bi", "plotly"
    ],
    "Soft Skills & Methodology": [
        "agile", "scrum", "cross-functional", "problem solving", "communication",
        "leadership", "project management", "critical thinking", "collaboration", "mentorship"
    ]
}

# Alias mappings for canonical normalization (e.g. sklearn -> scikit-learn)
SKILL_ALIASES = {
    "ai ml": "ai/ml",
    "ai & ml": "ai/ml",
    "artificial intelligence": "ai/ml",
    "sklearn": "scikit-learn",
    "golang": "go",
    "k8s": "kubernetes",
    "postgres": "postgresql",
    "amazon web services": "aws",
    "google cloud": "gcp",
    "llm": "large language models",
    "natural language processing": "nlp",
    "node": "node.js",
    "js": "javascript",
    "ts": "typescript"
}
